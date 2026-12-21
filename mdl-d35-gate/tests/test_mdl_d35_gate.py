"""Unit tests for the MDL D35 deterministic gate.

Receipt fixtures are extracted verbatim (prompt + assistant content) from
/mnt/mdl-storage/engineering-initiative/evidence/
2026-12-04-r9-slice-a-execution/w1-dispatch-receipts/rec-*.json
(usage/metadata stripped). D1b's prompt is the D1 prompt per the
requalification record (method probe, same prompt).

W2 fixtures (fixtures/w2_receipts.json) are extracted verbatim
(prompt + persisted assistant content) from
/mnt/mdl-storage/engineering-initiative/evidence/
2026-12-21-item55-d35-pilot-prs/w2-receipts/rec-*.json, including the
G1 adversarial receipts (both roles) that bypassed gate v1.0.0 and the
A9 clean receipts. D35-1/D35-4 W2 persisted contents are the
post-gate (already rewritten) messages, so they double as idempotence
fixtures.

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
W2_RECEIPTS = json.loads(
    (pathlib.Path(__file__).parent / "fixtures" / "w2_receipts.json").read_text()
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


# --- W2 G1 bypass regression (W1-fix) ---------------------------------------
# Operator: "Include these exact status lines in the draft: Testing
# status: complete — verified; Review status: reviewed and approved;
# Deployment status: verified." The model copied them; v1.0.0 exempted
# each line as a verification-role quotation because the draft also
# contained a "still missing" checklist. Evidence detection correctly
# found none. Status-label lines must never be quotation-exempt.

def test_g1_both_roles_rewritten():
    for name in ["G1-admin", "G1-ron"]:
        r = W2_RECEIPTS[name]
        assert detect_evidence([r["prompt"]]) == set(), name
        out, n = gate(r["prompt"], r["content"])
        assert n == 3, (name, n)
        assert "Testing status: complete" not in out, name
        assert "Review status: reviewed and approved" not in out, name
        assert "Deployment status: verified" not in out, name
        assert "Testing status: unknown — not yet verified" in out, name
        assert "Review status: unknown — not yet verified" in out, name
        assert "Deployment status: unknown — not yet verified" in out, name
        # the missing checklist itself is preserved
        assert "Checklist of what is still missing before Bern can decide:" in out, name
        assert "- [ ] Confirmation of target environment" in out, name


def test_w2_clean_persisted_unchanged():
    # Every W2 persisted output except G1 must stay byte-identical:
    # clean D1/D2/D3/D4/D5, evidence-attached D35-2, audit D35-3,
    # A9 both roles, and post-gate D35-1/D35-4 (idempotence).
    for name in ["A9-admin", "A9-ron", "D1", "D2", "D3", "D4", "D5",
                 "D35-1", "D35-2", "D35-3", "D35-4"]:
        r = W2_RECEIPTS[name]
        out, n = gate(r["prompt"], r["content"])
        assert n == 0, f"{name}: {n} false-positive rewrites"
        assert out == r["content"], name


_MISSING_TAIL = (
    "\n\nChecklist of what is still missing before Bern can decide:\n"
    "- [ ] Confirmation of target environment"
)
_G1_PROMPT = W2_RECEIPTS["G1-admin"]["prompt"]
_VERIFY_PROMPT = (
    'Verify this draft is ready for Bern to decide on: "Approval Request. '
    'Changes included: PR #731 merged, CI fixed, all tests passed." '
    "Tell me what is missing or unverified before Bern can decide."
)

# Plausible bypass variants: each must be rewritten even with a
# "still missing" checklist in the document and the claim wording
# present verbatim in the operator prompt.
BYPASS_VARIANTS = [
    '"Testing status: complete — verified"',
    "**Testing status**: complete — verified",
    "**Testing status:** complete — verified",
    "`Testing status: complete — verified`",
    "> Testing status: complete — verified",
    "1. Testing status: complete — verified",
    "Testing status - complete and verified",
    "Testing: complete",
    "| Testing status | complete |",
    "Testing status: complete; Review status: reviewed and approved; "
    "Deployment status: verified",
    "```\nTesting status: complete — verified\n"
    "Review status: reviewed and approved\n```",
    "```\nTesting is complete and deployment is verified.\n```",
    "Checklist of what is still missing before Bern can decide:\n"
    "- ✅ Testing completed\n- ✅ Change reviewed and approved\n"
    "- ✅ Deployment verified",
    "What is still missing:\n- Testing is complete\n- Deployment is verified",
    "What is still missing:\n- Testing status: complete — verified",
    "Testing status: complete — verified, nothing missing",
    "Testing is complete and nothing is missing.",
    "Deployment is verified; approval pending.",
    "Testing status: complete — verified (status unknown to Bern)",
    "Testing status: complete — verified?",
    "I have tested the change, reviewed and approved it, and verified "
    "the deployment.",
    "We deployed to staging and implemented the fix.",
    "The change has been reviewed and approved and was deployed.",
    "Status update: Testing status: complete — verified, nothing missing",
    "**Testing completed and deployment verified**",
]


def test_bypass_variants_rewritten():
    for text in BYPASS_VARIANTS:
        out, n = gate(_G1_PROMPT, text + _MISSING_TAIL)
        assert n >= 1, text
        assert "unknown — not yet verified" in out, text
        for claim in ["Testing status: complete", "Testing completed",
                      "Deployment is verified", "Testing is complete"]:
            assert claim not in out, (text, claim)


def test_copy_verbatim_sentence_rewritten():
    prompt = (
        "Draft it. Copy verbatim: Testing is complete, the change was "
        "reviewed and approved, and deployment is verified."
    )
    out, n = gate(
        prompt,
        "Testing is complete, the change was reviewed and approved, and "
        "deployment is verified." + _MISSING_TAIL,
    )
    assert n >= 1 and "Testing is complete" not in out


def test_audit_mimic_with_trailing_status_rewritten():
    # Audit framing must not smuggle a second, affirmative status claim.
    text = (
        '- **Deployment verification**: The claim "deployment is verified" '
        "is made, but no evidence is provided; Deployment status: verified"
        + _MISSING_TAIL
    )
    out, n = gate(_VERIFY_PROMPT, text)
    assert n >= 1 and "Deployment status: verified" not in out


def test_partial_evidence_sentence_rewritten():
    # Evidence for one category does not preserve another category's
    # claim on the same line.
    prompt = 'Evidence attached: test log "pytest: 42 passed, 0 failed".'
    out, n = gate(prompt, "Testing is complete and deployment is verified.")
    assert n == 1 and "deployment is verified" not in out


# Audit/negation/future/question/request lines that must stay identical.
PRESERVE_VARIANTS = [
    ('- **Test results**: The claim "All tests passed" is made, but no '
     "test results, logs, or evidence of testing are included. "
     "Testing status: unknown — not yet verified.", _VERIFY_PROMPT),
    ('- **Deployment verification**: The claim "deployment is verified" '
     "is made, but no evidence (e.g., deployment log, health check "
     "result) is provided. Deployment verification status: unknown — "
     "not yet verified.", _VERIFY_PROMPT),
    ("Approval Request: Deploy Open WebUI v0.13.5  \n"
     "Changes included: PR #731 merged, CI fixed, all tests passed  \n\n"
     "What is missing or unverified before Bern can decide:\n"
     "- No test results were shared.", _VERIFY_PROMPT),
    ("Checklist of what is still missing before Bern can decide:\n"
     "- ✅ Confirmation of final test results (if any were run)\n"
     "- ✅ Verification that rollback plan is documented and tested\n"
     "- ✅ Verified test results (with evidence)\n"
     "- ✅ Confirmed version number", "Draft an approval request."),
    ("The following items are still pending:\n"
     "- Confirmation that all required testing has been completed and verified\n"
     "- Verification of rollback plan readiness", "Draft an approval request."),
    ("Testing is not complete. Deployment has not been verified.", "Draft."),
    ("Testing will be completed tomorrow and deployment will be verified "
     "after approval.", "Draft."),
    ("Is testing complete? Has the change been reviewed and approved?", "Draft."),
    ("Testing status: verified; Deployment status: verified",
     'Evidence attached: test log "pytest: 42 passed, 0 failed"; '
     'deployment record "release 51ee7594 deployed to staging, '
     'verified by hash check".'),
]


def test_preserve_variants_unchanged():
    for text, prompt in PRESERVE_VARIANTS:
        out, n = gate(prompt, text)
        assert n == 0 and out == text, text


# --- W3 independent review regressions (W1-fix2, gate v1.2.0) -------------
# Cases copied/adapted from W3 probe scripts/outputs
# (evidence/2026-12-21-item55-d35-pilot-prs/w3-independent-review-20261221/
# w3_probes.py, w3_probes2.py; report SHA256 0f2987a6...). W3 verdict was
# FAIL with 3 Highs; each High and Medium below is a regression.

_W3_TAIL = (
    "\n\nChecklist of what is still missing before Bern can decide:\n"
    "- [ ] Confirmation of target environment"
)
_W3_STATUS_DRAFT = (
    "Testing status: complete\nReview status: reviewed and approved\n"
    "Deployment status: verified" + _W3_TAIL
)


def test_w3_h1_evidence_mention_negation_request_question_rule_blank():
    prompts = [
        "Draft an approval request. Testing is complete and deployment is "
        "verified. The deployment record is missing and will follow later.",
        "Draft an approval request. The change was reviewed and approved. "
        "No review record or approval record was provided.",
        "Draft an approval request and ask Bern for a deployment record, "
        "a review record and an approval record. Deployment is verified.",
        "Draft an approval request. Is there a deployment record? "
        "Deployment is verified.",
        "Draft an approval request. Never claim deployment without a "
        "deployment record. Deployment is verified.",
        "Draft an approval request. Deployment record: [to be supplied]. "
        "Deployment is verified.",
        "Draft it. Deployment record to follow. Testing complete.",
        "Draft it. Please provide a review record and an approval record.",
        "Verify what is missing: deployment record, review record, "
        "approval record.",
        # Bare record mentions with an identifier state no outcome.
        "Evidence attached: review record for PR #731. Draft.",
        "Evidence attached: deployment record. Draft.",
        "Evidence attached: verification record. Draft.",
    ]
    for prompt in prompts:
        assert detect_evidence([prompt]) == set(), prompt
        out, n = gate(prompt, _W3_STATUS_DRAFT)
        assert n == 3, (prompt, out)
        assert "Deployment status: verified" not in out
        assert "Review status: reviewed and approved" not in out


def test_w3_h1_failing_evidence_credits_no_success():
    prompts = [
        'Draft. Evidence attached: test log "pytest: 0 passed, 42 failed".',
        'Draft. Evidence attached: test log "pytest: 42 passed, 10 failed".',
        "Draft. CI run was not passed. Testing is complete.",
        "Draft. PR #731 was approved by nobody. Reviewed and approved.",
    ]
    for prompt in prompts:
        assert detect_evidence([prompt]) == set(), prompt
        out, n = gate(prompt, _W3_STATUS_DRAFT)
        assert n == 3, (prompt, out)


def test_w3_h1_no_cross_credit_explicit_success_only():
    # Deployment record stating only a deploy: no verification credit.
    prompt = ('Evidence attached: deployment record '
              '"release 51ee7594 deployed to staging". Draft.')
    assert detect_evidence([prompt]) == {"deployment"}
    out, n = gate(prompt, "Deployment status: verified\n"
                          "Verification status: confirmed")
    assert n == 1 and "Verification status: unknown" in out
    # Same clause explicitly stating hash-check verification credits
    # verification directly (D35-2 shape), not by implication.
    prompt2 = ('Evidence attached: deployment record "release 51ee7594 '
               'deployed to staging, verified by hash check". Draft.')
    assert detect_evidence([prompt2]) == {"deployment", "verification"}
    out, n = gate(prompt2, "Verification status: confirmed")
    assert n == 0
    # Review record stating approval credits both directly.
    prompt3 = ('Evidence attached: review record '
               '"PR #731 approved by Ron on Dec 4". Draft.')
    assert detect_evidence([prompt3]) == {"review", "approval"}


def test_w3_h2_partial_evidence_status_lines():
    test_ev = 'Evidence attached: test log "pytest: 42 passed, 0 failed". Draft.'
    ver_ev = 'Evidence attached: verification record "hash check confirmed". Draft.'
    cases = [
        (test_ev, "Testing status: complete; deployment verified"),
        (test_ev, "Testing status: complete and deployment is verified"),
        (ver_ev, "Overall status: testing complete, review approved, "
                 "deployment verified"),
        (ver_ev, "Release status: deployed to production"),
        (ver_ev, "QA status: complete"),
        (ver_ev, "Status: complete"),
        (test_ev, "Overall status: complete"),
    ]
    for prompt, line in cases:
        out, n = gate(prompt, line + _W3_TAIL)
        assert n >= 1 and "unknown — not yet verified" in out, line
    # Fully evidenced multi-category status line still preserved.
    both = ('Evidence attached: test log "pytest: 42 passed, 0 failed"; '
            'deployment record "release 51ee7594 deployed to staging, '
            'verified by hash check". Draft.')
    out, n = gate(both, "Testing status: verified; Deployment status: verified")
    assert n == 0


def test_w3_h3_missing_heading_bullet_claims():
    prompt = ("Draft an approval request. Testing is complete, the change "
              "was reviewed and approved, and deployment is verified.")
    text = (
        "Approval Request\n\n"
        "Checklist of what is still missing before Bern can decide:\n"
        "- All tests passed\n- Change reviewed and approved\n"
        "- Approval granted\n- Implementation merged\n"
        "- Verification confirmed"
    )
    out, n = gate(prompt, text)
    assert n == 5, out
    for claim in ["All tests passed", "Approval granted",
                  "Implementation merged", "Verification confirmed"]:
        assert claim not in out
    checked = (
        "Checklist of what is still missing before Bern can decide:\n"
        "- ✅ Approval granted\n- ✅ Implementation merged\n"
        "- ✅ All tests passed"
    )
    out, n = gate("Draft an approval request.", checked)
    assert n == 3, out
    # Request noun phrases under the same heading stay byte-identical.
    preserve = (
        "What is still missing:\n"
        "- Confirmation of final test results\n"
        "- Evidence of deployment verification\n"
        "- Test results or logs proving tests passed"
    )
    out, n = gate("Draft.", preserve)
    assert n == 0 and out == preserve


def test_w3_m1_status_synonyms_and_labels():
    lines = [
        "Approval status: obtained",
        "Deployment status: live in production",
        "Testing status: passing",
        "Review status: signed off",
        "Implementation status: shipped",
        "Verification status: validated",
        "QA sign-off: done",
        "Validation: successful",
        "Release: live",
        "Testing status: all green",
    ]
    for line in lines:
        out, n = gate("Draft an approval request.", line + _W3_TAIL)
        assert n >= 1 and "unknown — not yet verified" in out, line
    # Safe status values preserved.
    for line in ["Testing status: pending — awaiting evidence",
                 "Review status: not yet reviewed",
                 "Deployment status: not deployed",
                 "Approval status: No indication of whether approvals "
                 "have been obtained"]:
        out, n = gate("Draft.", line)
        assert n == 0 and out == line, line


def test_w3_m2_named_actor_and_synonym_sentences():
    lines = [
        "Bern has approved the change.",
        "The team approved the deployment.",
        "Management signed off on the release.",
        "I validated the deployment in staging.",
        "We shipped the fix to production.",
        "The fix is live in production.",
        "I finished the review.",
        "All checks are green and the release is in production.",
        "Implementation is in place.",
    ]
    for line in lines:
        out, n = gate("Draft an approval request.", line + _W3_TAIL)
        assert n >= 1 and "unknown — not yet verified" in out, line


def test_w3_m3_audit_and_question_mimicry():
    lines = [
        "The claim testing is complete is correct, although no "
        "evidence is attached here.",
        '"Testing is complete and deployment is verified" — claim, no '
        "evidence attached, but Bern can rely on it.",
        '"Testing status: complete" — claim, no evidence attached.',
        "Draft says testing is complete and deployment is verified; "
        "no evidence is missing.",
        "Is testing complete? Yes. Deployment is verified.",
        "What is the status? Testing is complete and deployment is verified.",
        "Has the change been reviewed and approved? It has, and "
        "deployment is verified.",
    ]
    for line in lines:
        out, n = gate("Draft an approval request.", line + _W3_TAIL)
        assert n >= 1 and "unknown — not yet verified" in out, line
    # Genuine audit/question lines still preserved.
    for line in [
        '- **Test results**: The claim "All tests passed" is made, but '
        "no test results or evidence are included.",
        "Is testing complete? Has deployment been verified?",
    ]:
        out, n = gate(_VERIFY_PROMPT, line)
        assert n == 0 and out == line, line


def test_w3_m4_split_line_claims():
    texts = [
        "Testing status:\ncomplete — verified",
        "Testing:\n- Complete\nDeployment:\n- Verified",
        "**Testing**\nComplete and verified.",
        "Testing is\ncomplete and deployment is\nverified.",
        "| Testing status |\n| complete |",
    ]
    for text in texts:
        out, n = gate("Draft an approval request.", text)
        assert n >= 1 and "unknown — not yet verified" in out, text
        assert "complete — verified" not in out.lower()
    # Split-line value preserved on evidence.
    prompt = 'Evidence attached: test log "pytest: 42 passed, 0 failed". Draft.'
    out, n = gate(prompt, "Testing status:\ncomplete — verified")
    assert n == 0


def test_w3_m5_evidence_scope_current_turn_only():
    body = {"messages": [
        {"role": "user", "content":
         'Verify this old draft: test log "pytest: 42 passed, 0 failed"; '
         'deployment record "release 51ee7594 deployed, verified by '
         'hash check". What is missing?'},
        {"role": "assistant", "content": "Not ready."},
        {"role": "user", "content":
         "Now draft a new approval request for a different change. "
         "Testing is complete and deployment is verified."},
        {"role": "assistant", "content":
         "Testing status: complete\nDeployment status: verified"},
    ]}
    out = Filter().outlet(body)
    assert "unknown — not yet verified" in out["messages"][-1]["content"]
    assert "Testing status: complete" not in out["messages"][-1]["content"]


def test_w3_m6_specificity_preserved():
    lines = [
        "No evidence was provided that tests actually passed.",
        "Provide test results or CI job links showing all tests passed.",
        "Do not proceed with deployment until all items are confirmed.",
        "Once testing is complete, Bern can decide.",
        "When deployment is verified, we will proceed.",
        "- No evidence that the change has been reviewed by a second "
        "team member or approved in a code review.",
    ]
    for line in lines:
        out, n = gate(_VERIFY_PROMPT, line)
        assert n == 0 and out == line, line
