# recruit-agent CLI Wrapper Pattern

## Architecture

- Single-file Python script (`/home/ae/AE/06_Kali/recruit-agent`)
- Agent-native: JSON in (stdin or --json), JSON out (stdout), exit 0/1
- Subprocess calls to `uv run recruit ...` for actual operations
- Flag parsing stops at first `--` argument
- Dispatch table maps command strings to handler functions

## Flag Parsing Pattern

```python
def main():
    parts = []
    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg.startswith("--"):  # stop at flags
            break
        if arg == "--json":       # stop at --json
            break
        parts.append(arg)
        i += 1

    # Parse remaining --key=value or --key value
    args = {}
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == "--json":
            i += 1
            if i < len(sys.argv):
                args = json.loads(sys.argv[i])
            break
        if arg.startswith("--"):
            key = arg[2:].replace("-", "_")
            if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith("--"):
                args[key] = sys.argv[i + 1]
                i += 2
            else:
                args[key] = True
                i += 1
        else:
            i += 1

    cmd_key = " ".join(parts)
    # dispatch...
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

## Handler Pattern

Each handler:
1. `require_prereqs()` — checks SMTP + CRM
2. Builds `uv run recruit ...` command list
3. Calls `run()` subprocess helper
4. Parses stdout for IDs (regex on "entity_id=N" or "added with id N")
5. Returns JSON via `json_out()`

```python
def run(cmd, cwd=None, stdin=None):
    return subprocess.run(cmd, cwd=cwd or ROOT, capture_output=True, text=True, input=stdin)

def json_out(data, exit_code=0):
    json.dump(data, sys.stdout)
    sys.stdout.write("\n")
    sys.exit(exit_code)

def json_err(msg, code=1, **extra):
    json_out({"ok": False, "error": msg, **extra}, code)
```

## Error Handling

- All subprocess calls check `returncode != 0` → `json_err()`
- ID extraction uses regex on both "entity_id=N" and "added with id N" formats
- Missing required args → `json_err("field required")`

## JSON I/O Contract

- Success: `{"ok": true, "field": "value", ...}`
- Error: `{"ok": false, "error": "message", "detail": "..."}`
- Exit code 0 on success, non-zero on error