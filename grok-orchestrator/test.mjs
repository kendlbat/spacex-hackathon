// Self-check with a fake `grok` CLI: the fake runs real agentctl commands against the real server.
import assert from 'node:assert/strict';
import { chmodSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const dir = mkdtempSync(join(tmpdir(), 'grok-harness-test-'));
const fake = join(dir, 'grok');
const calls = join(dir, 'calls.jsonl');
// What each agent does when it gets a given prompt: a list of agentctl argument lists.
const plan = {
  'alice|[from user] start': [['send', 'bob', 'hi bob']],
  'bob|[from alice] hi bob': [['send', 'user', 'hello user']],
  'alice|[from user] again': [],
  'boss|[from user] go': [['start', 'helper', 'researcher', 'find x']],
  'helper|[from boss] find x': [['start', 'sub', 'r', 't'], ['send', 'boss', 'found x']],
  'boss|[from helper] found x': [],
};
writeFileSync(fake, `#!/usr/bin/env node
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const argv = process.argv.slice(2);
const arg = (f) => argv[argv.indexOf(f) + 1];
const rules = arg('--rules');
const name = rules.match(/You are "([^"]+)"/)[1];
const [, ctl, token] = rules.match(/node (\\S+) --token (\\S+)/);
const outputs = (${JSON.stringify(plan)}[name + '|' + arg('-p')] || []).map((a) =>
  spawnSync(process.execPath, [ctl, '--token', token, ...a], { encoding: 'utf8' }).stdout.trim());
fs.appendFileSync(${JSON.stringify(calls)}, JSON.stringify({ name, argv, outputs }) + '\\n');
const sid = argv.includes('--resume') ? arg('--resume') : arg('--session-id');
// pretty-printed over many lines, like the real grok
console.log(JSON.stringify({ type: 'result', subtype: 'success', is_error: false, result: 'done ' + name, session_id: sid, total_cost_usd: 0.01 }, null, 2));
`);
chmodSync(fake, 0o755);
Object.assign(process.env, {
  GROK_BIN: fake, AGENT_CWD: join(dir, 'ws'), SPEND_FILE: join(dir, 'spend.json'), BUDGET_USD: '5', PORT: '0',
});

const h = await import('./server.js');
const server = await h.start(0);
const readCalls = () => readFileSync(calls, 'utf8').trim().split('\n').map((l) => JSON.parse(l));
const idle = async () => {
  for (let i = 0; i < 200; i++) {
    await new Promise((r) => setTimeout(r, 50));
    if ([...h.agents.values()].every((a) => !a.busy && !a.queue.length)) return;
  }
  throw new Error('agents did not finish');
};
try {
  // basic routing: user -> alice -> bob -> user
  h.createAgent({ name: 'alice', system: 'lead' });
  h.createAgent({ name: 'bob' });
  assert.throws(() => h.createAgent({ name: 'user' }));
  assert.throws(() => h.createAgent({ name: 'alice' }));
  assert.match(h.deliver('user', 'nobody', 'x'), /unknown agent/);
  assert.match(h.deliver('user', 'user', 'x'), /^error/);
  h.deliver('user', 'alice', 'start');
  await idle();
  let c = readCalls();
  assert.deepEqual(c.map((x) => x.name), ['alice', 'bob']);
  assert.equal(c[0].outputs[0], 'delivered to bob');
  assert.equal(c[1].outputs[0], 'delivered to user');
  const alice = c[0].argv;
  assert.ok(alice.includes('--session-id') && !alice.includes('--resume'));
  assert.ok(alice.includes(`Bash(node ${join(import.meta.dirname, 'agentctl.mjs')} --token ${h.agents.get('alice').token} *)`));
  assert.ok(alice.includes('--permission-mode') && !alice.includes('--no-subagents'));

  // second message resumes the same grok session
  h.deliver('user', 'alice', 'again');
  await idle();
  c = readCalls();
  assert.equal(c[2].argv[c[2].argv.indexOf('--resume') + 1], alice[alice.indexOf('--session-id') + 1]);

  // budget: 3 turns at $0.01, saved to disk; no turn starts once the cap is reached
  assert.ok(Math.abs(h.budget.spent - 0.03) < 1e-9);
  assert.ok(Math.abs(JSON.parse(readFileSync(process.env.SPEND_FILE, 'utf8')).spent - 0.03) < 1e-9);
  assert.equal(h.costOf({ total_cost_usd: 0.5 }), 0.5);
  assert.equal(h.costOf({}), 0);
  // real grok-4.7 turn: 10019 input, 7808 cached, 32 output tokens
  assert.ok(Math.abs(h.costOf({ usage: { input_tokens: 10019, cache_read_input_tokens: 7808, output_tokens: 32 } }) - 0.024134) < 1e-6);
  h.budget.spent = 5;
  await assert.rejects(h.runGrok(h.agents.get('alice'), '[from user] x'), /Budget limit reached/);
  h.budget.spent = 0;

  // helpers: boss starts a helper; the helper has no start command and is refused if it tries anyway
  h.createAgent({ name: 'boss' });
  h.deliver('user', 'boss', 'go');
  await idle();
  c = readCalls();
  const boss = c.find((x) => x.name === 'boss').argv;
  const helper = c.find((x) => x.name === 'helper');
  assert.match(boss[boss.indexOf('--rules') + 1], / start <name>/);
  assert.equal(h.agents.get('helper').parent, 'boss');
  assert.ok(helper.argv.includes('--no-subagents'));
  assert.doesNotMatch(helper.argv[helper.argv.indexOf('--rules') + 1], / start <name>/);
  assert.match(helper.argv[helper.argv.indexOf('--rules') + 1], /must NOT start/);
  assert.match(helper.outputs[0], /cannot start other agents/);
  assert.equal(helper.outputs[1], 'delivered to boss');
  assert.ok(!h.agents.has('sub'));

  // helper limit
  for (let i = 0; i < h.cfg.maxHelpers - 1; i++) h.createAgent({ name: `x${i}` }, 'boss');
  assert.match(h.agentCall(h.agents.get('boss').token, 'start', ['y', 'r', 't']), /already have 5 helpers/);

  // tokens: unknown tokens are refused, and the HTTP API never creates helpers
  assert.match(h.agentCall('nope', 'send', ['user', 'x']), /unknown token/);
  const r = await fetch(`http://127.0.0.1:${h.cfg.port}/api/agents`, {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ name: 'mallory', parent: 'boss' }),
  });
  assert.equal((await r.json()).parent, null);

  // hop limit blocks endless agent chatter
  assert.match(h.deliver('alice', 'bob', 'loop', h.cfg.maxHops + 1), /hop limit/);
  console.log('ok');
} finally {
  server.close();
  rmSync(dir, { recursive: true, force: true });
}
