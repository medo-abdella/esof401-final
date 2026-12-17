import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.main import app  # noqa: E402


def client():
    return app.test_client()


def test_health_returns_ok():
    res = client().get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_create_and_list_todo():
    c = client()
    res = c.post("/todos", json={"title": "write report"})
    assert res.status_code == 201
    titles = [t["title"] for t in c.get("/todos").get_json()]
    assert "write report" in titles


def test_create_todo_without_title_fails():
    assert client().post("/todos", json={}).status_code == 400


def test_error_endpoint_returns_500():
    assert client().get("/error").status_code == 500


def test_metrics_endpoint_exposes_counter():
    c = client()
    c.get("/health")
    body = c.get("/metrics").get_data(as_text=True)
    assert "http_requests_total" in body
