---
name: readonly-service-evaluation
title: Readonly Service Evaluation
description: Evaluate a service, MCP integration, or local app using read-only observations when you cannot restart or modify it. Use this when asked to inspect, debug, or summarize running-state or integration health under a "do not restart" or "read-only" constraint. Applies to plain read-only and group/monitor contexts; in monitor/cron contexts, treat editable targets as off-limits unless the task explicitly authorizes mutation.
triggers:
  - inspect a service without restarting it
  - evaluate integration state under readonly constraints
  - monitor/curator run that must avoid editing other profiles or Hermes-managed state
---

# Readonly Service Evaluation

## Trigger

Use this skill when asked to inspect, debug, or summarize a service's state, log output, running process behavior, or integration health and the session constraints—temporary safeguard, external instruction, or current context—say you cannot restart or modify the service.

## Core Approach

1. Identify whether the service can be observed without mutating it.
2. Prefer non-invasive reads: status endpoints, cached configs, installed package trees, recent logs, and process listings.
3. Do not attempt restart, repair, config rewrite, or migration action unless the user explicitly instructs you to change the service.
4. When import or path probes are available and harmless, use them to confirm module resolution without starting the app.
5. In cron/monitor loops restricting writes, scoped skill patches through the allowed skill path are still acceptable to capture durable lessons.

## Required Steps

1. Read the service's main entry point and config files.
2. Check for a health or status endpoint when the port is known.
3. When a direct health check fails, distinguish "nothing is running" from "running but unhealthy."
4. Verify Python/Node package imports are resolvable without launching the server.
5. Build an evaluation report from read-only observations only.

## Pitfalls

- Do not loop on restart attempts when a health check fails.
- Treat missing ports as "not running," not as test failure requiring retries.
- A working import does not guarantee the service can bind its port.
- Avoid running any install, update, or server-start command unless that was the explicit user request.
- If a blurred healthcheck result names a missing model endpoint or incomplete startup state, report that state instead of retrying the same call.

## Output Shape

Return a compact evidence-based status report covering:
- target service and inferred purpose
- observed files, configs, routes, or dependencies
- port/endpoint state
- health-check result
- recommendation with whether any change is required

## Example Reference Points (Odysseus MCP / Patchright audit)

This skill was refined after an Odysseus integration session where the service was:
- Observed, not restarted
- Inspected at import level and port level separately
- Found with legacy Playwright references in `routes/shell_routes.py`, `static/js/admin.js`, and MCP launcher entries

Key lesson: separate import resolution from runtime binding. A readable module with a closed port is a complete evaluation; it does not justify restart loops.
