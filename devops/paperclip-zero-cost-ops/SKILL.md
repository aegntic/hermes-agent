---
name: paperclip-zero-cost-ops
category: ops
description: Configure Paperclip as a zero-cost AI control plane with local Ollama inference, custom Hermes adapter plugins, multi-agent fleet, and operational runbooks.
triggers:
  - Set up Paperclip agent fleet
  - Configure Paperclip with Ollama
  - Build Paperclip custom adapter plugin
  - Zero cost AI operations with Paperclip
  - Operation paperclip
  - Paperclip agent loop
  - Paperclip hermes adapter
  - Paperclip recovery chain cleanup
  - Recover stalled issue loop
---

# Paperclip Zero-Cost AI Operations

Turn a running Paperclip instance into a zero-cost AI control plane by wiring local Ollama inference, building a custom Hermes adapter plugin, and deploying a multi-agent fleet.

## Prerequisites

- Paperclip installed and running (see `paperclip-source-install` skill)
- Ollama installed with at least one model (e.g., `llama3.1:8b`)
- Node.js 20+, pnpm, `git`, `curl`

## Step 1 — Verify Paperclip Health

```bash
curl -s http://localhost:3101/api/health
```

Expected: `{"status":"ok","version":"...","deploymentMode":"local_trusted"}`

Also check agent listing safely without piping curl into an interpreter:

```bash
/home/ae/paperclip-ops/scripts/paperclip-api-safe.py list-agents
```

Avoid `curl ... | python3 ...` for Paperclip inspection commands. Hermes' terminal safety gate may block it because network output is being piped directly into an interpreter. Use the helper above, or write curl output to `/tmp/*.json` first and parse the local file.

## Step 2 — Configure Ollama as Primary LLM Provider

Paperclip has no concept of an "Ollama provider" out of the box. The workaround is to treat Ollama as an OpenAI-compatible endpoint:

1. In the Paperclip UI (or via API), add an LLM provider:
   - Name: `ollama-local`
   - Base URL: `http://host.docker.internal:11434/v1` (if Paperclip runs in Docker) or `http://localhost:11434/v1` (if native)
   - Model: `llama3.1:8b` (or your preferred local model)
   - API Key: any non-empty string (Ollama ignores it, but Paperclip requires the field)

2. Verify Ollama independently:
   ```bash
   curl http://localhost:11434/v1/chat/completions \
     -H "Content-Type: application/json" \
     -d '{"model":"llama3.1:8b","messages":[{"role":"user","content":"ping"}]}'
   ```

## Step 3 — Create Company / Workspace

Via the Paperclip UI or API:

```bash
curl -X POST http://localhost:3101/api/companies \
  -H "Content-Type: application/json" \
  -d '{
    "name": "PaperclipOps",
    "mode": "local_trusted",
    "allowNewAgents": false,
    "budget": 0
  }'
```

Response contains the company `id`. Save it. Set `allowNewAgents: false` to prevent unapproved agent proliferation. Set `budget: 0` to enforce zero-cost operations (agents will refuse paid providers).

## Step 4 — Build Custom Hermes Adapter Plugin

Paperclip supports external adapter plugins via a directory convention. Create the adapter to let Paperclip delegate work to Hermes:

```bash
mkdir -p ~/.paperclip/plugins/hermes-local-plugin/adapters
```

Create `~/.paperclip/plugins/hermes-local-plugin/adapters/hermes_local.ts`:

```typescript
import { AgentAdapter, AgentMessage, AgentResponse } from "@paperclip/core";

export class HermesLocalAdapter implements AgentAdapter {
  name = "hermes_local";

  async send(messages: AgentMessage[]): Promise&lt;AgentResponse&gt; {
    const last = messages[messages.length - 1];
    const prompt = last?.content || "";

    // Spawn hermes-agent CLI with local Ollama provider
    const { execSync } = require("child_process");
    const result = execSync(
      `hermes chat -m llama3.1:8b -q ${JSON.stringify(prompt)}`,
      { encoding: "utf-8", timeout: 120000, env: { ...process.env, HERMES_PROVIDER: "ollama" } }
    );

    return {
      content: result.trim(),
      usage: { prompt_tokens: 0, completion_tokens: 0 },
      finish_reason: "stop",
    };
  }

  async healthCheck(): Promise&lt;boolean&gt; {
    try {
      require("child_process").execSync("which hermes", { timeout: 5000 });
      return true;
    } catch {
      return false;
    }
  }
}
```

Register the plugin in Paperclip config (`~/.paperclip/instances/default/config.json`):

```json
{
  "plugins": [
    { "path": "~/.paperclip/plugins/hermes-local-plugin", "enabled": true }
  ]
}
```

Restart Paperclip. Verify the adapter appears in agent creation dropdown.

## Step 5 — Configure Agent Fleet

Before selecting models, perform live discovery. Do not assume model names from memory:

```bash
# OpenRouter live free/freemium registry
/home/ae/paperclip-ops/scripts/select-openrouter-free-models.py --task coding --limit 15

# Ollama installed local models
# Avoid piping curl directly into Python: Hermes' safety gate may block curl|python.
curl -fsS -o /tmp/ollama-tags.json http://localhost:11434/api/tags
python3 -m json.tool /tmp/ollama-tags.json

# Hermes provider catalog fallback
python3 - <<'PY'
import sys
sys.path.insert(0, '/home/ae/.hermes/hermes-agent')
from hermes_cli.models import _PROVIDER_MODELS
for provider in ['zai', 'minimax', 'opencode-go', 'google-gemini-cli', 'copilot', 'openrouter']:
    print(provider, _PROVIDER_MODELS.get(provider, [])[:20])
PY
```

Create agents via API or UI, mapping each to local models or sunk-cost subscription backends:

| Agent | Adapter | Backend | Cost |
|-------|---------|---------|------|
| Router-CEO | `hermes_local` | Ollama (verified installed model, usually `llama3.1:8b`) | $0 |
| ZAI-Coder | `zai_local` / Hermes provider `zai` | `glm-5.1` | Subscription sunk cost |
| MiniMax-HyperSpeed | `minimax_local` / Hermes provider `minimax` | `minimax-m2.7` | Subscription sunk cost |
| Gemini-CLI-Researcher | `gemini_cli` | live Gemini CLI model | Subscription/free tier |
| Copilot-PR-Engineer | `copilot_acp` | GitHub Copilot CLI/ACP | Subscription sunk cost |
| OpenRouter-FreeScout | `openrouter_dynamic` | selector-chosen free/freemium model | $0 while free route works |
| Droid-Factory-Heavy | `droid_factory` | Droid Factory heavy model stack | Subscription sunk cost |
| OpenClaw-Remote | `openclaw_gateway` | remote OpenClaw devices | infra layer |

For zero-cost ops, default all routine work to local Ollama. For serious coding, prefer Z.AI `glm-5.1`; for fast long-context synthesis/writing, prefer MiniMax `minimax-m2.7`. Use OpenRouter via dynamic free/freemium selection first, and use paid OpenRouter/Droid only as explicit escalations.

Agent creation payload example:

```bash
curl -X POST http://localhost:3101/api/companies/{company_id}/agents \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ollama-Hermes",
    "role": "ceo",
    "adapter": "hermes_local",
    "model": "llama3.1:8b",
    "max_tokens": 8192,
    "temperature": 0.7
  }'
```

## Step 6 — End-to-End Verification

Create a test issue and assign it to the Ollama agent:

```bash
curl -X POST http://localhost:3101/api/issues \
  -H "Content-Type: application/json" \
  -d '{
    "title": "PAP-1: Verify agent loop",
    "description": "Confirm local Ollama inference works through the Hermes adapter.",
    "assignee": "Ollama-Hermes"
  }'
```

For the local trusted company-scoped API, use the company issue endpoint and wake the agent explicitly. In Paperclip 0.3.1, use `description` for the issue body; a `body` field may be accepted by the HTTP request but dropped in the stored issue.

```bash
COMPANY=e2c48c08-ce61-4e60-b19c-7b6c2cd36438
AGENT=d00ef553-a0f4-4174-940f-78da210ccca9

cat > /tmp/paperclip_issue.json <<'JSON'
{
  "title": "Build deterministic evidence pipeline",
  "description": "Full task brief goes here. Include architecture, deliverables, constraints, and verification commands.",
  "assigneeAgentId": "d00ef553-a0f4-4174-940f-78da210ccca9",
  "priority": "high",
  "status": "todo"
}
JSON

curl -s -X POST "http://localhost:3101/api/companies/$COMPANY/issues" \
  -H "Content-Type: application/json" \
  --data-binary @/tmp/paperclip_issue.json

curl -s -X POST "http://localhost:3101/api/agents/$AGENT/wakeup" \
  -H "Content-Type: application/json" \
  -d '{"reason":"manual: start assigned issue"}'
```

Use this pattern when Paperclip is coordinating implementation work: Paperclip owns issue routing and agent wakeup; deterministic collectors/scorers own evidence generation; LLM agents should judge or summarize structured evidence, not invent source data.

### Multi-agent issue orchestration recovery

When coordinating several Paperclip agents on one project, create small issues with workspace-accessible instructions. If an agent needs shared docs, put those docs inside the target repo (for example `docs/*.md`) rather than only in `/home/ae/paperclip-ops/`; some adapters run in isolated workspaces and cannot read ops paths.

After creating issues, verify status through the API instead of trusting wakeup responses:

```bash
COMPANY=e2c48c08-ce61-4e60-b19c-7b6c2cd36438
curl -fsS "http://localhost:3101/api/companies/$COMPANY/issues" -o /tmp/paperclip-issues.json
python3 - <<'PY'
import json
items=json.load(open('/tmp/paperclip-issues.json'))
if isinstance(items, dict): items=items.get('items', items.get('issues', []))
for it in items:
    print(it.get('identifier'), it.get('status'), it.get('title'))
PY
```

If an adapter fails, Paperclip may create a recovery chain like `Recover stalled issue PAP-N`. Do not let this loop run indefinitely. Inspect the source issue and comments:

```bash
ISSUE=<issue-id>
curl -fsS "http://localhost:3101/api/issues/$ISSUE"
curl -fsS "http://localhost:3101/api/issues/$ISSUE/comments"
```

If the work was manually completed or rerouted, close the recovery issues and clear the failing assignee to prevent more automatic retries:

```bash
curl -fsS -X PATCH "http://localhost:3101/api/issues/$ISSUE" \
  -H "Content-Type: application/json" \
  -d '{"status":"done","assigneeAgentId":null,"comment":"Manual recovery complete; work product/path recorded."}'
```

When Paperclip has created a long `Recover stalled issue PAP-N` chain, trace it back to the first non-recovery source issue before closing anything. Use `curl` to fetch each issue, follow titles matching `Recover stalled issue PAP-N`, and inspect the root description/comments. Finish or intentionally resolve the root issue first. Then close the generated recovery chain in bulk using a local JSON payload file, not inline shell quoting:

```bash
cat > /tmp/recovery_done.json <<'JSON'
{"status":"done","assigneeAgentId":null,"comment":"Recovery cleanup: source issue has been completed manually; closing stale recovery-chain issue to stop stranded-assigned retry loop."}
JSON

python3 - <<'PY'
import json, subprocess
closed=[]; failed=[]
for n in range(1, 1000):
    ident=f'PAP-{n}'
    raw=subprocess.check_output(['curl','-s',f'http://127.0.0.1:3101/api/issues/{ident}'], timeout=10)
    if not raw.strip():
        continue
    issue=json.loads(raw)
    if not (issue.get('title') or '').startswith('Recover stalled issue'):
        continue
    if issue.get('status') in ('done','cancelled'):
        continue
    patch=subprocess.check_output([
        'curl','-s','-X','PATCH',f'http://127.0.0.1:3101/api/issues/{ident}',
        '-H','Content-Type: application/json','--data-binary','@/tmp/recovery_done.json'
    ], timeout=10)
    updated=json.loads(patch)
    (closed if updated.get('status') == 'done' else failed).append(ident)
print('closed', len(closed), closed[:5], closed[-5:])
print('failed', len(failed), failed[:10])
PY
```

Paperclip may spawn fresh recovery issues while cleanup is running. Always re-query assigned open issues afterwards and repeat cleanup if needed:

```bash
COMPANY=e2c48c08-ce61-4e60-b19c-7b6c2cd36438
AGENT=d00ef553-a0f4-4174-940f-78da210ccca9
curl -s "http://127.0.0.1:3101/api/companies/$COMPANY/issues?assigneeAgentId=$AGENT" -o /tmp/paperclip_assigned.json
python3 - <<'PY'
import json
issues=json.load(open('/tmp/paperclip_assigned.json'))
open_=[i for i in issues if i['status'] not in ('done','cancelled')]
print('open_assigned', len(open_))
for i in open_[:20]: print(i['identifier'], i['status'], i['priority'], i['title'])
PY
```

If an agent reports it cannot access a file, copy or create the needed instruction/spec file inside the repo workspace, then reopen or comment on the issue with the repo-relative path and wake the assigned agent again.

Watch logs:
- Paperclip server logs at `~/.paperclip/instances/default/logs/server.log`
- Ollama logs: `journalctl -u ollama -f` or `tail -f ~/.ollama/logs/server.log`

Confirm the agent:
1. Receives the issue
2. Runs inference via Ollama
3. Posts a structured comment back to Paperclip

If the loop succeeds, the control plane is operational.

## Step 7 — Document the Runbook

Create `/home/ae/paperclip-ops/RUNBOOK.md` with:
- Architecture diagram (local Ollama → Hermes adapter → Paperclip API)
- File locations (config, logs, db, plugin paths)
- Agent roster and escalation rules (when to use paid models)
- Quick commands (wake agent, list agents, create issue, add worker)
- Troubleshooting section (adapter health checks, port conflicts, Ollama model loading)

## Pitfalls

1. **Ollama API key** — Paperclip requires a non-empty API key field even though Ollama ignores it. Use `ollama` or `sk-local`.
2. **Adapter path resolution** — Paperclip expands `~` in plugin paths, but verify absolute paths if it fails: `/home/ae/.paperclip/plugins/...`.
3. **Hermes CLI not in PATH** — The adapter calls `hermes` and `which hermes`. Ensure the binary is in the shell PATH that Paperclip inherits.
4. **Timeout on first inference** — Ollama loads models on-demand. The first request may take 30-60s. Set adapter timeout to 120s.
5. **Budget enforcement is soft** — Setting `budget: 0` prevents new paid provider configs but won't stop existing agents. Remove paid provider API keys from Paperclip entirely if you want hard enforcement.
6. **Plugin TypeScript compilation** — Paperclip may not auto-compile `.ts` plugin files. If the adapter is not detected, compile it manually:
   ```bash
   npx tsc ~/.paperclip/plugins/hermes-local-plugin/adapters/hermes_local.ts --outDir ~/.paperclip/plugins/hermes-local-plugin/dist
   ```
   Then reference the compiled `.js` in the adapter manifest.

## Troubleshooting: "Adapter failed" on every heartbeat

When every heartbeat run shows `status: failed` with `error: Adapter failed`, the root cause is almost always that Ollama cannot load the configured model. This is distinct from Ollama being down (which would show connection errors).

### Diagnosis

1. Check recent runs for the failing agent:
```bash
COMPANY=e2c48c08-ce61-4e60-b19c-7b6c2cd36438
AGENT=d00ef553-a0f4-4174-940f-78da210ccca9
curl -s "http://localhost:3101/api/companies/$COMPANY/heartbeat-runs?agentId=$AGENT&limit=5" | python3 -c "
import sys,json
runs=json.loads(sys.stdin.read())
for r in runs[:5]:
    err = r.get('error','') or ''
    print(f'{r[\"id\"][:12]} | {r[\"status\"]:>10} | started={str(r.get(\"startedAt\",\"\"))[:19]} | err={err[:80]}')
"
```

2. If all recent runs show `failed | Adapter failed`, test the model directly:
```bash
curl -s http://localhost:11434/api/generate -d '{
  "model": "MODEL_NAME",
  "prompt": "Say OK",
  "stream": false,
  "options": {"num_predict": 5}
}' | python3 -c "
import sys,json
r=json.loads(sys.stdin.read())
if r.get('error'): print(f'ERROR: {r[\"error\"][:200]}')
else: print(f'OK: {r.get(\"response\",\"\")[:50]}')
"
```

3. Common error messages:
   - `unable to load model: .../sha256-XXXX` → model blob is corrupted or missing
   - `model not found` → model name not pulled
   - `this model requires a subscription` → cloud model needs paid plan

### Fix: Pull the model fresh

```bash
ollama pull MODEL_NAME
```

Then verify it responds, and update the agent config:

```bash
curl -s -X PATCH "http://localhost:3101/api/agents/AGENT_ID" \
  -H "Content-Type: application/json" \
  -d '{"adapterConfig":{"model":"MODEL_NAME","quiet":true,"timeoutSec":300}}'
```

### Fix: Kill stuck "running" zombie runs

A run stuck in `status: running` for longer than the timeout (e.g., 10+ minutes) blocks new heartbeats. Check for zombies:

```bash
curl -s "http://localhost:3101/api/companies/$COMPANY/heartbeat-runs?agentId=$AGENT&limit=1" | python3 -c "
import sys,json
r=json.loads(sys.stdin.read())[0]
print(f'Status: {r[\"status\"]}  Started: {r[\"startedAt\"]}  Now: {datetime.now(timezone.utc).isoformat()}')
"
```

Paperclip should auto-timeout these, but if it doesn't, restarting Paperclip clears them.

### Check all Ollama models at once

```bash
# List available models
curl -s http://localhost:11434/api/tags | python3 -c "
import sys,json
data=json.loads(sys.stdin.read())
models=[m['name'] for m in data.get('models',[])]
print(f'Models: {models}')
"
```

Test each one with the generate endpoint to confirm they actually load, not just appear in the list.

### Fix: All models broken (corrupted blobs)

If every model returns `unable to load model: .../sha256-XXXX`, the Ollama blob store may be corrupted. This can happen after an unclean shutdown, disk full, or version mismatch.

```bash
# Update Ollama first (requires sudo)
echo "PASSWORD" | sudo -S bash -c "curl -fsSL https://ollama.com/install.sh | sh"
ollama --version

# Then pull the desired model fresh
ollama pull MODEL_NAME

# Verify
curl -s http://localhost:11434/api/generate -d '{
  "model": "MODEL_NAME",
  "prompt": "Say OK",
  "stream": false,
  "options": {"num_predict": 5}
}' | python3 -c "
import sys,json
r=json.loads(sys.stdin.read())
if r.get('error'): print(f'ERROR: {r[\"error\"][:200]}')
else: print(f'OK: {r.get(\"response\",\"\")[:50]}')
"
```

### Fix: Model requires newer Ollama version

If `ollama pull MODEL_NAME` returns "Please download the latest version", the installed Ollama is too old for that model. Update Ollama (see above) before pulling.

Current minimum for gemma4 models: Ollama 0.21+. Check with `ollama --version`.

After updating, restart the service:
```bash
echo "PASSWORD" | sudo -S systemctl restart ollama
```

## Extension: Autonomous Content Pipelines

After the control plane is verified, add channel-specific workers:
- afterslop (absurdist comedy)
- federalReverse (grey-area/self-sovereignty)
- promptfail (AI fails vs advanced techniques)

Each worker is just another Paperclip agent using the `hermes_local` adapter with a system prompt tuned to the channel's persona. Schedule via cron or Paperclip's built-in scheduler.