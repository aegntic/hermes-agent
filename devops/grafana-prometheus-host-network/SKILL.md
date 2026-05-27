---
name: grafana-prometheus-host-network
description: Run Grafana and Prometheus with Docker host networking on Linux, so containers can reach host services
tags: [docker, grafana, prometheus, monitoring, linux]
---

# Grafana + Prometheus with Docker Host Network

## Trigger

When running Grafana and/or Prometheus as Docker containers alongside host services that expose metrics (e.g., an API on localhost:PORT).

## Problem

On Linux, `host.docker.internal` (which works on Docker Desktop for Mac/Windows) does NOT resolve inside containers. The container cannot reach `http://host.docker.internal:8080/metrics`.

## Solution: Host Network Mode

Use `--network host` so containers share the host's network namespace:

```bash
# Prometheus
docker run -d --name docker-prometheus \
  --network host \
  -v /path/to/prometheus.yml:/etc/prometheus/prometheus.yml \
  prom/prometheus:latest \
  --config.file=/etc/prometheus/prometheus.yml

# Grafana (set HTTP port to avoid 3000 conflict)
docker run -d --name docker-grafana \
  --network host \
  -e GF_SERVER_HTTP_PORT=3001 \
  -e GF_SECURITY_ADMIN_PASSWORD=admin \
  -e GF_USERS_ALLOW_SIGN_UP=false \
  -v /path/to/provisioning/datasources:/etc/grafana/provisioning/datasources \
  grafana/grafana:latest
```

## Key Notes

- With `--network host`, do NOT use `-p` port mappings — ports are shared directly
- Grafana default is port 3000, set `GF_SERVER_HTTP_PORT=3001` if needed
- Prometheus default is port 9090 — ensure it's free
- Prometheus scrape target in prometheus.yml should be `127.0.0.1:PORT` not `localhost:PORT`
- Verify host service is responding with `curl http://localhost:PORT/metrics` before expecting Prometheus to scrape it

## Port Conflicts

If a port is already in use:

```bash
fuser -k PORT/tcp

# Or disable a persistent systemd user service
systemctl --user disable --now <service-name>
```

## Verification

```bash
# Prometheus targets
curl -s http://localhost:9090/api/v1/targets

# Grafana health
curl -s -o /dev/null -w "%{http_code}" http://localhost:3001/api/health
```
