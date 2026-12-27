import json
import logging

from fastapi.testclient import TestClient

from src.app import app
from src.logging_config import JSONFormatter

client = TestClient(app)


def test_endpoints():
    for path in ("/", "/health", "/ready", "/api/items", "/api/items/3"):
        assert client.get(path).status_code == 200
    for path in ("/api/items/0", "/api/items/4", "/nope"):
        assert client.get(path).status_code == 404


def test_metrics_do_not_grow_with_the_address():
    for n in range(5):
        client.get(f"/api/items/{n}")
        client.get(f"/made-up-{n}")
    text = client.get("/metrics").text
    assert 'endpoint="/api/items/{item_id}"' in text
    assert 'endpoint="unmatched"' in text
    assert "made-up" not in text


def test_log_lines_keep_their_extra_fields():
    record = logging.makeLogRecord({"msg": "Request processed", "path": "/x", "status": 200})
    line = json.loads(JSONFormatter().format(record))
    assert (line["message"], line["path"], line["status"]) == ("Request processed", "/x", 200)
