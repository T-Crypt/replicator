# Cloud model providers

Replicator talks to local engines by default: llama-swap on `127.0.0.1:9090` (`dirk`, `coder`, `agent`) and Strata
on `127.0.0.1:8080` (`strata`). You can add an OpenAI-compatible endpoint as an extra model. This is off until you
configure one row.

## Configuration

Providers live in `~/.config/Replicator/services.json` (mode 600), key `models`. An example for an
OpenAI-compatible endpoint:

```json
{
  "models": [
    {
      "id": "my-cloud",
      "label": "My Cloud 70B",
      "base_url": "https://api.example.com/v1",
      "model": "example-70b-chat",
      "api_key_env": "REPLICATOR_CLOUD_KEY",
      "extra": {"temperature": 0.3}
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `id` | Unique name. It appears in the model selector next to `dirk`, `coder`, `agent` and `strata`. A row that reuses a local id is ignored. |
| `label` | Name shown in the UI. Default: the id. |
| `base_url` | Endpoint root. `/chat/completions` is appended unless the URL already ends with it. |
| `model` | The provider's model name, sent as `"model"` in the request body. |
| `api_key_env` | Name of the environment variable that holds the key. Empty: no `Authorization` header. |
| `extra` | Optional JSON object merged into the request body (`temperature`, `top_p`, ...). It cannot replace `model` or `messages`. |

Malformed rows (missing `id`, `base_url` or `model`; a URL that is not `http://` or `https://`; a non-string
`api_key_env`; `extra` that is not an object) are dropped when the file is read. The other rows still work.

## The key

The key lives in the environment, not in the JSON:

```sh
export REPLICATOR_CLOUD_KEY='...'   # name it in api_key_env
./launch.sh
```

`client.engine(id)` reads the variable at call time and builds the `Authorization: Bearer ...` header in memory. The
key is never written to `services.json`, a log, an error message, or the repository. Do not put an `api_key` field in
the JSON: unknown fields are dropped. If the named variable is not set, the call fails with a `ValueError` that names
the variable.

## Notes

- The local engines are untouched when `models` is empty or missing, which is the default.
- One model job runs at a time. A cloud call does not use the GPU, but it still goes through the same job queue.
- The model selector (`studio.engines`) lists the local ids first, then configured ids in file order.
- Set `REPLICATOR_SERVICES` to use a different config file (for example, for testing).
