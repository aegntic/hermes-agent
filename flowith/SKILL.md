---
name: flowith
description: "Full Flowith browser-automation plugin. Log in, extract all projects/flows/chats/artifacts from Flow Mode canvas + Knowledge Garden + Agent Neo. Use the Knowledge Retrieval API as a secondary source when browser access is unavailable. API key stored in ~/.hermes/flowith_token"
argument-hint: "[login|extract|chat|neo|kb|summary]"
---

# Flowith Browser Automation Plugin

This skill gives Hermes full access to your Flowith workspace (https://try.flowith.io) via browser automation.

## Authentication

**Method 1: Login via browser**
```
Navigate to https://try.flowith.io, click "Sign in", use email + password
```

**Method 2: Stored credentials**
```
Read ~/.hermes/flowith_token for stored creds
```

## Supported Actions

### 1. `flowith login`
Authenticate with Flowith and cache session cookies.

### 2. `flowith extract [projects|flows|chats|artifacts|all]`
Extract all your Flowith content systematically.

### 3. `flowith chat`
Start a new Flow Mode session on the canvas.

### 4. `flowith neo [goal]`
Trigger an Agent Neo task for multi-step autonomous execution.

### 5. `flowith kb`
Access the Knowledge Garden interface.

### 6. `flowith summary`
Generate a comprehensive summary of your Flowith workspace.

## Workflow for Full Extraction

```bash
flowith login
flowith extract all
```

This will pull:
- All Flow Mode projects (canvas nodes, branches, outputs)
- Knowledge Garden seeds
- Agent Neo task history
- Any saved artifacts and generated files

## Architecture

The browser automation uses the built-in browser tools to navigate Flowith's canvas-based UI. Knowledge Retrieval API is a secondary (faster but limited) fallback for KB queries only.