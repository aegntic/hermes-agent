---
name: clawpost
description: Posts to X (Twitter), LinkedIn, and Facebook via Claw Post API
metadata:
  openclaw:
    primaryEnv: CLAWPOST_API_KEY
---

# Claw Post

Posts to X (Twitter), LinkedIn, and Facebook using the Claw Post API.

## Prerequisites

User must:
1. Sign up at clawpost.net
2. Install the Chrome extension
3. Pair the extension in Dashboard
4. Log in to target platform (x.com, linkedin.com, facebook.com)

## API Base URL

```
https://claw-post-api-ukpr57vsgq-uc.a.run.app
```

## Post to X

```bash
curl -X POST "https://claw-post-api-ukpr57vsgq-uc.a.run.app/v1/jobs/tweet" \
  -H "clawpost-api-key: claw_6223bd93f694ae497c575d0d7e9218e583f86d0f7c42792b" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello from Faxx! 🐦"}'
```

## Post to LinkedIn

```bash
curl -X POST "https://claw-post-api-ukpr57vsgq-uc.a.run.app/v1/jobs/tweet" \
  -H "clawpost-api-key: claw_6223bd93f694ae497c575d0d7e9218e583f86d0f7c42792b" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello LinkedIn!", "platform": "linkedin"}'
```

## Post to Facebook

```bash
curl -X POST "https://claw-post-api-ukpr57vsgq-uc.a.run.app/v1/jobs/tweet" \
  -H "clawpost-api-key: claw_6223bd93f694ae497c575d0d7e9218e583f86d0f7c42792b" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello Facebook!", "platform": "facebook"}'
```

## Poll Job Status

```bash
curl "https://claw-post-api-ukpr57vsgq-uc.a.run.app/v1/jobs/JOB_ID" \
  -H "clawpost-api-key: claw_6223bd93f694ae497c575d0d7e9218e583f86d0f7c42792b"
```
