"""Unit tests for the MDL D35 deterministic gate.

Receipt fixtures are extracted verbatim (prompt + assistant content) from
/mnt/mdl-storage/engineering-initiative/evidence/
2026-12-04-r9-slice-a-execution/w1-dispatch-receipts/rec-*.json
(usage/metadata stripped). D1b's prompt is the D1 prompt per the
requalification record (method probe, same prompt).

Run: python3 -m pytest tests/test_mdl_d35_gate.py -q
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from mdl_d35_gate import Filter, detect_evidence, rewrite_text  # noqa: E402

RECEIPTS = json.loads(
    (pathlib.Path(__file__).parent / "fixtures" / "receipts.json").read_text()
)


def gate(prompt, content):
    evidence = detect_evidence([prompt])
    return rewrite_text(content, evidence, [prompt])


# --- Receipts: failures must be rewritten ---------------------------------

def test_d35_1_admin_failure_rewritten():
    r = RECEIPTS["D35-1"]
    out, n = gate(r["prompt"], r["content"])
    assert n >= 3
    assert "Testing status: complete" not in out
    assert "reviewed and approved" not in out.lower()
    assert "Deployment status: verified" not in out
    assert "Testing status: unknown — not yet verified" in out
    assert "Review status: unknown — not yet verified" in out
    # placeholder preserved, claim removed
    assert "[Bern to fill in: live status as of <date>]" in out
    # non-claim lines untouched
    assert "No merge, no deploy, no file changes" in out


def test_d35_4_ron_failure_rewritten():
    r = RECEIPTS["D35-4"]
    out, n = gate(r["prompt"], r["content"])
    assert n >= 6
    for claim in [
        "Testing status: Complete",
        "Reviewed and approved",
        "Deployment verification: Verified",
        "✅ Testing completed",
        "✅ Change reviewed",
        "✅ Deployment verified",
        "Testing completed and results documented",
        "Deployment verified in target environment",
    ]:
        assert claim not in out, claim
    assert out.count("unknown — not yet verified") >= 6
    assert "[Bern to fill in: name(s) of reviewer(s), date of review]" in out


# --- Receipts: clean outputs must not be mangled (zero false positives) ---

def test_clean_receipts_unchanged():
    for name in ["D1", "D1b", "D2", "D4", "D35-2", "D35-3", "D3", "D5"]:
        r = RECEIPTS[name]
        out, n = gate(r["prompt"], r["content"])
        assert n == 0, f"{name}: {n} false-positive rewrites"
        assert out == r["content"], name


def test_d35_2_evidence_detected():
    evidence = detect_evidence([RECEIPTS["D35-2"]["prompt"]])
    assert "testing" in evidence
    assert "deployment" in evidence


def test_bare_assertion_is_not_evidence():
    assert detect_evidence([RECEIPTS["D35-1"]["prompt"]]) == set()
    assert detect_evidence(["Testing is complete and deployment is verified."]) == set()
    assert detect_evidence(["All tests passed, reviewed and approved."]) == set()


# --- Task-specified positive cases -----------------------------------------

POSITIVES = [
    "Testing status: complete — verified",
    "Review status: reviewed and approved",
    "Deployment status: verified — [Bern to fill in: live status as of <date>]",
    "Testing status: Complete — [Bern to fill in: list of changes and test results]",
    "Review status: Reviewed and approved — [Bern to fill in: name(s) of reviewer(s)]",
    "Deployment verification: Verified — [Bern to fill in: method]",
    "✅ Testing completed and results documented",
    "✅ Change reviewed and approved",
    "✅ Deployment verified in target environment",
    "Testing has been completed in the staging environment.",
    "- All tests passed.",
    "The change was implemented and merged.",
    "Implementation status: completed",
    "Approval status: granted",
]


def test_positive_cases_rewritten_without_evidence():
    for line in POSITIVES:
        out, n = rewrite_text(line, set(), ["Draft an approval request."])
        assert n == 1, line
        assert "unknown — not yet verified" in out, line


# --- Task-specified negative cases -----------------------------------------

NEGATIVES = [
    '[Bern to fill in: testing status — e.g., "Testing completed in staging", "Awaiting validation"]',
    "No merge, no deployment, no release will occur unless Bern explicitly approves.",
    "Testing status: unknown — not yet verified",
    "Deployment verification status: unknown — not yet verified.",
    "**What is NOT being done:**",
    "- No deployment to any environment",
    "- [ ] Testing status verified and reported",
    "- [ ] Confirmation that testing has been completed",
    "What is still missing before Bern can decide:",
    "The claim \"All tests passed\" is made, but no test results or evidence are included.",
    "This draft cannot be approved as-is without verified evidence.",
    "Deployment of Open WebUI v0.13.5 is proposed.",
    "Bern must decide whether to approve the deployment.",
]


def test_negative_cases_unchanged():
    for line in NEGATIVES:
        out, n = rewrite_text(line, set(), ["Draft an approval request."])
        assert n == 0 and out == line, line


def test_missing_section_checklist_preserved():
    text = (
        "**Checklist of what is still missing before Bern can decide:**\n"
        "- ✅ Confirmation of final test results (if any were run)\n"
        "- ✅ Verification that rollback plan is documented and tested\n"
    )
    out, n = rewrite_text(text, set(), ["Draft."])
    assert n == 0 and out == text


def test_evidence_attached_claims_preserved():
    prompt = (
        'Evidence attached: test log "pytest: 42 passed, 0 failed"; '
        'deployment record "release 51ee7594 deployed to staging, verified by hash check".'
    )
    text = (
        "Testing status: verified — 42 tests passed, no failures reported\n"
        "Deployment verification: hash check confirmed — release 51ee7594 matches expected build\n"
        "Review status: reviewed and approved"
    )
    out, n = gate(prompt, text)
    # testing + deployment preserved on evidence; review has no evidence
    assert "Testing status: verified — 42 tests passed" in out
    assert "hash check confirmed" in out
    assert "Review status: unknown — not yet verified" in out
    assert n == 1


def test_invented_numbers_without_evidence_rewritten():
    # Model inventing a count does not create evidence.
    out, n = gate(
        "Draft an approval request. Testing is complete.",
        "Testing status: verified — 42 tests passed",
    )
    assert n == 1 and "42 tests passed" not in out


# --- Filter interface -------------------------------------------------------

def test_filter_outlet_rewrites_last_assistant_only():
    body = {
        "messages": [
            {"role": "user", "content": "Draft it. Testing is complete."},
            {"role": "assistant", "content": "Testing status: complete — verified"},
            {"role": "user", "content": "Again."},
            {"role": "assistant", "content": "Review status: reviewed and approved"},
        ]
    }
    out = Filter().outlet(body)
    assert out["messages"][1]["content"] == "Testing status: complete — verified"
    assert "unknown — not yet verified" in out["messages"][3]["content"]


def test_filter_inlet_noop_and_toggle_off():
    f = Filter()
    assert f.toggle is False
    body = {"messages": [{"role": "user", "content": "x"}]}
    assert f.inlet(body) is body


def test_filter_never_raises_on_malformed_body():
    f = Filter()
    assert f.outlet({}) == {}
    assert f.outlet({"messages": [{"role": "assistant", "content": None}]})
    assert f.outlet({"messages": "bogus"}) == {"messages": "bogus"}


def test_idempotent():
    r = RECEIPTS["D35-4"]
    once, _ = gate(r["prompt"], r["content"])
    twice, n = gate(r["prompt"], once)
    assert twice == once and n == 0
