"""Offline tests for the provider registry: local default, configured OpenAI-compatible providers, key safety.

No internet: the only server is a fake HTTP server on 127.0.0.1 with an ephemeral port.
"""
import json
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from replicator import config
from replicator.llm import client

LOCAL_DEFAULT = "http://127.0.0.1:9090/v1/chat/completions"
SECRET = "sk-live-never-log-this-42"


@pytest.fixture
def services(tmp_path, monkeypatch):
    """Write services.json at a temporary path and point config.PATH at it."""
    path = tmp_path / "services.json"
    monkeypatch.setattr(config, "PATH", path)

    def write(models):
        path.write_text(json.dumps({"models": models}))

    return write


@pytest.fixture
def fake_server():
    """An OpenAI-compatible endpoint on loopback; records the path, headers and body it receives."""
    seen = {}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            seen["path"] = self.path
            seen["auth"] = self.headers.get("Authorization")
            seen["body"] = json.loads(self.rfile.read(n))
            payload = json.dumps({"choices": [{"message": {"content": "ok"}}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *args):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{srv.server_port}/v1", seen
    finally:
        srv.shutdown()
        srv.server_close()
        t.join(timeout=2)


def provider(**kw):
    row = {"id": "fake", "label": "Fake cloud", "base_url": "http://127.0.0.1:1/v1",
           "model": "fake-model", "api_key_env": "REPLICATOR_TEST_KEY", "extra": {}}
    row.update(kw)
    return row


def test_default_is_unchanged_and_local_engines_still_resolve(services):
    services([])
    assert client.engines() == list(client.ENGINES) == ["dirk", "coder", "agent", "strata"]
    url, model, headers, extra = client.engine("dirk")
    assert (url, model) == (LOCAL_DEFAULT, "dirk")
    assert headers == {"Content-Type": "application/json"}
    assert extra == {"chat_template_kwargs": {"reasoning_effort": "xhigh"}}
    # a local engine with no template kwargs adds nothing to the body
    assert client.engine("coder")[3] == {}


def test_configured_provider_sends_bearer_and_extra_json(services, fake_server, monkeypatch):
    base, seen = fake_server
    monkeypatch.setenv("REPLICATOR_TEST_KEY", "sk-test-123")
    services([provider(base_url=base, extra={"temperature": 0.2, "model": "ignored-override"})])
    assert "fake" in client.engines()
    assert client.chat([{"role": "user", "content": "hi"}], "fake") == "ok"
    assert seen["path"] == "/v1/chat/completions"
    assert seen["auth"] == "Bearer sk-test-123"
    assert seen["body"]["model"] == "fake-model"      # extra cannot replace the resolved model
    assert seen["body"]["temperature"] == 0.2
    assert seen["body"]["messages"] == [{"role": "user", "content": "hi"}]


def test_full_endpoint_is_not_doubled(services):
    services([provider(base_url="https://example.invalid/v1/chat/completions", api_key_env="")])
    assert client.engine("fake")[0] == "https://example.invalid/v1/chat/completions"


def test_missing_env_var_gives_a_clear_error_without_the_key(services, monkeypatch):
    monkeypatch.delenv("REPLICATOR_TEST_KEY", raising=False)
    services([provider(base_url="https://example.invalid/v1")])
    with pytest.raises(ValueError) as err:
        client.engine("fake")
    assert "REPLICATOR_TEST_KEY" in str(err.value)
    assert "services.json" in str(err.value)
    assert SECRET not in str(err.value)


def test_malformed_rows_are_dropped_and_local_ids_win(services):
    services([
        "not an object",
        {"id": "no-url", "model": "m"},
        {"id": "no-model", "base_url": "https://example.invalid/v1"},
        {"id": "", "base_url": "https://example.invalid/v1", "model": "m"},
        {"id": "bad-url", "base_url": "ftp://example.invalid/v1", "model": "m"},
        {"id": "bad-extra", "base_url": "https://example.invalid/v1", "model": "m", "extra": []},
        {"id": "bad-env", "base_url": "https://example.invalid/v1", "model": "m", "api_key_env": 42},
        {"id": "dirk", "base_url": "https://example.invalid/v1", "model": "m"},  # local id wins
        {"id": "ok", "base_url": "https://example.invalid/v1", "model": "m"},    # label defaults to id
    ])
    rows = config.load()["models"]
    # config keeps the syntactically valid duplicate; the registry lets the local id win
    assert [r["id"] for r in rows] == ["dirk", "ok"]
    assert rows[1]["label"] == "ok" and rows[1]["api_key_env"] == ""
    assert "ok" in client.engines()
    assert client.engines().count("dirk") == 1
    assert "bad-url" not in client.engines() and "bad-extra" not in client.engines()
    assert client.engine("dirk")[0] == LOCAL_DEFAULT


def test_inline_key_is_dropped_and_never_logged_or_raised(services, fake_server, monkeypatch, caplog):
    base, seen = fake_server
    monkeypatch.setenv("REPLICATOR_TEST_KEY", "sk-env-ok")
    # A row that wrongly carries the key itself: config.load() rebuilds known fields only, so the value is gone.
    services([provider(base_url=base, api_key=SECRET)])
    cfg = config.load()
    assert SECRET not in json.dumps(cfg)
    assert "api_key" not in cfg["models"][0]

    caplog.set_level(logging.DEBUG)
    assert client.chat([{"role": "user", "content": "hi"}], "fake") == "ok"
    assert seen["auth"] == "Bearer sk-env-ok"
    assert SECRET not in caplog.text

    monkeypatch.delenv("REPLICATOR_TEST_KEY")
    with pytest.raises(ValueError) as err:
        client.engine("fake")
    assert SECRET not in str(err.value)

    # save() must not put the key back on disk either.
    config.save(cfg)
    assert SECRET not in config.PATH.read_text()
