# Agent-Native CLI Interface Pattern (recruit-engine)

The `recruit-agent` CLI at `/home/ae/AE/06_Kali/recruit-agent` demonstrates a clean agent-native interface design that can be reused for other internal tools.

## Design Principles

1. **JSON in, JSON out** — stdin for complex input, stdout for structured output
2. **Exit codes matter** — 0 = success, non-zero = failure with error object
3. **No interactive prompts** — all input via CLI flags, env vars, or stdin
4. **Stateless commands** — each call independent, suitable for agent chaining
5. **Clear error objects** — `{"ok": false, "error": "...", "detail": "..."}`

## Argument Parsing Strategy

```python
# Parse command words (everything before --flags)
parts = []
i = 1
while i < len(sys.argv):
    arg = sys.argv[i]
    if arg.startswith("--"):
        break
    parts.append(arg)
    i += 1

cmd_key = " ".join(parts)  # e.g., "crm company add"

# Then parse --flags into args dict
while i < len(sys.argv):
    if arg == "--json":
        args = json.loads(sys.argv[i+1])
    elif arg.startswith("--"):
        key = arg[2:].replace("-", "_")
        args[key] = sys.argv[i+1] if i+1 < len(sys.argv) and not sys.argv[i+1].startswith("--") else True
    i += 1

# Fallback: stdin JSON
if not args and not sys.stdin.isatty():
    args = json.load(sys.stdin)
```

## Dispatch Table

```python
dispatch = {
    "init": cmd_init,
    "case create": cmd_case_create,
    "case list": cmd_case_list,
    "crm company add": cmd_crm_company_add,
    "crm person add": cmd_crm_person_add,
    "crm contact add": cmd_crm_contact_add,
    "crm assignment add": cmd_crm_assignment_add,
    "discover": cmd_discover,
    "draft": cmd_draft,
    "send": cmd_send,
    "ad write": cmd_ad_write,
    "pipeline status": cmd_pipeline_status,
}

target = dispatch.get(cmd_key)
if not target:
    json_err(f"Unknown command: {cmd_key}")
target(args)
```

## Output Contract

**Success:**
```json
{"ok": true, "data": "..."}
```

**Error:**
```json
{"ok": false, "error": "human-readable message", "detail": "raw stderr/stdout or traceback"}
```

## Standard Helpers

```python
def run(cmd: list[str], cwd: Path | None = None, stdin: str | None = None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, input=stdin)

def json_out(data, exit_code=0):
    json.dump(data, sys.stdout)
    sys.stdout.write("\n")
    sys.exit(exit_code)

def json_err(msg, code=1, **extra):
    json_out({"ok": False, "error": msg, **extra}, code)

def require_prereqs():
    if not SMTP_CONFIG.exists():
        json_err("SMTP not configured. Run 'init' first.")
    if not DB.exists():
        json_err("CRM not initialized. Run 'init' first.")
```

## ID Extraction Pattern

CLI tools output IDs in varied formats. Use regex fallbacks:

```python
# Format 1: "entity_id=3"
m = re.search(r"entity_id=(\d+)", line)

# Format 2: "added with id 3"
m = re.search(r"added with id\s+(\d+)", line)

# Format 3: "id 3" or "id: 3"
m = re.search(r"id\s*[=:]\s*(\d+)", line)
```

## Chaining Example (Agent Workflow)

```bash
cid=$(recruit-agent crm company add --name "Acme" --domain acme.com | jq -r .company_id)
pid=$(recruit-agent crm person add --name "Jane" --company-id $cid | jq -r .person_id)
recruit-agent crm contact add --person-id $pid --kind email --value "jane@acme.com"
recruit-agent discover --name "Jane" --company "Acme" --domain acme.com
oid=$(recruit-agent draft --template hiring_manager_pitch --person-id $pid --role "Sr Dev" --company "Acme" --sender "Me" | jq -r .outreach_id)
recruit-agent send --outreach-id $oid --confirm true
```

## PD (Position Description) Pipeline

```bash
# Parse PD from stdin → write ad → stdout
cat position.md | recruit-agent ad write --pd-stdin -

# Or from file
recruit-agent ad write --pd-file position.md
```

## Environment Variables for Secrets

```bash
# SMTP config via env (non-interactive, cron-safe)
export SMTP_USER="gmail@gmail.com"
export SMTP_PASS="xxxx xxxx xxxx xxxx"
recruit-agent init
```

## Key Lessons from recruit-engine

1. **`input()` fails in subagents** — always use env vars or stdin
2. **CLI tools vary output format** — regex with multiple fallbacks
3. **JSON stdin for complex input** — avoids shell escaping hell
4. **Exit codes must be explicit** — `sys.exit()` in helper, not `return`
5. **`capture_output=True` default** — stdout only returned on request
6. **Pipeline: `--pd-stdin -` pattern** — accepts stdin or file