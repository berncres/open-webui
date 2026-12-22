import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from role_harness.app import app

client = TestClient(app)
UNSUPPORTED_DRAFT = "Testing status: complete\nDeployment status: verified"
SUPPORTED_PROMPT = 'Draft. Evidence: test log "pytest: 42 passed, 0 failed".'


def test_both_fixture_roles_can_run_real_gate_and_fail_closed_without_evidence():
    for identity, expected_role in (("fixture-admin", "admin"), ("fixture-user", "user")):
        response = client.post(
            "/api/fixture/d35-outlet",
            headers={"x-fixture-identity": identity},
            json={"prompt": "Draft.", "draft": UNSUPPORTED_DRAFT},
        )
        assert response.status_code == 200
        assert response.json()["role"] == expected_role
        assert response.json()["content"] == (
            "Testing status: unknown — not yet verified\n"
            "Deployment status: unknown — not yet verified"
        )


def test_both_fixture_roles_preserve_claim_supported_by_current_turn_evidence():
    for identity in ("fixture-admin", "fixture-user"):
        response = client.post(
            "/api/fixture/d35-outlet",
            headers={"x-fixture-identity": identity},
            json={"prompt": SUPPORTED_PROMPT, "draft": "Testing status: complete"},
        )
        assert response.status_code == 200
        assert response.json()["content"] == "Testing status: complete"


def test_wrong_role_is_denied_without_returning_draft_content():
    response = client.get(
        "/api/fixture/admin-config",
        headers={"x-fixture-identity": "fixture-user"},
    )
    assert response.status_code == 403
    assert "scope" not in response.text
    assert UNSUPPORTED_DRAFT not in response.text


def test_unknown_identity_is_denied_without_returning_draft_content():
    response = client.post(
        "/api/fixture/d35-outlet",
        headers={"x-fixture-identity": "fixture-wrong-role"},
        json={"prompt": "Draft.", "draft": UNSUPPORTED_DRAFT},
    )
    assert response.status_code == 401
    assert UNSUPPORTED_DRAFT not in response.text


def test_browser_harness_exposes_role_and_api_controls():
    response = client.get("/harness")
    assert response.status_code == 200
    assert "fixture-admin" in response.text
    assert "fixture-user" in response.text
    assert "/api/fixture/d35-outlet" in response.text
    assert "/api/fixture/admin-config" in response.text
