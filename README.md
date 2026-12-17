# ESOF401 Final Assignment - Deploy and Observe a Small App

**Student:** mohamed abdella - 20222022685 (replace)

A small Flask To-Do API that is **packaged** with Docker, **built/tested/packaged**
by GitHub Actions, and **observed** with Prometheus + Grafana (metrics) and
Loki + Promtail (logs, bonus tool).

| Phase | Tool |
|---|---|
| Packaging | Docker (Engine + Compose) |
| Deployment (CI/CD) | GitHub Actions |
| Monitoring | Prometheus + Grafana |
| Logging (bonus) | Grafana Loki + Promtail |

## Architecture
```
 code --push--> GitHub Actions (build -> test -> package) --> image in GHCR

 +---------+  /metrics   +------------+        +---------+
 | todo-app| ----------> | Prometheus | -----> |         |
 | (Flask) |             +------------+        | Grafana |
 |         |  JSON logs  +----------+  +------+ |  :3000  |
 |         | --stdout--> | Promtail |->| Loki |->|         |
 +---------+             +----------+  +------+ +---------+
```

## Endpoints
| Endpoint | Purpose |
|---|---|
| `GET /health` | status |
| `GET /metrics` | Prometheus metrics |
| `GET/POST /todos` | list / create to-dos |
| `GET /slow` | slow request (1-3 s) |
| `GET /error` | returns HTTP 500 on purpose |

## Run everything
Requirements: Docker + Docker Compose.

1. Set your name/ID in `docker-compose.yml` (`APP_OWNER`) and in the dashboard title.
2. Start the stack:
   ```bash
   docker compose up --build -d
   ```
3. Generate traffic (normal requests, errors, slow requests):
   ```bash
   ./scripts/generate_traffic.sh
   ```
4. Open:
   - App: http://localhost:5000/health
   - Prometheus: http://localhost:9090 (Status -> Targets, Alerts)
   - Grafana: http://localhost:3000 (login `admin` / `admin`, or `GRAFANA_PASSWORD`)
     - Dashboard: **Todo App Observability**
     - Logs: Explore -> Loki -> `{job="todo-app"}`; filter errors with `{job="todo-app", level="error"}`
5. Stop: `docker compose down`

## Run the tests locally
```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -v
```

## CI/CD
`.github/workflows/ci.yml` runs **build -> test -> package** on every push.
On `main` the image is pushed to GitHub Container Registry using the built-in
`GITHUB_TOKEN` (no secrets are stored in the repo).

## Repository layout
```
app/main.py                  Flask app (health, metrics, JSON logs)
tests/test_app.py            pytest tests
Dockerfile, docker-compose.yml
.github/workflows/ci.yml     pipeline
monitoring/prometheus.yml    scrape config
monitoring/alert_rules.yml   HighErrorRate alert
monitoring/loki/             Loki + Promtail config
monitoring/grafana/          datasource + dashboard provisioning
scripts/generate_traffic.sh  traffic generator
```
