---
name: resume-from-context
description: Resume work from a past conversation by validating historical context against current system state and synthesizing informed output
category: productivity
---

# Resume from Previous Conversation with Context Validation

## When to Use
When you need to:
1. Resume work from a specific past conversation referenced by ID
2. Validate that historical context against current system state
3. Fetch current data to inform decisions
4. Provide structured output based on both historical and current information

## Approach
1. Use `session_search` with the specific conversation ID to find the past conversation
2. If needed, use `session_search` again on the found session ID to get full context
3. Validate current system state by checking relevant files, git status, etc.
4. Fetch any necessary current data (market data, API calls, etc.)
5. Synthesize historical context with current state to provide informed output
6. Deliver response in the expected format/style for the current task

## Steps
1. **Find past conversation**: 
   - `session_search(query="<conversation_id>")`
   - Note the session_id from results

2. **Get full context** (if needed):
   - `session_search(query="<session_id_from_step1>")`

3. **Validate current state**:
   - Check relevant directories/files with `read_file`, `terminal`, etc.
   - Run `git pull` to ensure repo is current
   - Check key state files mentioned in the historical context

4. **Fetch current data**:
   - Use appropriate MCP tools or API calls based on task domain
   - For trading systems: market data, account info, etc.
   - For other domains: relevant current data sources

5. **Synthesize and respond**:
   - Combine insights from historical context with current state
   - Provide actionable output in expected format
   - Include both what was found in history and what's current

## Example Usage (Hermes Trading System)
```bash
# 1. Find conversation
session_search(query="20260324_053746_0a8cac")

# 2. Get session details  
session_search(query="20260324_093654_8121bb")

# 3. Validate trading system state
read_file(path="/home/kt/senpi-waifu/config/risk-regime.json")
read_file(path="/home/kt/senpi-waifu/outputs/autonomous-brain.json")
terminal(command="cd /home/kt/senpi-waifu && git pull")
terminal(command="cd /home/kt/senpi-waifu && ls -la state/")

# 4. Fetch current market data
mcp_senpi_market_get_asset_data(asset="BTC", candle_intervals=["4h", "1h"])
mcp_senpi_market_get_asset_data(asset="ETH", candle_intervals=["4h", "1h"])

# 5. Provide Hermes-style output based on synthesis
```

## Validation Checklist
- [ ] Past conversation located and understood
- [ ] Current system state checked for drift from historical context
- [ ] Relevant current data fetched
- [ ] Output addresses both historical instructions and current reality
- [ ] Response format matches expected style for current task domain

## Fallback: Raw Session Excavation

When keyword search returns empty or unhelpful summaries, inspect the raw session JSON directly. Search indexes can miss or compress long technical conversations.

### Fast Path: Check Disk State First

Before digging through sessions, check the file system. Output files, build artifacts, and project logs are ground truth that sessions only describe.

```bash
# Check a project's output directory for recently created files
find /home/ae/AE/sleepmoney/vault/ -type f -newermt "2026-04-23" 2>/dev/null | sort

# Check pipeline execution logs
ls -lt /home/ae/AE/sleepmoney/vault/logs/

# Check any known project output dirs
find <project>/output <project>/dist <project>/build -type f -mtime -1 2>/dev/null
```

**Why this first:** A session may claim "I created 3 scripts" but only the files on disk prove whether they were actually written, whether they contain real content or placeholders, and what their timestamps reveal about execution order.

### Steps
1. **List recent session files**
   ```bash
   ls -lt ~/.hermes/sessions/*.json | head -20
   ```

2. **Sample opening messages** to find the right session:
   ```python
   import json, glob, os
   files = sorted(glob.glob(os.path.expanduser('~/.hermes/sessions/*.json')), key=os.path.getmtime, reverse=True)[:10]
   for f in files:
       with open(f) as fh:
           data = json.load(fh)
       msgs = data.get('messages', [])
       print(f"=== {os.path.basename(f)} ({len(msgs)} msgs) ===")
       for m in msgs[:3]:
           print(f"  {m.get('role','?')}: {str(m.get('content',''))[:180]}")
   ```

   ⚠️ **Multiple sessions may share identical opening messages.** Always check message count and sample past the first 2-3 messages to distinguish sessions.

3. **Read full messages** from promising sessions to recover context.

4. **Verify claimed files exist** on disk — session records may describe work that was or was not completed.

5. **Check pipeline/project logs** for execution history (errors, partial successes, skipped stages) that sessions don't capture.

6. **Persist recovered facts to memory** so future sessions do not need to repeat the excavation.

### Detecting "Requested but Never Delivered"

In raw session JSON, watch for this pattern:

```
user: "Create file X, file Y, file Z..."
assistant: ""              ← empty content
-tool: {"output": "", "exit_code": 0}  ← empty tool result
```

**This means the request was issued but no actual work was performed.** The assistant may have generated a summary claiming completion, but the empty tool result is ground truth. Always verify by checking the filesystem — if the files don't exist, they were never created.

### Reconstructing Automated Pipeline State

For projects with automated pipelines (not just ad-hoc agent work), check these dated artifacts:

```bash
# Channel routing decisions
ls -lt <project>/channel_queues/

# Pipeline execution logs
ls -lt <project>/logs/

# Generated scripts/content
ls -lt <project>/scripts/ <project>/audio/ <project>/video/ <project>/thumbnails/
```

**Cross-reference with the log file.** A pipeline may claim "3 scripts written, 3 voices produced, 0 videos assembled" — the log reveals partial success, API key failures, FFmpeg errors, or skipped upload stages that sessions don't capture.

### Why This Matters
Summaries can drop critical context from long or file-heavy conversations. The raw JSON is ground truth. Users expect state recovery, not declarations of ignorance when indexes fail. **Never tell a user "we didn't do X" until you've checked both raw sessions AND the file system.**

## Pitfalls to Avoid
- Assuming historical context is still current — always validate
- Missing critical state files that may have changed
- Forgetting to sync repo before checking files
- Providing output based solely on history without current validation
- Not adapting response format to current task requirements
- Giving up after keyword search fails instead of excavating raw sessions