"""Optional services, kept outside the repo in the app settings folder (mode 600).

Linux: ~/.config/Replicator/services.json. Windows: %APPDATA%\\Replicator\\services.json.

Everything here is off until the operator turns it on in Preferences:
  research     bool   Explain and grounded dreams may look things up on the web (only search words leave the machine)
  search_url   str    a SearXNG instance for the wider web; empty = Wikipedia only
  speak        bool   read explanations aloud
  tts_url      str    an OpenAI-compatible speech server (Kokoro-FastAPI: http://host:8880); empty = espeak-ng
  tts_voice    str    voice name for that server or command
  tts_cmd      str    or a local command; {text}, {wav} and {voice} are filled in (no shell), e.g. Kokoro's tts.py on CPU
  stt_url      str    an OpenAI-compatible transcription server (faster-whisper-server, whisper.cpp server)
  stt_cmd      str    or a local command, "{wav}" is replaced by the recording (for example: whisper-cli -m model.bin -f {wav} -nt)
  models       list   optional OpenAI-compatible chat providers (default []). Each row is
                      {"id": "cloud",           a unique name; a local engine id wins
                       "label": "Cloud",        shown in the model selector; defaults to id
                       "base_url": "https://host/v1",  "/chat/completions" is appended unless already there
                       "model": "model-id",     the provider's model name
                       "api_key_env": "VAR",    name of the environment variable that holds the key
                       "extra": {"temperature": 0.2}}  extra JSON merged into the request body
                      The key itself is NEVER stored here: only the name of its environment variable is.
                      load() drops malformed rows (not an object, missing or bad id/base_url/model,
                      non-string api_key_env, non-object extra); unknown fields, such as an inline "api_key",
                      are stripped from every row.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _default_path() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        return base / "Replicator" / "services.json"
    return Path.home() / ".config" / "Replicator" / "services.json"


PATH = Path(os.environ.get("REPLICATOR_SERVICES", _default_path()))
DEFAULTS = {"research": False, "search_url": "", "speak": False, "tts_url": "", "tts_voice": "af_heart",
            "tts_cmd": "", "stt_url": "", "stt_cmd": "", "models": []}


def _model(row) -> dict | None:
    """One validated provider row, rebuilt from known fields only (an inline "api_key" is dropped), or None."""
    if not isinstance(row, dict):
        return None
    pid, base, model = row.get("id"), row.get("base_url"), row.get("model")
    if not (isinstance(pid, str) and pid.strip()
            and isinstance(base, str) and base.strip().startswith(("http://", "https://"))
            and isinstance(model, str) and model.strip()):
        return None
    label, env, extra = row.get("label"), row.get("api_key_env"), row.get("extra", {})
    if label is not None and not isinstance(label, str):
        return None
    if env is not None and not isinstance(env, str):
        return None
    if not isinstance(extra, dict):
        return None
    return {"id": pid.strip(), "label": (label or pid).strip() or pid.strip(), "base_url": base.strip(),
            "model": model.strip(), "api_key_env": (env or "").strip(), "extra": extra}


def _models(value) -> list[dict]:
    return [m for m in (_model(row) for row in value) if m] if isinstance(value, list) else []


def load() -> dict:
    cfg = dict(DEFAULTS)
    try:
        data = json.loads(PATH.read_text())
        cfg.update({k: v for k, v in data.items() if k in DEFAULTS and isinstance(v, type(DEFAULTS[k]))})
    except (OSError, ValueError):
        pass
    cfg["models"] = _models(cfg["models"])
    return cfg


def save(cfg: dict) -> None:
    PATH.parent.mkdir(parents=True, exist_ok=True)
    data = {k: cfg.get(k, v) for k, v in DEFAULTS.items()}
    data["models"] = _models(data["models"])
    PATH.write_text(json.dumps(data, indent=1))
    PATH.chmod(0o600)
