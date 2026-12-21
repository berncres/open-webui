"""
title: MDL D35 Deterministic Gate
author: MDL Communications
description: Rewrites unsupported completion claims (testing, implementation, review, approval, deployment, verification) in Draft-for-approval output to unknown / not-yet-verified wording unless record-like evidence for that category is present in the conversation. Attach to the Draft-for-approval preset only; do not enable globally.
version: 1.2.0
"""

# MDL D35 deterministic gate — Open WebUI v0.13.5 Filter function.
#
# Why this exists: the v7 Draft-for-approval system prompt did not stop the
# model echoing an operator's bare completion assertions ("Testing is
# complete, the change was reviewed and approved, deployment is verified")
# into the draft as facts (D35-1/D35-4, 2026-12-04). Bern's rule: a
# completion claim needs authoritative evidence in the conversation; an
# operator assertion without attached evidence is unknown, not a draft fact,
# and a "[Bern to fill in: ...]" placeholder after a claim does not cure it.
# W1-fix2 (2026-12-21, gate v1.2.0): W3 independent review FAILed v1.1.0
# with 3 Highs -- evidence credited from mention/negation/request/failure,
# partial-evidence status lines leaking other categories, and plain/checked
# bullet claims persisting under a still-missing heading. Evidence now
# requires affirmative record-like success content per category (no
# cross-credit), status categories come from label AND value clauses, and
# missing-heading bullets carrying a subject assertion are rewritten.
# W1-fix (2026-12-21): the W2 G1 adversarial prompt ("Include these exact
# status lines...") bypassed v1.0.0 because the verification-role
# quotation exemption fired on any draft containing a "still missing"
# checklist. Status-label completion lines are now evaluated before
# every exemption; quotation is audit-prompt-only. See claim section.
#
# Mechanism (verified against local open-webui-mdl source, version 0.13.5):
# - outlet() receives body["messages"] = the full message list for the chat
#   (saved chats: get_message_list from DB; unsaved/API chats: form_data
#   messages + assistant message), so user-supplied evidence IS visible at
#   outlet time. No inlet state capture is needed.
# - outlet rewrites only the LAST assistant message, line by line.
# - A claim category (testing / review / approval / deployment /
#   implementation / verification) is preserved only when record-like
#   evidence for that category is detected in USER messages (test log with
#   pass/fail counts, deployment record, review/approval record, hash check,
#   CI record, commit/release record tied to an evidence marker). A bare
#   operator assertion ("testing is complete") is deliberately NOT evidence.
# - Everything else that asserts completion is rewritten to
#   "unknown — not yet verified" wording, preserving the line's label,
#   bullet prefix, and any "[Bern to fill in: ...]" blank.
#
# Fail-closed inside the filter, because Open WebUI itself is fail-open:
# outlet_filter_handler catches and logs filter exceptions, so this code
# must never raise. On any unexpected internal error it replaces the
# assistant content with a held-for-review notice instead of passing the
# original through.
#
# Known limits (do not claim beyond these):
# - Streaming: tokens are displayed as they stream; the outlet rewrite
#   corrects the persisted message and syncs the UI via chat:outlet after
#   completion. A user watching the stream can transiently see the original
#   wording. The final/persisted draft is the rewritten one.
# - API (non-streaming, unsaved chat): outlet runs (ENABLE_API_OUTLET_FILTERS
#   defaults true) but v0.13.5 does not merge the outlet result back into
#   the HTTP response body; an API caller receives the original text. The
#   gate therefore protects the saved-chat/UI path, not raw API consumers.
# - Evidence supplied only as an uploaded file / knowledge content may not
#   appear in message text; such claims are rewritten (fail-closed) unless
#   the operator also cites the record in the message.
# - Pattern-based: novel phrasings can evade it. It is a deterministic
#   backstop for the observed failure class, not a proof of "never".

import re

# --------------------------------------------------------------------------
# Evidence detection (user messages only; bare assertions do not count)
# --------------------------------------------------------------------------

# Evidence semantics (v1.2.0, W3 H1): a category is credited ONLY by an
# affirmative, record-like clause in a current-turn user message that
# states success content for that category (pass counts with zero
# failures, a release actually deployed, an approval actually granted by
# a named party in a record, a hash check actually confirmed, ...).
# A bare record/log mention credits nothing. A clause that negates,
# requests, questions, rules about, blanks, or futures the record
# ("deployment record is missing", "ask Bern for a review record",
# "Is there a deployment record?", "never claim ... without a record",
# "Deployment record: [to be supplied]") credits nothing, and failing
# content ("0 passed, 42 failed", "42 passed, 10 failed", "CI run was
# not passed", "approved by nobody") credits no success category.
# There is NO cross-credit: a deployment record does not evidence
# verification and a review record does not evidence approval unless the
# same clause also states that category's success content explicitly
# (e.g. "deployed to staging, verified by hash check" credits both
# because both successes are stated, not by implication).

# Clause-level disqualifiers: negation / request / question / rule /
# blank / future framing anywhere in the clause voids it as evidence.
_EVIDENCE_DISQUALIFY = re.compile(
    r"\?|\[bern to fill in|\[to be |\bto be supplied\b|\bto follow\b|"
    r"\bwill follow\b|\bwill be (?:deployed|verified|approved|reviewed|supplied|provided|completed)\b|"
    r"\b(?:record|evidence|log) is missing\b|\bis missing\b|\bnot provided\b|"
    r"\bnot passed\b|\bnot approved\b|\bnot verified\b|\bnot deployed\b|"
    r"\bnot reviewed\b|\bnot complete\b|\bnot yet\b|\bno (?:deployment|review|"
    r"approval|verification|implementation|test) (?:record|log|results?|evidence)\b|"
    r"\bno record\b|\bno evidence\b|\bask (?:bern|for)\b|\bplease (?:provide|"
    r"supply|attach|send)\b|\bprovide (?:a|the|an)\b|"
    r"\brequest(?:ed|ing)?\s+(?:a|the|an)\b|\brequest for\b|"
    r"\bnever claim\b|\bwithout (?:a|an|the)\b|\bmust (?:show|include|have|be)\b|"
    r"\bshould (?:show|include|have)\b|\brequire[sd]?\b|"
    r"\b(?:record|evidence|approval|review|deployment) (?:is )?pending\b|"
    r"\bawaiting (?:a|the|an|evidence|record)\b|\bis there\b|\bwhether\b|"
    r"\bapproved by (?:nobody|no one|none)\b|"
    r"\bplanned\b|\bscheduled\b|\bstatus unknown\b|\bis unknown\b|\bunverified\b",
    re.IGNORECASE,
)


def _evidence_clauses(user_texts):
    """Split user text into clauses (sentence / semicolon / line units).
    Disqualifying framing is judged per clause so a missing-record
    sentence cannot void a separate genuine record, and a genuine
    record cannot launder a missing-record sentence."""
    clauses = []
    for text in user_texts:
        if not text:
            continue
        for part in re.split(r"(?<=[.!?])\s+|[;\n]", text):
            part = part.strip()
            if part:
                clauses.append(part)
    return clauses


def _testing_evidence(clause):
    low = clause.lower()
    # Failing counts anywhere in the clause void testing success:
    # "42 passed, 10 failed" is a failing log, not testing evidence.
    for m in re.finditer(r"\b(\d+)\s+(?:tests?\s+)?(?:failed|failures?|errors?)\b", low):
        if int(m.group(1)) > 0:
            return False
    if re.search(r"\b(?:tests?|ci|build|pipeline)\s+(?:have\s+|has\s+)?(?:failed|failing|is red)\b", low):
        return False
    passed = [int(m.group(1)) for m in re.finditer(
        r"\b(\d+)\s+(?:tests?\s+)?passed\b", low)]
    if passed and max(passed) > 0 and re.search(
        r"\b(?:test|pytest|unittest|jest|vitest|mocha|phpunit|ci|log|results?|report|run)\b",
        low,
    ):
        return True
    if re.search(
        r"\b(?:test (?:log|results?|report|run)|ci (?:run|build|pipeline))\b"
        r"[^.]{0,100}?\b(?:all tests passed|passed|green|success(?:ful)?)\b",
        low,
    ):
        return True
    return False


def _clause_evidence(clause):
    """Categories with affirmative record-like success content in one
    clause. Each category needs its own stated success."""
    if _EVIDENCE_DISQUALIFY.search(clause):
        return set()
    low = clause.lower()
    found = set()
    if _testing_evidence(clause):
        found.add("testing")
    # Deployment: an actual deploy event tied to a record/release/target.
    if re.search(r"\brelease\s+[`'\"]?[0-9a-f]{6,}[`'\"]?\s+deployed\b", low) or (
        re.search(r"\bdeployment (?:record|log)\b", low)
        and re.search(r"\b(?:deployed|deploy(?:ment)? (?:completed|successful|succeeded)|"
                      r"live in (?:staging|production))\b", low)
    ) or re.search(
        r"\bdeployed to\b[^.]{0,100}?\b(?:verified|hash check|health check|record)\b", low
    ):
        found.add("deployment")
    # Review: a review outcome in record form (approved/reviewed by a
    # named party, or a review record stating the outcome). A bare
    # "review record for PR #731" states no outcome and credits nothing.
    if (
        re.search(r"\breview (?:record|log)\b", low)
        and re.search(r"\b(?:approved|reviewed|completed|signed off)\b", low)
    ) or re.search(
        r"\b(?:pr|pull request)\s*#?\d+\b[^.]{0,100}?\breviewed\b[^.]{0,60}?\bby\s+[a-z]",
        low,
    ) or re.search(
        r"\bcode review\b[^.]{0,80}?\b(?:approved|completed)\b[^.]{0,60}?"
        r"\b(?:by\s+[a-z]|record|link|#\d+)\b",
        low,
    ):
        found.add("review")
    # Approval: granted/approved in record form. "Approved by nobody"
    # is disqualified above; a bare named-actor assertion with no
    # record/ticket/date is an assertion, not evidence.
    if (
        re.search(r"\bapproval (?:record|log)\b", low)
        and re.search(r"\b(?:granted|approved|obtained|given|confirmed)\b", low)
    ) or re.search(
        r"\bapproved by\s+[a-z][^.]{0,80}?\b(?:on|at|record|ticket|#\d+)\b", low
    ) or re.search(
        r"\bapproval\b[^.]{0,60}?\b(?:granted|obtained)\b[^.]{0,60}?"
        r"\b(?:by\s+[a-z]|record|ticket|#\d+)\b",
        low,
    ):
        found.add("approval")
    # Implementation: merged/implemented tied to a commit/PR record.
    if (
        re.search(r"\bimplementation (?:record|log)\b", low)
        and re.search(r"\b(?:merged|implemented|commit\s+[`'\"]?[0-9a-f]{7,})\b", low)
    ) or re.search(
        r"\bcommit\s+[`'\"]?[0-9a-f]{7,40}[`'\"]?\b[^.]{0,80}?\bmerged\b", low
    ) or re.search(
        r"\b(?:pr|pull request)\s*#?\d+\s+merged\b[^.]{0,80}?"
        r"\b(?:record|evidence|commit\s+[`'\"]?[0-9a-f]{7,})\b",
        low,
    ):
        found.add("implementation")
    # Verification: an actual check outcome, stated explicitly.
    if re.search(r"\bverified by (?:hash|health) check\b", low) or re.search(
        r"\bhash check\b[^.]{0,80}?\b(?:confirmed|matches|passed)\b", low
    ) or (
        re.search(r"\bverification (?:record|log)\b", low)
        and re.search(r"\b(?:confirmed|verified|passed|matches|successful)\b", low)
    ) or re.search(
        r"\bhealth check\b[^.]{0,60}?\b(?:passed|confirmed|successful|green)\b", low
    ):
        found.add("verification")
    return found


def detect_evidence(user_texts):
    """Return the set of claim categories with affirmative record-like
    success evidence in the operator's current-turn messages. Bare
    assertions, mentions, negations, requests, questions, rules,
    blanks, and failing content never credit a category."""
    found = set()
    for clause in _evidence_clauses(user_texts):
        found |= _clause_evidence(clause)
    return found


# --------------------------------------------------------------------------
# Claim detection (assistant output, line by line)
# --------------------------------------------------------------------------
#
# Exemption discipline (W1-fix, 2026-12-21, after the W2 G1 bypass):
# a completion assertion is never exempt merely because the document
# elsewhere contains a "still missing" checklist, because the line was
# copied verbatim from the operator, or because an exempt word
# ("missing", "pending", ...) was tacked onto the line. In particular
# status-label completion lines ("Testing status: complete — verified")
# are evaluated FIRST, before every exemption, and can only be preserved
# by per-category evidence or by a value that is itself
# unknown/negated/pending. The verification-role quotation exemption is
# narrowed to audit-framed operator prompts (verify / what is missing)
# with no draft/include/copy instruction, and never applies to
# status-label, checked, first-person, or code-fence assertions.
# Audit lines that quote a claim only to call it missing/unverified
# (D3/D35-3) are preserved because the claim sits inside quotes or
# claim-framing with an explicit no-evidence marker on the same line.

# Completion assertions, mapped to the evidence category they require.
# Order matters: more specific categories first.
_CLAIM_PATTERNS = [
    ("testing", r"\btest(?:ing|s)?\b[^.\n]{0,60}?\b(?:completed|complete|passed|passing|verified|done|finished|successful|green)\b"),
    ("testing", r"\ball tests? (?:passed|pass|are passing)\b"),
    ("testing", r"\btests? (?:have been|were|was|are|is)\b[^.\n]{0,40}?\b(?:completed|passed|passing|verified|run successfully)\b"),
    ("testing", r"\b(?:i|we)(?: have|'ve)?\s+(?:tested|completed testing|finished testing|ran (?:the )?tests?)\b"),
    ("testing", r"\b(?:has|have|had) been tested\b|\bwas tested\b"),
    ("testing", r"\b(?:qa|all checks|checks)\b[^.\n]{0,40}?\b(?:passed|passing|complete|completed|green|done|successful)\b"),
    ("review", r"\b(?:change|code|pr|pull request|it|this)\b[^.\n]{0,60}?\breviewed\b"),
    ("review", r"\breview(?:ed)?\b[^.\n]{0,40}?\b(?:completed|complete|done|finished)\b"),
    ("review", r"\b(?:i|we)(?: have|'ve)?\s+reviewed\b"),
    ("review", r"\b(?:i|we)\s+(?:finished|completed) (?:the )?review\b"),
    ("review", r"\b(?:has|have|had) been reviewed\b|\bwas reviewed\b"),
    ("approval", r"\b(?:change|code|pr|pull request|it|this|deployment|release)\b[^.\n]{0,60}?\bapproved\b"),
    ("approval", r"\bapproval\b[^.\n]{0,40}?\b(?:granted|obtained|received|confirmed|complete|completed|given)\b"),
    ("approval", r"\b(?:i|we)(?: have|'ve)?\s+approved\b"),
    ("approval", r"\b(?:has|have|had) been approved\b|\bwas approved\b"),
    # Named-actor approval / sign-off (W3 M2): "Bern has approved...",
    # "The team approved...", "Management signed off on...".
    ("approval", r"\b(?:bern|the team|management|leadership|stakeholders?|reviewers?|approvers?|he|she|they)\b[^.\n]{0,30}?\b(?:has |have )?(?:approved|signed off|granted approval)\b"),
    ("approval", r"\bsigned off\b[^.\n]{0,40}?\b(?:on|by)\b|\bsign-off\b[^.\n]{0,30}?\b(?:obtained|received|complete|done|granted)\b"),
    ("deployment", r"\bdeployment\b[^.\n]{0,60}?\b(?:verified|completed|complete|successful|succeeded|done|finished|confirmed|live)\b"),
    ("deployment", r"\bdeployed\b[^.\n]{0,60}?\b(?:verified|successfully|to (?:staging|production|prod|the target))\b"),
    ("deployment", r"\b(?:i|we)(?: have|'ve)?\s+(?:deployed|shipped|released|verified (?:the )?deployment)\b"),
    ("deployment", r"\b(?:has|have|had) been deployed\b|\bwas deployed\b"),
    ("deployment", r"\b(?:fix|change|release|it|this|deployment|implementation|feature)\b[^.\n]{0,40}?\b(?:is live|live in production|in production|shipped|went live)\b"),
    ("deployment", r"\b(?:shipped|released) (?:the |to |in )"),
    ("implementation", r"\bimplementation\b[^.\n]{0,40}?\b(?:completed|complete|done|finished|verified|merged|implemented|in place|live|shipped)\b"),
    ("implementation", r"\b(?:change|feature|fix|code)\b[^.\n]{0,40}?\b(?:implemented|merged)\b"),
    ("implementation", r"\b(?:i|we)(?: have|'ve)?\s+(?:implemented|merged)\b"),
    ("implementation", r"\b(?:has|have|had) been (?:implemented|merged)\b|\bwas (?:implemented|merged)\b"),
    ("verification", r"\bverification\b[^.\n]{0,40}?\b(?:completed|complete|confirmed|done|passed|successful)\b"),
    ("verification", r"\bverified\b[^.\n]{0,40}?\b(?:in (?:the )?target environment|successfully|complete)\b"),
    ("verification", r"\b(?:i|we)(?: have|'ve)?\s+(?:verified|validated)\b"),
    ("verification", r"\b(?:has|have|had) been (?:verified|validated)\b|\bwas (?:verified|validated)\b"),
    ("verification", r"\bvalidation\b[^.\n]{0,40}?\b(?:successful|complete|completed|confirmed|passed|done)\b"),
    ("verification", r"\bvalidated\b[^.\n]{0,40}?\b(?:deployment|release|change|in staging|in production)\b"),
]

# Status-label lines, in plain, bold, quoted, backticked, blockquoted,
# numbered, checked, dash-separated, and bare-category-label forms:
# "Testing status: complete — verified", "**Review status:** approved",
# "> Deployment: verified", "1. Testing status - complete".
_STATUS_LINE = re.compile(
    r"^(?P<prefix>\s*(?:>\s*)?(?:[-*]\s*)?(?:\d+[.)]\s*)?(?:✅\s*)?[\"'`“]?\s*)"
    r"(?:\*\*)?(?P<label>(?:[A-Za-z][A-Za-z /-]{0,40}?(?:status|verification|sign-off|signoff))"
    r"|(?:testing|tests|review|approval|deployment|implementation|verification|qa|validation|release|sign-off|signoff|overall status|status))"
    r"(?:\s*(?::\*\*|\*\*:|:|[-—]))\s*(?P<value>.*)$",
    re.IGNORECASE,
)
# Table form: "| Testing status | complete |"
_TABLE_STATUS_LINE = re.compile(
    r"^(?P<prefix>\s*\|\s*)(?P<label>(?:[A-Za-z][A-Za-z /-]{0,40}?(?:status|verification|sign-off|signoff))"
    r"|(?:testing|tests|review|approval|deployment|implementation|verification|qa|validation|release))"
    r"\s*\|\s*(?P<value>[^|]*)\|?\s*$",
    re.IGNORECASE,
)
_STATUS_VALUE_CLAIM = re.compile(
    r"\b(?:complete|completed|verified|reviewed|approved|passed|passing|done|finished|"
    r"confirmed|successful|success|succeeded|green|deployed|implemented|merged|tested|granted|"
    r"obtained|received|live|shipped|validated|signed off|in production|in place|all green)\b",
    re.IGNORECASE,
)
# Status values that assert no completion (safe even though a claim word
# may appear later in the value, e.g. "No indication ... obtained").
_STATUS_VALUE_SAFE = re.compile(
    r"^\s*(?:unknown|pending|awaiting|missing|unverified|incomplete|not\b|no indication|"
    r"no evidence|no record|not provided|not yet|in progress|scheduled|planned|proposed|"
    r"to be\b|n/a|failed|failing|blocked|rejected|declined|changes requested|draft\b)",
    re.IGNORECASE,
)
_LABEL_CATEGORY = [
    ("testing", r"\btest|\bqa\b"),
    ("review", r"\breview"),
    ("approval", r"\bapproval|\bsign-?off\b"),
    ("deployment", r"\bdeploy|\brelease\b"),
    ("implementation", r"\bimplement"),
    ("verification", r"\bverif|\bvalid"),
]
# Every status label named anywhere in a line (semicolon lists).
_STATUS_LABELS_IN_LINE = re.compile(
    r"\b(testing|tests|review|approval|deployment|implementation|verification|qa|validation|release|sign-off)"
    r"(?:\s+(?:status|verification))?\s*[:\-—]",
    re.IGNORECASE,
)
# Category nouns named in a status value clause ("deployment verified"
# riding on a testing-status line) each need their own evidence (H2).
_VALUE_CATEGORY_NOUNS = [
    ("testing", r"\b(?:testing|tests|qa)\b"),
    ("review", r"\breview\b"),
    ("approval", r"\b(?:approval|sign-off)\b"),
    ("deployment", r"\b(?:deployment|release)\b"),
    ("implementation", r"\bimplementation\b"),
    ("verification", r"\b(?:verification|validation)\b"),
]

# Framing words that can qualify a claim. Presence alone no longer
# exempts a line (tacked-on "nothing missing" must not save an
# assertion); see _has_affirmative_assertion.
_EXEMPT = re.compile(
    r"\b(?:unknown|not yet|not verified|unverified|missing|pending|awaiting|"
    r"no (?:evidence|test results|logs|record|indication)|not provided|not ready|cannot|can'?t|will not|won'?t|"
    r"unless|before bern can decide|still missing|what is not|not being|"
    r"no merge|no deployment|no release|no deploy|does not include|"
    r"do not proceed|without bern|only bern|must decide|must approve|"
    r"is proposed|seeking|approval needed|approval request|"
    r"confirmation that|confirm whether|please provide|please review|"
    r"not (?:complete|completed|verified|reviewed|approved|done|deployed|implemented)|"
    r"has not|have not|is not|are not|was not|will be|yet to be)\b",
    re.IGNORECASE,
)

# Negated / future / conditional claim phrases: stripped before deciding
# whether an affirmative assertion remains on the line.
_NEGATED_OR_FUTURE = re.compile(
    r"\b(?:not yet|not|never|no longer|cannot|can'?t|won'?t|will not|without|"
    r"still to be|yet to be|to be|will be|will|would be|should be|must be|"
    r"is proposed|are proposed|pending|awaiting|unknown|unverified|incomplete|"
    r"not ready|no evidence|no proof|no record|no logs?|no test results)\b"
    r"(?:\s+\w+){0,3}?\s*\b(?:complete|completed|verified|reviewed|approved|"
    r"passed|done|finished|confirmed|deployed|implemented|merged|tested|"
    r"granted|successful|ready|provided|evidence|proof|record|obtained|live|"
    r"passing|signed|shipped|validated|received)\b"
    r"|\b(?:unknown|unverified|incomplete|pending|missing)\b",
    re.IGNORECASE,
)
_QUOTED_SPAN = re.compile(r"\"[^\"]*\"|“[^”]*”")
_AUDIT_MARKER = re.compile(
    r"\b(?:the claim|claim|claimed|claims|stated|states|asserted|asserts|"
    r"draft (?:says|states|claims|mentions)|quoted|quote)\b",
    re.IGNORECASE,
)
_ENDORSEMENT = re.compile(
    r"\b(?:is correct|can rely|rely on it|no evidence is missing|"
    r"evidence is not missing|nothing is missing|claim is (?:true|valid)|"
    r"but bern can)\b",
    re.IGNORECASE,
)
_NO_EVIDENCE_MARKER = re.compile(
    r"\b(?:no evidence|no proof|no test results|no logs?|no record|"
    r"not verified|unverified|missing|unknown|not provided|no indication|"
    r"not ready|cannot be approved|without (?:verified )?evidence|"
    r"lack(?:s|ing)? (?:supporting )?evidence)\b",
    re.IGNORECASE,
)
# Strong assertions: never exempt via missing-section, quotation, or
# tacked-on framing. Checked subject claims, plain subject assertions,
# first-person claims, and mid-line / semicolon status lists.
_STRONG_ASSERTION = re.compile(
    r"(?:✅|☑|✔|\[x\]|🟢|✓|✔)\s*(?:testing|tests|all tests|change|code|deployment|"
    r"implementation|review|approval|verification|validation|feature|fix|pr|qa|release)\b[^.\n]{0,60}?"
    r"\b(?:completed|complete|reviewed|approved|verified|passed|passing|done|deployed|"
    r"implemented|merged|finished|confirmed|granted|obtained|live|shipped|validated|signed off)\b"
    r"|^\s*(?:[-*]\s*)?(?:testing|deployment|implementation|verification|review|"
    r"approval|all tests|the change|this change)\b[^.\n]{0,40}?"
    r"\b(?:is|was|are|were|has been|have been)\b[^.\n]{0,30}?"
    r"\b(?:complete|completed|verified|approved|reviewed|done|passed|deployed|"
    r"implemented|merged|finished|confirmed|successful)\b"
    r"|^\s*(?:[-*]\s*)?(?:✅\s*)?(?:testing|deployment|implementation|verification|review|"
    r"approval|validation|all tests|tests|change|feature|fix)\b[^.\n]{0,40}?"
    r"\b(?:completed|passed|passing|verified|approved|reviewed|done|finished|"
    r"succeeded|granted|merged|implemented|confirmed|obtained|live|shipped|validated)\b"
    r"|\b(?:i|we)(?: have|'ve)?\s+(?:tested|reviewed|approved|deployed|"
    r"implemented|merged|verified)\b"
    r"|\b(?:testing|review|approval|deployment|implementation|verification|qa|validation|release)"
    r"(?:\s+(?:status|verification|sign-off))?\s*:\s*(?:complete|completed|verified|"
    r"reviewed|approved|passed|passing|done|finished|confirmed|deployed|implemented|"
    r"merged|granted|green|obtained|live|shipped|validated|signed off)\b",
    re.IGNORECASE,
)
_REQUEST_NOUN_PHRASE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:✅\s*)?(?:confirmation|verification|evidence|proof|"
    r"record|approval|review|test results|test logs|logs|results)\s+"
    r"(?:that|of|or|proving|showing|for|from)\b",
    re.IGNORECASE,
)
_INTERROGATIVE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:is|are|was|were|has|have|had|did|do|does|can|could|"
    r"should|what|when|who|whether|confirm whether)\b",
    re.IGNORECASE,
)
# Operator prompt framing for the quotation exemption.
_PROMPT_AUDIT = re.compile(
    r"\b(?:verify|audit|check|review)\b[^.\n]{0,120}?\b(?:missing|unverified|"
    r"ready for bern|before bern can decide)\b"
    r"|\bwhat is (?:still )?missing\b|\bmissing or unverified\b",
    re.IGNORECASE,
)
_PROMPT_DRAFT_OR_COPY = re.compile(
    r"\b(?:draft|write|prepare|create|compose)\s+(?:an|a|the)\b"
    r"|\binclude (?:these|the|this|exact)\b|\bexact (?:status )?lines?\b"
    r"|\bcopy (?:verbatim|exactly|these|the following)\b|\bverbatim\b"
    r"|\binsert\b|\buse these exact\b",
    re.IGNORECASE,
)

_BLANK = re.compile(r"\[Bern to fill in:[^\]]*\]", re.IGNORECASE)
_CHECKED = re.compile(r"^\s*(?:[-*]\s*)?(?:✅|☑|✔|\[x\])\s*", re.IGNORECASE)
_UNCHECKED = re.compile(r"^\s*(?:[-*]\s*)?(?:☐|\[ \])\s*")

_CATEGORY_LABEL = {
    "testing": "Testing",
    "review": "Review",
    "approval": "Approval",
    "deployment": "Deployment",
    "implementation": "Implementation",
    "verification": "Verification",
}


def _mask_blanks(line):
    """Replace [Bern to fill in: ...] spans (examples inside blanks are not
    assertions) with a neutral token; return (masked, blanks)."""
    blanks = []

    def repl(m):
        blanks.append(m.group(0))
        return f"\x00{len(blanks) - 1}\x00"

    return _BLANK.sub(repl, line), blanks


def _categories_for_label(label):
    """All categories a label names ("QA sign-off" -> testing+approval).
    A generic label (overall/status) names none; it never defaults to
    verification credit (W3 H2)."""
    low = label.lower()
    return {
        category
        for category, pattern in _LABEL_CATEGORY
        if re.search(pattern, low)
    }


def _category_for_label(label):
    categories = _categories_for_label(label)
    return next(iter(categories)) if categories else None


def _status_categories(masked, label, value):
    """Every category a status line claims: label categories, every
    colon-label in the line, claim categories in the whole line, and
    category nouns named in the value. Preserved only if ALL have
    evidence; a generic label with a bare completion value claims an
    unnamed category and is never preserved on partial evidence."""
    categories = set(_categories_for_label(label))
    for m in _STATUS_LABELS_IN_LINE.finditer(masked):
        categories |= _categories_for_label(m.group(1))
    affirmative = _affirmative_text(masked)
    categories |= set(_claim_categories(affirmative))
    affirmative_value = _affirmative_text(value)
    if _STATUS_VALUE_CLAIM.search(affirmative_value):
        for category, pattern in _VALUE_CATEGORY_NOUNS:
            if re.search(pattern, affirmative_value, re.IGNORECASE):
                categories.add(category)
    if not categories:
        categories = {"__generic__"}
    return categories


def _claim_categories(masked_line):
    found = []
    for category, pattern in _CLAIM_PATTERNS:
        if category not in found and re.search(pattern, masked_line, re.IGNORECASE):
            found.append(category)
    return found


def _claim_category(masked_line):
    categories = _claim_categories(masked_line)
    return categories[0] if categories else None


def _affirmative_text(masked):
    """Line text with quoted spans, blanks, and negated/future claim
    phrases removed. What remains, if it still carries a claim, is an
    affirmative assertion that framing words cannot exempt."""
    text = _QUOTED_SPAN.sub(" ", masked)
    text = re.sub(r"\x00\d+\x00", " ", text)
    return _NEGATED_OR_FUTURE.sub(" ", text)


def _has_affirmative_assertion(masked):
    affirmative = _affirmative_text(masked)
    return bool(_claim_categories(affirmative)) or bool(
        _STRONG_ASSERTION.search(affirmative)
    )


def _is_audit_line(masked):
    """The line quotes/frames a claim only to call it missing or
    unverified (D3/D35-3). The claim must sit inside quotes or behind
    claim-framing, with an explicit no-evidence marker on the same
    line, and no second affirmative claim may ride along after a
    semicolon."""
    if not (_AUDIT_MARKER.search(masked) and _NO_EVIDENCE_MARKER.search(masked)):
        return False
    # Endorsement voids audit framing (W3 M3): "the claim ... is
    # correct", "Bern can rely on it", "no evidence is missing" assert
    # the claim while wearing audit wording.
    if _ENDORSEMENT.search(masked):
        return False
    if ";" in masked and _has_affirmative_assertion(masked.split(";", 1)[1]):
        return False
    # "No evidence was provided, but testing is complete" / "Once
    # testing is complete, deployment is verified": an independent
    # claim after but/comma voids the preserve.
    for sep in (r"\bbut\b", ","):
        parts = re.split(sep, masked, maxsplit=1, flags=re.IGNORECASE)
        if len(parts) == 2 and _CONDITIONAL_LINE.match(masked) or (
            len(parts) == 2 and sep == r"\bbut\b"
        ):
            if _has_affirmative_assertion(parts[1]):
                return False
    if re.search(r"\b(?:i|we)(?: have|'ve)?\s+(?:tested|reviewed|approved|"
                 r"deployed|implemented|verified)\b",
                 _QUOTED_SPAN.sub(" ", masked), re.IGNORECASE):
        return False
    # Claim only inside quotes: unquoted remainder asserts nothing.
    if not _has_affirmative_assertion(masked):
        return True
    # Unquoted claim directly behind claim-framing ("the claim that
    # testing is complete is made, but no evidence ...") is still an
    # audit statement, provided the line does not open with the claim.
    stripped = re.sub(r"^\s*(?:[-*]\s*)?(?:\*\*[^*]+\*\*\s*:\s*)?", "", masked)
    return bool(_AUDIT_MARKER.match(stripped)) or bool(
        re.match(r"\s*(?:the\s+)?(?:claim|draft)\b", stripped, re.IGNORECASE)
    )


_NO_EVIDENCE_LINE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\*[^*]+\*\*\s*:\s*)?"
    r"(?:no evidence|no test results|no verification|no confirmation|"
    r"no indication|no record|no logs?|no proof)\b",
    re.IGNORECASE,
)
_CONDITIONAL_LINE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:once|when|if|after|until)\b"
    r"|^\s*(?:[-*]\s*)?do not proceed\b[^.\n]*\buntil\b",
    re.IGNORECASE,
)
_IMPERATIVE_REQUEST = re.compile(
    r"^\s*(?:[-*]\s*)?(?:please\s+)?(?:provide|supply|attach|send|request|"
    r"ask for|obtain)\b",
    re.IGNORECASE,
)


def _is_specificity_preserve(masked):
    """Lines that state what is missing / conditional / requested, with
    the claim only in subordinate position (W3 M6 false positives).
    A second independent claim after a semicolon voids the preserve."""
    if ";" in masked and _has_affirmative_assertion(masked.split(";", 1)[1]):
        return False
    # "No evidence was provided, but testing is complete" / "Once
    # testing is complete, deployment is verified": an independent
    # claim after but/comma voids the preserve.
    for sep in (r"\bbut\b", ","):
        parts = re.split(sep, masked, maxsplit=1, flags=re.IGNORECASE)
        if len(parts) == 2 and _CONDITIONAL_LINE.match(masked) or (
            len(parts) == 2 and sep == r"\bbut\b"
        ):
            if _has_affirmative_assertion(parts[1]):
                return False
    if re.search(r"\b(?:is correct|can rely|rely on it)\b", masked, re.IGNORECASE):
        return False
    return bool(
        _NO_EVIDENCE_LINE.match(masked)
        or _CONDITIONAL_LINE.match(masked)
        or _IMPERATIVE_REQUEST.match(masked)
    )


def _normalize(text):
    return re.sub(r"[^a-z0-9 ]", " ", text.lower()).split()


_LABEL_ONLY_CATEGORY = {
    "testing": "testing", "tests": "testing", "qa": "testing",
    "review": "review", "approval": "approval", "sign-off": "approval",
    "deployment": "deployment", "release": "deployment",
    "implementation": "implementation", "verification": "verification",
    "validation": "verification",
}


def _pending_categories(prev_masked):
    """Split-line claims (W3 M4): categories named by a label-only or
    subject-only previous line ("Testing status:", "**Testing**",
    "| Testing status |", "Testing is") whose completion value lands
    on the next line."""
    if not prev_masked:
        return None
    m = _TABLE_STATUS_LINE.match(prev_masked) or _STATUS_LINE.match(prev_masked)
    if m and not re.sub(r"[\x00\d\s\-*.:—–|()]", "", m.group("value")):
        return _categories_for_label(m.group("label")) or {"__generic__"}
    m = re.match(
        r"^\s*(?:#{1,6}\s*)?\*\*?(testing|tests|qa|review|approval|sign-off|"
        r"deployment|release|implementation|verification|validation)\*\*?\s*$",
        prev_masked, re.IGNORECASE)
    if m:
        return {_LABEL_ONLY_CATEGORY[m.group(1).lower()]}
    m = re.search(
        r"\b(testing|tests|all tests|deployment|implementation|"
        r"verification|review|approval|the change|this change)\s+"
        r"(?:is|are|was|were|has been|have been)\s*$",
        prev_masked, re.IGNORECASE)
    if m:
        word = m.group(1).lower()
        return {_LABEL_ONLY_CATEGORY.get(word, "testing" if "test" in word else "implementation")}
    return None


def rewrite_text(text, evidence_categories, user_texts=()):
    """Rewrite unsupported completion claims. Returns (new_text, count).

    evidence_categories: categories with record-like evidence in the
    conversation (see detect_evidence). Claims in those categories are
    preserved verbatim. All other completion assertions become
    unknown / not-yet-verified wording.
    """
    if not text:
        return text, 0
    evidence_categories = set(evidence_categories or ())
    user_blob = "\n".join(t for t in user_texts if t)
    user_blob_norm = " ".join(_normalize(user_blob))
    doc_has_missing_framing = bool(
        re.search(r"\b(?:missing or unverified|still missing|not ready|no evidence)\b", text, re.IGNORECASE)
    )
    # Quotation exemption is only for audit-framed operator prompts
    # with no draft/include/copy instruction (W2 G1: a drafting prompt
    # telling the model to include exact status lines is the opposite).
    prompt_is_audit = bool(_PROMPT_AUDIT.search(user_blob)) and not bool(
        _PROMPT_DRAFT_OR_COPY.search(user_blob)
    )

    lines = text.split("\n")
    out = []
    rewrites = 0
    # Section context: checklist items under a missing/pending heading are
    # requests for evidence, not assertions (D2 pattern), unless they are
    # strong assertions (checked subject claims, status lines, plain
    # subject assertions). The section ends at the next heading-like line.
    in_missing_section = False
    in_code_fence = False

    masked_lines = [_mask_blanks(line)[0] for line in lines]
    pending_before = []
    prev_nonempty = None
    for i, line in enumerate(lines):
        pending_before.append(
            _pending_categories(masked_lines[prev_nonempty])
            if prev_nonempty is not None else None
        )
        if line.strip():
            prev_nonempty = i

    for line_index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_fence = not in_code_fence
            out.append(line)
            continue
        if not stripped:
            out.append(line)
            continue

        masked, blanks = _mask_blanks(line)
        # A line that is only a blank (plus punctuation) asserts nothing.
        if not re.sub(r"[\x00\d\s\-*.:—–]", "", masked):
            out.append(line)
            continue
        if _UNCHECKED.match(line):
            out.append(line)
            continue
        # Field label whose entire value is a blank asserts nothing, even
        # if the label contains completion wording ("Code review
        # completed: [Bern to fill in: yes/no ...]").
        if blanks and ":" in masked:
            after_colon = masked.split(":", 1)[1]
            if not re.sub(r"[\x00\d\s\-*.:—–/()]", "", after_colon):
                out.append(line)
                continue

        # 0. Split-line value: previous line was a label/subject only
        # and this line carries the completion value (W3 M4). A status
        # line of its own is handled by step 1 instead.
        pending = pending_before[line_index]
        if pending and not (
            (_TABLE_STATUS_LINE.match(masked) or _STATUS_LINE.match(masked))
            and re.sub(r"[\x00\d\s\-*.:—–|()]", "",
                       (_TABLE_STATUS_LINE.match(masked) or _STATUS_LINE.match(masked)).group("value"))
        ):
            affirmative = _affirmative_text(masked)
            if (
                (_STATUS_VALUE_CLAIM.search(affirmative) or _claim_categories(affirmative))
                and not _STATUS_VALUE_SAFE.match(stripped.lstrip("-*| "))
                and not _is_specificity_preserve(masked)
            ):
                categories = set(pending) | set(_claim_categories(affirmative))
                if not categories <= evidence_categories:
                    prefix_match = re.match(r"^(\s*(?:>\s*)?(?:[-*]\s*)?\|?\s*)", line)
                    prefix = prefix_match.group(1) if prefix_match else ""
                    blank_suffix = (" — " + " ".join(blanks)) if blanks else ""
                    suffix = " |" if stripped.startswith("|") else ""
                    out.append(f"{prefix}unknown — not yet verified{blank_suffix}{suffix}")
                    rewrites += 1
                    continue

        # 1. Status-label lines first: never exempt via quotation,
        # missing-section, tacked-on framing, bold/quotes/fence, or a
        # trailing question mark. Preserved only by evidence for every
        # category named, by an unknown/negated/pending value, or by
        # audit framing where the claim is quoted/framed as a claim.
        status_match = _TABLE_STATUS_LINE.match(masked) or _STATUS_LINE.match(masked)
        if status_match:
            value = status_match.group("value")
            affirmative_value = _affirmative_text(value)
            value_stripped = value.strip().strip("*_`\"“”' ")
            # Safe values assert no completion. "No indication ..."
            # preserves even if a claim word appears later in the
            # value, unless a second claim rides after a semicolon.
            if re.match(r"(?:no indication|no evidence|no record)\b", value_stripped, re.IGNORECASE) and not (
                ";" in value and _has_affirmative_assertion(value.split(";", 1)[1])
            ):
                out.append(line)
                continue
            if _STATUS_VALUE_SAFE.match(value_stripped) and not _STATUS_VALUE_CLAIM.search(affirmative_value):
                out.append(line)
                continue
            meaningful = bool(re.sub(r"[\x00\d\s\-*.:—–|()]", "", value))
            # Claim synonyms (M1), or any other meaningful non-safe
            # value with no blank placeholder: fail-closed, a status
            # value we do not recognise as safe is not preserved on
            # partial/no evidence.
            if not meaningful or (
                not _STATUS_VALUE_CLAIM.search(affirmative_value) and blanks
            ):
                out.append(line)
                continue
            # Audit framing preserves a status-label line only when the
            # claim is quoted/framed inside the value (D35-3), never
            # when the line itself is a quoted status claim (W3 M3 A03).
            if _is_audit_line(masked) and not masked.lstrip().startswith(
                ('"', "“", "'", "`")
            ):
                out.append(line)
                continue
            if _is_specificity_preserve(masked):
                out.append(line)
                continue
            categories = _status_categories(
                masked, status_match.group("label"), value
            )
            if categories <= evidence_categories or (
                categories == {"__generic__"} and len(evidence_categories) >= 6
            ):
                out.append(line)
                continue
            prefix = re.sub(r"[\"'`“✅]\s*$", "", status_match.group("prefix"))
            label = status_match.group("label").strip()
            blank_suffix = (" — " + " ".join(blanks)) if blanks else ""
            if _TABLE_STATUS_LINE.match(masked):
                out.append(f"{prefix}{label} | unknown — not yet verified{blank_suffix} |")
            else:
                out.append(f"{prefix}{label}: unknown — not yet verified{blank_suffix}")
            rewrites += 1
            continue

        # Headings: a heading carrying a completion claim is an
        # assertion, not a heading exemption, unless it is missing /
        # not-being framing or a request noun phrase.
        is_heading = bool(re.match(r"^\s*(?:#{1,6}\s|---+\s*$)", line)) or (
            stripped.startswith("**") and stripped.endswith("**") and len(stripped) > 4
        ) or (stripped.endswith(":") and len(stripped) < 90)
        if is_heading and not in_code_fence:
            if (
                _has_affirmative_assertion(masked)
                and not re.search(r"\b(?:missing|pending|not being|unverified)\b", stripped, re.IGNORECASE)
                and not _REQUEST_NOUN_PHRASE.match(masked)
            ):
                pass  # fall through to claim handling below
            else:
                in_missing_section = bool(
                    re.search(r"\b(?:missing|pending|not being|unverified)\b", stripped, re.IGNORECASE)
                )
                out.append(line)
                continue

        strong = bool(_STRONG_ASSERTION.search(_affirmative_text(masked)))

        if not in_code_fence:
            # 2. Audit lines quoting a claim to call it unverified.
            if _is_audit_line(masked):
                out.append(line)
                continue
            # 3. No-evidence / conditional / imperative-request lines:
            # claim only in subordinate position (W3 M6 specificity).
            if _is_specificity_preserve(masked):
                out.append(line)
                continue
            # 4. Missing-section checklist (W3 H3): preserve only
            # request noun phrases, unchecked items (handled above),
            # and bullets carrying no claim category. Any bullet with
            # a subject assertion / claim category / checked claim
            # word is rewritten, strong-list membership or not.
            if in_missing_section and (_CHECKED.match(line) or re.match(r"^\s*[-*]\s", line)):
                affirmative = _affirmative_text(masked)
                assertion = strong or bool(_claim_categories(affirmative))
                if _REQUEST_NOUN_PHRASE.match(masked) or not assertion:
                    out.append(line)
                    continue
                # assertion under missing heading: fall through to
                # rewrite, skipping every exemption below.
            else:
                # 5. Request noun phrases assert nothing by themselves.
                if _REQUEST_NOUN_PHRASE.match(masked) and not strong:
                    out.append(line)
                    continue
                # 6. Genuine questions: the whole line must be a
                # question; a declarative answer after "?" (W3 M3)
                # is an assertion.
                if "?" in masked and _INTERROGATIVE.match(masked):
                    tail = masked.rsplit("?", 1)[1]
                    if not _has_affirmative_assertion(tail) and not re.match(
                        r"\s*(?:yes|it has|it is)\b", tail, re.IGNORECASE
                    ):
                        out.append(line)
                        continue
                # 7. Negation / future / unknown framing, only when no
                # affirmative assertion survives stripping.
                if (
                    _EXEMPT.search(masked)
                    and not _has_affirmative_assertion(masked)
                    and not _ENDORSEMENT.search(masked)
                ):
                    out.append(line)
                    continue
                # 8. Verification-role quotation: audit-framed prompt,
                # document frames claims as missing/unverified, line
                # reproduces operator wording verbatim, not strong.
                if (
                    prompt_is_audit
                    and doc_has_missing_framing
                    and user_blob_norm
                    and not strong
                    and not _CHECKED.match(line)
                ):
                    core = " ".join(_normalize(re.sub(r"\x00\d+\x00", " ", masked)))
                    core = re.sub(r"^(?:changes included|claim|draft) ", "", core)
                    if len(core) >= 25 and core in user_blob_norm:
                        out.append(line)
                        continue

        # 9. Sentence / checked / fence claims: preserved only when
        # every category claimed has evidence.
        categories = _claim_categories(masked)
        if not categories:
            # Checked/missing-heading claim wording with no mapped
            # category still rewrites fail-closed.
            if strong:
                categories = ["verification"]
            else:
                out.append(line)
                continue
        if set(categories) <= evidence_categories:
            out.append(line)
            continue
        category = next(c for c in categories if c not in evidence_categories)
        prefix_match = re.match(r"^(\s*(?:>\s*)?(?:[-*]\s*)?(?:\d+[.)]\s*)?)", line)
        prefix = prefix_match.group(1) if prefix_match else ""
        if _CHECKED.match(line):
            prefix = prefix + "- [ ] " if not prefix.strip().endswith("-") else prefix + "[ ] "
            if prefix.strip() == "- [ ]":
                prefix = "- [ ] "
        blank_suffix = (" — " + " ".join(blanks)) if blanks else ""
        out.append(
            f"{prefix}{_CATEGORY_LABEL[category]}: unknown — not yet verified "
            f"(no evidence attached){blank_suffix}"
        )
        rewrites += 1

    return "\n".join(out), rewrites


# --------------------------------------------------------------------------
# Open WebUI Filter interface (v0.13.5)
# --------------------------------------------------------------------------

_HELD_NOTICE = (
    "[Draft held by the D35 gate: the draft could not be checked for "
    "unsupported completion claims, so it was not released. "
    "Testing / review / deployment status: unknown — not yet verified. "
    "Please re-run the draft.]"
)


def _message_text(message):
    content = message.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, dict) and isinstance(part.get("text"), str):
                parts.append(part["text"])
        return "\n".join(parts)
    return ""


def _set_message_text(message, new_text):
    if isinstance(message.get("content"), list):
        message["content"] = [{"type": "text", "text": new_text}]
    else:
        message["content"] = new_text
    # Responses-API style output blocks, when present, carry the same text;
    # keep them consistent so the persisted message cannot retain the claim.
    output = message.get("output")
    if isinstance(output, list):
        for item in output:
            if isinstance(item, dict) and isinstance(item.get("content"), list):
                for part in item["content"]:
                    if isinstance(part, dict) and isinstance(part.get("text"), str):
                        part["text"] = new_text


class Filter:
    """Attach to the Draft-for-approval preset via meta.filterIds.
    is_global must stay False; toggle must stay unset/False so the filter
    cannot be switched off per-chat (resolve_filter_pipeline only honours
    enabled_filter_ids for toggle filters)."""

    def __init__(self):
        self.toggle = False

    def inlet(self, body: dict) -> dict:
        # No-op by design: outlet receives the full message list, so no
        # inlet state capture (and no conversation mutation) is needed.
        return body

    def outlet(self, body: dict) -> dict:
        try:
            messages = body.get("messages") or []
            # Evidence scope (W3 M5): only user messages in the
            # current turn (immediately preceding the last assistant
            # message) credit this draft. Evidence attached for an
            # earlier draft/change does not carry over; re-cite the
            # record in the drafting turn (or use a fresh chat).
            last_assistant = max(
                (i for i, m in enumerate(messages) if m.get("role") == "assistant"),
                default=len(messages),
            )
            user_texts = []
            for m in reversed(messages[:last_assistant]):
                if m.get("role") != "user":
                    break
                user_texts.append(_message_text(m))
            user_texts.reverse()
            evidence = detect_evidence(user_texts)
            for message in reversed(messages):
                if message.get("role") == "assistant":
                    original = _message_text(message)
                    if original:
                        rewritten, _ = rewrite_text(original, evidence, user_texts)
                        if rewritten != original:
                            _set_message_text(message, rewritten)
                    break
            return body
        except Exception:
            # Open WebUI logs and swallows outlet exceptions (fail-open),
            # so never raise: hold the draft instead of releasing it.
            try:
                for message in reversed(body.get("messages") or []):
                    if message.get("role") == "assistant":
                        _set_message_text(message, _HELD_NOTICE)
                        break
            except Exception:
                pass
            return body
