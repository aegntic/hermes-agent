---
name: grafana-api-provisioning
description: Provision Grafana dashboards, datasources, and service accounts via API when the UI is unavailable or containers are fresh. Also covers Docker host networking fixes.
tags: [grafana, docker, prometheus, monitoring, provisioning]
---

# Grafana API Provisioning

Provision Grafana dashboards, datasources, and service accounts when the UI is unavailable or containers are fresh.

## When to Use

- Fresh Grafana container with no saved admin password
- Provisioning via config files didn't work (dashboards still empty)
- Need to automate dashboard creation in CI/scripts

## Reset Admin Password

```bash
docker exec <container> grafana cli admin reset-admin-password <newpassword>
```

## Create Service Account and Token

```bash
# 1. Create service account
curl -s -X POST \
  -H "Content-Type: application/json" \
  -u "admin:<password>" \
  -d '{"name":"provisioner","role":"Admin"}' \
  http://<grafana>:3001/api/serviceaccounts/

# Response contains "uid": "abc123"
# 2. Generate token (replace UID from step 1)
curl -s -X POST \
  -H "Content-Type: application/json" \
  -u "admin:<password>" \
  -d '{"name":"token","role":"Admin"}' \
  http://<grafana>:3001/api/serviceaccounts/<UID>/tokens

# Response contains "key": "glsa_xxxxx" — this is your token
```

## Create Prometheus Datasource

```bash
curl -s -X POST \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"name":"Prometheus","type":"prometheus","access":"proxy","url":"http://<prometheus>:9090","isDefault":true}' \
  http://<grafana>:3001/api/datasources
```

## Create Dashboard

```bash
curl -s -X POST \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d @dashboard.json \
  http://<grafana>:3001/api/dashboards/db
```

Minimal `dashboard.json`:

```json
{
  "dashboard": {
    "title": "My Dashboard",
    "uid": "my-dashboard",
    "tags": ["generated"],
    "timezone": "browser",
    "refresh": "10s",
    "panels": [
      {
        "id": 1,
        "title": "Example",
        "type": "stat",
        "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0},
        "targets": [{"expr": "up", "refId": "A"}]
      }
    ],
    "time": {"from": "now-1h", "to": "now"},
    "schemaVersion": 38
  },
  "overwrite": true
}
```

## Docker Host Networking Fix

### Problem
`host.docker.internal` does not resolve inside containers on Linux (Mac/Windows only).

### Solution
Use `--network host` and `127.0.0.1`:

```bash
docker run --network host grafana/grafana

# Prometheus config (not host.docker.internal):
# targets: ['127.0.0.1:8080']  # not host.docker.internal:8080
```

## Find Process Blocking a Port

```bash
ss -tlnp | grep <port>
# returns PID (MainThread line)

# Get command
cat /proc/<PID>/cmdline | tr '\0' ' '

# Check systemd parent
grep PPid /proc/<PID>/status

# If user systemd service:
systemctl --user list-units --type=service | grep <name>
systemctl --user stop <service>
systemctl --user disable --now <service>
```

## Quick Verify

```bash
curl http://localhost:3001/api/health        # Grafana
curl http://localhost:9090/-/healthy         # Prometheus
curl http://localhost:8080/metrics           # Target app metrics
```
