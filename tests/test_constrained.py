import io
import json
import urllib.error

from replicator.llm import client


class Reply(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def capture(monkeypatch, reject_schema=False):
    sent = []

    def fake_urlopen(req, timeout=None):
        body = json.loads(req.data)
        sent.append(body)
        if reject_schema and "response_format" in body:
            raise urllib.error.HTTPError(req.full_url, 400, "unsupported", {}, io.BytesIO(b""))
        return Reply(json.dumps({"choices": [{"message": {"content": "{}"}}]}).encode())

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    return sent


def test_plain_chat_sends_no_response_format(monkeypatch):
    sent = capture(monkeypatch)
    client.chat([{"role": "user", "content": "hi"}], "local")
    assert "response_format" not in sent[0]


def test_a_schema_is_sent_in_the_openai_wrapper_form(monkeypatch):
    sent = capture(monkeypatch)
    client.chat([{"role": "user", "content": "hi"}], "local", schema=client.BLUEPRINT_SCHEMA)
    rf = sent[0]["response_format"]
    assert rf["type"] == "json_schema" and rf["json_schema"]["schema"]["required"] == ["title", "dimensions", "parts"]


def test_a_server_that_rejects_schemas_gets_the_plain_request(monkeypatch):
    sent = capture(monkeypatch, reject_schema=True)
    assert client.chat([{"role": "user", "content": "hi"}], "local", schema=client.BLUEPRINT_SCHEMA) == "{}"
    assert len(sent) == 2 and "response_format" not in sent[1]


def test_constrained_decoding_is_off_unless_asked_for(monkeypatch):
    monkeypatch.delenv("REPLICATOR_CONSTRAINED", raising=False)
    monkeypatch.setattr("replicator.config.load", lambda: {"endpoints": [{"name": "lab", "constrained": True}]})
    assert client.constrained("local") is False
    assert client.constrained("lab") is True
    monkeypatch.setenv("REPLICATOR_CONSTRAINED", "1")
    assert client.constrained("local") is True
