"""Small To-Do API used for the ESOF401 final assignment.

Endpoints:
  GET  /health        -> application status
  GET  /metrics       -> Prometheus metrics
  GET  /todos         -> list to-dos
  POST /todos         -> create a to-do   {"title": "..."}
  GET  /slow          -> deliberately slow request (1-3 s)
  GET  /error         -> deliberately failing request (HTTP 500)
"""
import json
import logging
import os
import random
import sys
import time

from flask import Flask, Response, g, jsonify, request
from prometheus_client import (CONTENT_TYPE_LATEST, Counter, Histogram,
                               generate_latest)

# Put YOUR name / student ID here (or set APP_OWNER) so it shows up in logs,
# which makes the screenshots count as personal evidence.
APP_OWNER = os.getenv("APP_OWNER", "Name Surname - StudentID")


# ---------------------------------------------------------------- logging --
class JsonFormatter(logging.Formatter):
    """Format every log record as one JSON line (easy for Loki to parse)."""

    def format(self, record):
        payload = {
            "time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname.lower(),
            "message": record.getMessage(),
            "owner": APP_OWNER,
        }
        extra = getattr(record, "extra_fields", None)
        if extra:
            payload.update(extra)
        return json.dumps(payload)


handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("todo")
logger.setLevel(logging.INFO)
logger.handlers = [handler]
logger.propagate = False

# ---------------------------------------------------------------- metrics --
REQUEST_COUNT = Counter(
    "http_requests_total", "Total HTTP requests",
    ["method", "endpoint", "status"])
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds", "HTTP request latency in seconds",
    ["endpoint"])

# ------------------------------------------------------------------- app --
app = Flask(__name__)
TODOS = []  # in-memory storage is enough for this assignment


@app.before_request
def start_timer():
    g.start = time.time()


@app.after_request
def record_metrics(response):
    # Use the route pattern, not the raw path, to keep label cardinality low.
    endpoint = request.url_rule.rule if request.url_rule else "unknown"
    if endpoint != "/metrics":
        elapsed = time.time() - g.start
        REQUEST_COUNT.labels(request.method, endpoint,
                             response.status_code).inc()
        REQUEST_LATENCY.labels(endpoint).observe(elapsed)
        log = logger.error if response.status_code >= 500 else (
            logger.warning if response.status_code >= 400 else logger.info)
        log("request handled", extra={"extra_fields": {
            "method": request.method, "path": request.path,
            "status": response.status_code,
            "duration_ms": round(elapsed * 1000, 1)}})
    return response


@app.get("/health")
def health():
    return jsonify(status="ok", owner=APP_OWNER, todos=len(TODOS))


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.get("/todos")
def list_todos():
    return jsonify(TODOS)


@app.post("/todos")
def create_todo():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify(error="title is required"), 400
    todo = {"id": len(TODOS) + 1, "title": title}
    TODOS.append(todo)
    return jsonify(todo), 201


@app.get("/slow")
def slow():
    time.sleep(random.uniform(1, 3))
    return jsonify(status="slow response")


@app.get("/error")
def error():
    raise RuntimeError("simulated failure")


@app.errorhandler(Exception)
def handle_exception(exc):
    from werkzeug.exceptions import HTTPException
    if isinstance(exc, HTTPException):
        return jsonify(error=exc.description), exc.code
    logger.error("unhandled exception: %s", exc)
    return jsonify(error="internal server error"), 500


if __name__ == "__main__":
    logger.info("starting application")
    app.run(host="0.0.0.0", port=5000)
