// Grok multi-agent harness. Each agent is a Grok Build CLI session (`grok -p ... --resume`), so it
// runs on the Grok account's included credits. Agents talk to each other through agentctl.mjs.
// Zero dependencies, Node >= 22. Run: npm start, then open http://localhost:3000
import http from 'node:http';
import { spawn, execFile } from 'node:child_process';
import { randomBytes, randomUUID } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const GROK = process.env.GROK_BIN || 'grok';
const CTL = fileURLToPath(new URL('./agentctl.mjs', import.meta.url));
export const cfg = {
  port: +process.env.PORT || 3000,
  model: process.env.GROK_MODEL || '', // empty: the account's default model
  cwd: resolve(process.env.AGENT_CWD || fileURLToPath(new URL('../workspace/', import.meta.url))),
  permissionMode: process.env.GROK_PERMISSION_MODE || 'auto', // grok's reviewer approves safe commands; headless refusals end the turn
  allow: process.env.GROK_ALLOW || '', // extra grok permission rules, e.g. "Bash(npm *),Bash(git status)"
  turnTimeoutMs: (+process.env.TURN_TIMEOUT_MIN || 15) * 60_000,
  maxHops: +process.env.MAX_HOPS || 20, // agent-to-agent chain length before messages get dropped
  maxHelpers: 5, // helper agents one agent may start
};

export const agents = new Map(); // name -> agent
const log = [];
let seq = 0;
const clients = new Set();

function emit(ev) {
  const data = `data: ${JSON.stringify(ev)}\n\n`;
  for (const c of clients) c.write(data);
}
export function addLog(e) {
  Object.assign(e, { id: ++seq, t: Date.now() });
  log.push(e);
  if (log.length > 5000) log.shift(); // ponytail: in-memory only, restart clears everything
  emit({ type: 'log', entry: e });
  return e;
}
const meta = (a) => ({
  name: a.name, model: a.model, system: a.system, parent: a.parent, queued: a.queue.length,
  status: a.busy ? 'busy' : a.paused ? 'paused' : 'idle',
});
const agentList = () => [...agents.values()].map(meta);
const emitAgents = () => emit({ type: 'agents', agents: agentList() });

// Spending cap (USD), counted from the cost grok reports per turn. Saved to spend.json so a restart
// does not reset it.
const SPEND_FILE = process.env.SPEND_FILE || new URL('./spend.json', import.meta.url);
export const budget = { limit: +process.env.BUDGET_USD || 50, spent: 0, inflight: 0 };
try { budget.spent = +JSON.parse(readFileSync(SPEND_FILE, 'utf8')).spent || 0; } catch { /* no spend yet */ }
const budgetInfo = () => ({ spent: budget.spent, limit: budget.limit });
const emitBudget = () => emit({ type: 'budget', ...budgetInfo() });
function addSpend(usd) {
  if (usd > 0) {
    budget.spent += usd;
    writeFileSync(SPEND_FILE, JSON.stringify({ spent: budget.spent }));
  }
  emitBudget();
}

// The instructions every grok session gets on top of its own system prompt. The token tells the
// harness which agent runs agentctl; it starts with the port so agentctl knows where to call.
// ponytail: CTL must not contain spaces, or the allow rule and the command would need quoting.
const ctl = (a) => `node ${CTL} --token ${a.token}`;
export const rules = (a) => `You are "${a.name}", one agent in a team of AI agents run by a human operator called "user".
Your role: ${a.system || 'general assistant'}

You talk to the team ONLY with this shell command. It is always allowed; run it on its own, not chained with other commands:
  ${ctl(a)} send <to> '<message>'      # <to> is an agent name, "all", or "user"
  ${ctl(a)} list                        # who is on the team
${a.parent ? '' : `  ${ctl(a)} start <name> '<role>' '<first task>'   # start a helper agent
`}
- Incoming messages start with [from <sender>].
- Your final answer is only shown to the user in your own panel. Another agent does NOT see it: when a message came from an agent, reply with "send".
- Keep each message on one line, in single quotes; write an apostrophe as '\\''.
- Be concise. Avoid pointless back-and-forth. When the work is done, report to "user" and stop.
${a.parent
    ? `\nYou are a HELPER agent started by "${a.parent}". You must NOT start, create or spawn other agents or subagents, and you have no command for it. If you need more help, ask "${a.parent}" with send. Send your results to "${a.parent}" with send.`
    : `\nYou can start up to ${cfg.maxHelpers} helper agents with "start" when a task splits into independent parts. Only start a helper when it really saves work. Helpers cannot start further agents.`}`;

const NAME_RE = /^[A-Za-z0-9_-]{1,32}$/;

export function createAgent({ name, model, system }, parent = null) {
  name = String(name || '').trim();
  if (!NAME_RE.test(name)) throw new Error('Name must be 1-32 letters, digits, "_" or "-"');
  if (['user', 'all'].includes(name.toLowerCase())) throw new Error(`"${name}" is reserved`);
  if (agents.has(name)) throw new Error(`Agent "${name}" already exists`);
  const a = {
    name, model: String(model || cfg.model).trim(), system: String(system || '').trim(),
    parent, // name of the agent that started this one; null if the user created it
    token: `${cfg.port}-${randomBytes(16).toString('hex')}`,
    sessionId: randomUUID(), started: false, // grok session: created on the first turn, resumed after
    queue: [], busy: false, paused: false, hops: 0, gen: 0, proc: null,
  };
  agents.set(name, a);
  emitAgents();
  return a;
}

// Routes a message. Returns a result string (also what agentctl prints to the agent).
export function deliver(from, to, text, hops = 0) {
  text = String(text ?? '').trim();
  to = String(to ?? '').trim();
  if (!text) return 'error: empty message';
  if (to.toLowerCase() === 'user') {
    if (from === 'user') return 'error: pick an agent to send to';
    addLog({ kind: 'msg', from, to: 'user', recipients: [], text });
    return 'delivered to user';
  }
  const targets = to.toLowerCase() === 'all' ? [...agents.keys()].filter((n) => n !== from) : [to];
  if (!targets.length) return 'error: there are no other agents';
  const unknown = targets.find((n) => !agents.has(n));
  if (unknown) return `error: unknown agent "${unknown}". Known agents: ${[...agents.keys()].join(', ') || 'none'}`;
  if (targets.includes(from)) return 'error: you cannot message yourself';
  if (hops > cfg.maxHops) {
    addLog({ kind: 'note', agent: from, text: `Hop limit (${cfg.maxHops}) reached: message to ${to} dropped.` });
    return `error: hop limit reached, message NOT delivered. Stop messaging agents and report to "user".`;
  }
  addLog({ kind: 'msg', from, to, recipients: targets, text });
  for (const n of targets) {
    const a = agents.get(n);
    a.queue.push({ from, text, hops });
    run(a);
  }
  emitAgents();
  return `delivered to ${targets.join(', ')}`;
}

async function run(a) {
  if (a.busy || a.paused) return;
  a.busy = true;
  emitAgents();
  try {
    while (a.queue.length && !a.paused && agents.get(a.name) === a) {
      const item = a.queue.shift();
      emitAgents();
      await turn(a, item);
    }
  } finally {
    a.busy = false;
    emitAgents();
  }
}

async function turn(a, item) {
  const gen = a.gen;
  a.hops = item.hops; // messages this agent sends during the turn continue the chain
  let out;
  try {
    out = await runGrok(a, `[from ${item.from}] ${item.text}`);
  } catch (err) {
    if (a.gen !== gen) return; // agent was reset or deleted meanwhile
    addLog({ kind: 'error', agent: a.name, text: String(err.message || err) });
    return;
  }
  if (a.gen !== gen) return;
  const text = String(out.result ?? out.text ?? '');
  if (out.is_error) addLog({ kind: 'error', agent: a.name, text: `grok stopped early (${out.subtype || 'error'}). ${text}`.trim() });
  else if (text.trim()) addLog({ kind: 'say', agent: a.name, text });
}

// Cost of one grok turn in USD. grok reports tokens, not dollars, so this estimates at grok-4.7's
// API list price per 1M tokens: $2 input, $0.50 cached input, $6 output (output includes reasoning).
// ponytail: same rate for every model; add a per-model table if other models get used a lot.
export const costOf = (out) => {
  const c = out.total_cost_usd ?? out.cost_usd;
  if (Number.isFinite(c)) return c;
  const u = out.usage || {};
  const n = (v) => (Number.isFinite(v) ? v : 0);
  return (n(u.input_tokens) * 2 + n(u.cache_creation_input_tokens) * 2
    + n(u.cache_read_input_tokens) * 0.5 + n(u.output_tokens) * 6) / 1e6;
};

export function runGrok(a, prompt) {
  if (budget.spent >= budget.limit) {
    return Promise.reject(new Error(`Budget limit reached: $${budget.spent.toFixed(2)} of $${budget.limit.toFixed(2)} spent. Raise BUDGET_USD in .env and restart to continue.`));
  }
  const args = [
    '-p', prompt, // always starts with "[from", so it is never read as a flag
    '--output-format', 'json',
    '--permission-mode', cfg.permissionMode,
    '--allow', `Bash(${ctl(a)} *)`,
    ...(cfg.allow ? ['--allow', cfg.allow] : []),
    '--rules', rules(a),
    ...(a.model ? ['-m', a.model] : []),
    ...(a.parent ? ['--no-subagents'] : []), // helpers may not use grok's own subagents either
    ...(a.started ? ['--resume', a.sessionId] : ['--session-id', a.sessionId]),
  ];
  budget.inflight++;
  return new Promise((ok, fail) => {
    const p = spawn(GROK, args, { cwd: cfg.cwd, stdio: ['ignore', 'pipe', 'pipe'] });
    a.proc = p;
    let out = '', err = '';
    const timer = setTimeout(() => p.kill('SIGTERM'), cfg.turnTimeoutMs);
    p.stdout.on('data', (d) => { out += d; });
    p.stderr.on('data', (d) => { err += d; });
    const done = () => { clearTimeout(timer); budget.inflight--; if (a.proc === p) a.proc = null; };
    p.on('error', (e) => {
      done();
      fail(e.code === 'ENOENT' ? new Error(`"${GROK}" not found. Install it: brew install --cask grok-build`) : e);
    });
    p.on('close', (code, signal) => {
      done();
      let j;
      // grok pretty-prints the JSON result over many lines
      try { j = JSON.parse(out.trim()); } catch { try { j = JSON.parse(out.trim().split('\n').pop()); } catch { /* not JSON */ } }
      if (j && typeof j === 'object') {
        a.started = true;
        if (j.session_id || j.sessionId) a.sessionId = j.session_id || j.sessionId;
        addSpend(costOf(j));
        return ok(j);
      }
      // The session may not exist after a failed first turn: start the next turn with a fresh id.
      if (!a.started) a.sessionId = randomUUID();
      const detail = (err || out).trim().slice(-500);
      fail(new Error(signal ? `grok was stopped (${signal}).` : `grok exited with code ${code}: ${detail}`));
    });
  });
}

// What agentctl.mjs calls. The token identifies the agent; nothing in the request can claim another name.
export function agentCall(token, cmd, args) {
  const a = [...agents.values()].find((x) => x.token === token);
  if (!a || typeof token !== 'string') return 'error: unknown token';
  args = Array.isArray(args) ? args.map(String) : [];
  let result;
  if (cmd === 'send') result = deliver(a.name, args[0], args.slice(1).join(' '), a.hops + 1);
  else if (cmd === 'list') {
    result = JSON.stringify([
      ...[...agents.values()].filter((x) => x !== a).map((x) => ({
        name: x.name, role: x.system || 'general assistant', ...(x.parent && { helper_of: x.parent }),
      })),
      { name: 'user', role: 'the human operator' },
    ]);
  } else if (cmd === 'start') result = startHelper(a, { name: args[0], role: args[1], task: args.slice(2).join(' ') });
  else result = `error: unknown command "${cmd}". Use send, list${a.parent ? '' : ' or start'}.`;
  // Successful sends already show up as messages; log everything else.
  if (cmd !== 'send' || result.startsWith('error')) addLog({ kind: 'tool', agent: a.name, name: cmd, args, result });
  return result;
}

function startHelper(a, { name, role, task }) {
  // Checked here too, not just left out of the prompt: helpers must never start agents.
  if (a.parent) return 'error: helper agents cannot start other agents. Ask your parent agent instead.';
  const mine = [...agents.values()].filter((x) => x.parent === a.name).length;
  if (mine >= cfg.maxHelpers) return `error: you already have ${mine} helpers (max ${cfg.maxHelpers}). Reuse them with send.`;
  if (!String(task ?? '').trim()) return 'error: usage: start <name> <role> <first task>';
  try {
    createAgent({ name, model: a.model, system: role }, a.name);
  } catch (e) {
    return `error: ${e.message}`;
  }
  addLog({ kind: 'note', agent: a.name, text: `Started helper "${name}".` });
  return `started "${name}". ${deliver(a.name, name, task, a.hops + 1)}`;
}

export function control(name, action) {
  const a = agents.get(name);
  if (!a) throw new Error(`Unknown agent "${name}"`);
  const kill = () => a.proc?.kill('SIGTERM');
  switch (action) {
    case 'pause': a.paused = true; kill(); break;
    case 'resume': a.paused = false; run(a); break;
    case 'reset': // forget the conversation, keep the agent
      a.gen++; kill(); a.queue = []; a.sessionId = randomUUID(); a.started = false;
      addLog({ kind: 'note', agent: name, text: 'Conversation reset.' });
      break;
    case 'delete': a.gen++; a.paused = true; kill(); a.queue = []; agents.delete(name); break;
    default: throw new Error(`Unknown action "${action}"`);
  }
  emitAgents();
}

export function stopAll() {
  for (const a of agents.values()) { a.paused = true; a.queue = []; a.proc?.kill('SIGTERM'); }
  addLog({ kind: 'note', agent: null, text: 'All agents stopped and queues cleared.' });
  emitAgents();
}

const grokText = (args) => new Promise((ok) => {
  execFile(GROK, args, { timeout: 20_000 }, (e, stdout, stderr) => ok(`${stdout}${stderr}`.trim() || String(e?.message || '')));
});

async function listModels() {
  const text = await grokText(['models']);
  const after = text.split('Available models:')[1] ?? '';
  const ids = [...after.matchAll(/^\s+[-*]?\s*(\S+)/gm)].map((m) => m[1]);
  const error = /not authenticated|not signed in/i.test(text) ? 'grok is not signed in: run `grok login`' : undefined;
  return { ids: ids.length ? ids : ['default'], default: cfg.model, error };
}

function readBody(req) {
  return new Promise((ok, fail) => {
    let data = '';
    req.on('data', (c) => {
      data += c;
      if (data.length > 1e6) { fail(new Error('Body too large')); req.destroy(); }
    });
    req.on('end', () => { try { ok(data ? JSON.parse(data) : {}); } catch { fail(new Error('Invalid JSON')); } });
    req.on('error', fail);
  });
}

export function start(port = cfg.port) {
  mkdirSync(cfg.cwd, { recursive: true });
  const server = http.createServer(async (req, res) => {
    const send = (code, obj) => { res.writeHead(code, { 'content-type': 'application/json' }); res.end(JSON.stringify(obj)); };
    // Only accept requests addressed to this machine (blocks DNS rebinding from other sites).
    const host = (req.headers.host || '').replace(/:\d+$/, '');
    if (!['localhost', '127.0.0.1', '[::1]'].includes(host)) return send(403, { error: 'Forbidden host' });
    const url = new URL(req.url, 'http://localhost');
    try {
      if (req.method === 'GET' && url.pathname === '/') {
        res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
        return res.end(readFileSync(new URL('./index.html', import.meta.url)));
      }
      if (req.method === 'GET' && url.pathname === '/events') {
        res.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-cache', connection: 'keep-alive' });
        res.write(`data: ${JSON.stringify({ type: 'init', agents: agentList(), log, config: { model: cfg.model, cwd: cfg.cwd }, budget: budgetInfo() })}\n\n`);
        clients.add(res);
        req.on('close', () => clients.delete(res));
        return;
      }
      if (req.method === 'GET' && url.pathname === '/api/models') return send(200, await listModels());
      // Short summary for scripts and voice agents: who is working, and the latest messages to the user.
      if (req.method === 'GET' && url.pathname === '/api/status') {
        const recent = log.filter((e) => e.kind === 'msg' && e.to === 'user').slice(-5).map((e) => ({ from: e.from, text: e.text, t: e.t }));
        return send(200, { agents: agentList().map(({ name, status, queued }) => ({ name, status, queued })), recent, budget: budgetInfo() });
      }
      if (req.method !== 'POST') return send(404, { error: 'Not found' });
      // JSON content type forces a CORS preflight, so other websites cannot drive the agents.
      if (!String(req.headers['content-type']).startsWith('application/json')) return send(415, { error: 'Use application/json' });
      const b = await readBody(req);
      switch (url.pathname) {
        case '/api/agents': return send(200, meta(createAgent(b)));
        case '/api/send': {
          const r = deliver('user', b.to, b.text, 0);
          return r.startsWith('error') ? send(400, { error: r }) : send(200, { result: r });
        }
        case '/api/agentctl': return send(200, { result: agentCall(b.token, b.cmd, b.args) });
        case '/api/control': control(String(b.name), String(b.action)); return send(200, { ok: true });
        case '/api/stop-all': stopAll(); return send(200, { ok: true });
        default: return send(404, { error: 'Not found' });
      }
    } catch (e) {
      send(400, { error: String(e.message || e) });
    }
  });
  return new Promise((ok) => server.listen(port, '127.0.0.1', () => {
    cfg.port = server.address().port;
    ok(server);
  }));
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  await start();
  console.log(`Grok harness on http://localhost:${cfg.port}`);
  console.log(`Agents work in ${cfg.cwd} (permission mode ${cfg.permissionMode}, model ${cfg.model || 'account default'})`);
  console.log(`Budget: $${budget.spent.toFixed(2)} of $${budget.limit.toFixed(2)} spent (delete spend.json to reset)`);
  const who = await grokText(['whoami']);
  if (/not logged in|not signed in/i.test(who)) console.warn('WARNING: grok is not signed in. Run `grok login` first.');
}
