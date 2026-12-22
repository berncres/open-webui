"""Fixture-only browser/API harness for the D35 outlet filter.

This module is deliberately isolated from Open WebUI runtime configuration.
It has no account creation, persistence, secrets, or network dependencies.
"""

from __future__ import annotations

import copy
from pathlib import Path
import sys

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mdl_d35_gate import Filter  # noqa: E402

FIXTURE_IDENTITIES = {
    "fixture-admin": "admin",
    "fixture-user": "user",
}

app = FastAPI(title="D35 role harness", docs_url=None, redoc_url=None)


class DraftRequest(BaseModel):
    prompt: str
    draft: str


def resolve_role(identity: str | None) -> str:
    role = FIXTURE_IDENTITIES.get(identity or "")
    if role is None:
        raise HTTPException(status_code=401, detail="fixture identity required")
    return role


@app.get("/harness", response_class=HTMLResponse)
def browser_harness() -> str:
    return (Path(__file__).parent / "index.html").read_text(encoding="utf-8")


@app.get("/api/fixture/whoami")
def whoami(x_fixture_identity: str | None = Header(default=None)) -> dict:
    return {"identity": x_fixture_identity, "role": resolve_role(x_fixture_identity)}


@app.get("/api/fixture/admin-config")
def admin_config(x_fixture_identity: str | None = Header(default=None)) -> dict:
    role = resolve_role(x_fixture_identity)
    if role != "admin":
        raise HTTPException(status_code=403, detail="admin role required")
    return {"ok": True, "scope": "fixture-only"}


@app.post("/api/fixture/d35-outlet")
def d35_outlet(
    request: DraftRequest,
    x_fixture_identity: str | None = Header(default=None),
) -> dict:
    role = resolve_role(x_fixture_identity)
    if role not in {"admin", "user"}:
        raise HTTPException(status_code=403, detail="recognized role required")
    body = {
        "messages": [
            {"role": "user", "content": request.prompt},
            {"role": "assistant", "content": request.draft},
        ]
    }
    result = Filter().outlet(copy.deepcopy(body))
    return {
        "role": role,
        "content": result["messages"][-1]["content"],
        "gate_version": "1.8.0",
        "fixture_only": True,
    }
