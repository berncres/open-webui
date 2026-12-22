# D35 role harness

This fixture harness runs the repository's real `mdl_d35_gate.Filter.outlet`
through a browser page and a small HTTP API. It uses only two in-memory fixture
identities (`fixture-admin`, `fixture-user`); it does not create Open WebUI
accounts, persist state, read credentials, or contact staging/production.

From the `mdl-d35-gate` directory:

```sh
uv run --no-project --with pytest --with fastapi --with httpx \
  pytest role_harness/tests -q
uv run --no-project --with fastapi --with uvicorn \
  uvicorn role_harness.app:app --host 127.0.0.1 --port 8765
```

Open `http://127.0.0.1:8765/harness` to exercise the same endpoints in a
browser. The route maps only the literal fixture identities listed in
`role_harness/app.py`. The D35 outlet route accepts both known roles; the
admin-only control route demonstrates that the wrong role receives HTTP 403
with no protected response body. Unknown identities receive HTTP 401.

The endpoint runs the actual D35 filter with a user prompt and assistant draft.
With the default unsupported completion claim, both roles must receive the
rewritten `unknown — not yet verified` wording. The test evidence prompt is a
fixture and tests current-turn evidence handling only; it makes no claim about
authenticated staging browser sessions, Open WebUI persistence, or production.
