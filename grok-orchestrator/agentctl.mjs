#!/usr/bin/env node
// How a Grok agent talks to the harness. The harness gives each agent its own token.
//   node agentctl.mjs --token <token> send <to> <message...>
//   node agentctl.mjs --token <token> list
//   node agentctl.mjs --token <token> start <name> <role> <first task...>
const [flag, token, cmd, ...args] = process.argv.slice(2);
if (flag !== '--token' || !token || !cmd) {
  console.error('usage: agentctl.mjs --token <token> send <to> <message> | list | start <name> <role> <task>');
  process.exit(2);
}
const port = Number(token.split('-')[0]); // the token starts with the harness port
try {
  const res = await fetch(`http://127.0.0.1:${port}/api/agentctl`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ token, cmd, args }),
  });
  const j = await res.json();
  const result = j.result ?? j.error ?? `HTTP ${res.status}`;
  console.log(result);
  process.exit(res.ok && !String(result).startsWith('error') ? 0 : 1);
} catch (e) {
  console.error(`error: cannot reach the harness on port ${port} (${e.message})`);
  process.exit(1);
}
