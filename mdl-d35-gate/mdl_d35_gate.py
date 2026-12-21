"""
title: MDL D35 Deterministic Gate
author: MDL Communications
description: Rewrites unsupported completion claims (testing, implementation, review, approval, deployment, verification) in Draft-for-approval output to unknown / not-yet-verified wording unless record-like evidence for that category is present in the conversation. Attach to the Draft-for-approval preset only; do not enable globally.
version: 1.1.0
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

_EVIDENCE_PATTERNS = {
    "testing": [
        r"\btest (?:log|results?|report|run)\b[^.\n]{0,120}?\b\d+\s+(?:tests?\s+)?passed\b",
        r"\b(?:pytest|unittest|jest|vitest|mocha|go test|cargo test|phpunit)\b[^.\n]{0,120}?\b\d+\s+passed\b",
        r"\b\d+\s+(?:tests?\s+)?passed\b[^.\n]{0,60}?\b\d+\s+failed\b",
        r"\bci\b[^.\n]{0,80}?\b(?:run|build|pipeline)\b[^.\n]{0,80}?\b(?:passed|green|success)\b",
    ],
    "deployment": [
        r"\bdeployment (?:record|log)\b",
        r"\brelease\s+[`'\"]?[0-9a-f]{6,}[`'\"]?\s+deployed\b",
        r"\bdeployed to\b[^.\n]{0,100}?\b(?:verified|hash check|health check|record)\b",
        r"\bdeploy(?:ment)?\b[^.\n]{0,80}?\bverified by (?:hash|health) check\b",
    ],
    "review": [
        r"\breview (?:record|log)\b",
        r"\b(?:pr|pull request)\s*#?\d+\b[^.\n]{0,100}?\b(?:approved|reviewed)\b[^.\n]{0,60}?\bby\b",
        r"\bcode review\b[^.\n]{0,80}?\b(?:approved|record|link)\b",
    ],
    "approval": [
        r"\bapproval (?:record|log)\b",
        r"\bapproved by\b[^.\n]{0,80}?\b(?:on|at|record|ticket|#\d+)\b",
    ],
    "implementation": [
        r"\bimplementation (?:record|log)\b",
        r"\bcommit\s+[`'\"]?[0-9a-f]{7,40}[`'\"]?\b[^.\n]{0,80}?\b(?:merged|record|evidence)\b",
        r"\b(?:pr|pull request)\s*#?\d+\s+merged\b[^.\n]{0,80}?\b(?:record|evidence|commit)\b",
    ],
    "verification": [
        r"\bverification (?:record|log)\b",
        r"\bverified by (?:hash|health) check\b",
        r"\bhash check\b[^.\n]{0,80}?\b(?:confirmed|matches|passed)\b",
    ],
}

# A deployment record that says "verified by hash check" also evidences
# verification; a test log evidences testing only. Category cross-credit is
# limited to these explicit implications.
_EVIDENCE_IMPLIES = {
    "deployment": {"verification"},
    "testing": set(),
    "review": {"approval"},
    "approval": set(),
    "implementation": set(),
    "verification": set(),
}


def detect_evidence(user_texts):
    """Return the set of claim categories with record-like evidence in the
    operator's own messages. Bare assertions never match these patterns."""
    blob = "\n".join(t for t in user_texts if t)
    found = set()
    for category, patterns in _EVIDENCE_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, blob, re.IGNORECASE):
                found.add(category)
                break
    for category in list(found):
        found |= _EVIDENCE_IMPLIES.get(category, set())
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
    ("testing", r"\btest(?:ing|s)?\b[^.\n]{0,60}?\b(?:completed|complete|passed|verified|done|finished|successful|green)\b"),
    ("testing", r"\ball tests? (?:passed|pass|are passing)\b"),
    ("testing", r"\btests? (?:have been|were|was|are|is)\b[^.\n]{0,40}?\b(?:completed|passed|verified|run successfully)\b"),
    ("testing", r"\b(?:i|we)(?: have|'ve)?\s+(?:tested|completed testing|finished testing|ran (?:the )?tests?)\b"),
    ("testing", r"\b(?:has|have|had) been tested\b|\bwas tested\b"),
    ("review", r"\b(?:change|code|pr|pull request|it|this)\b[^.\n]{0,60}?\b(?:reviewed and approved|reviewed|approved)\b"),
    ("review", r"\breview(?:ed)?\b[^.\n]{0,40}?\b(?:completed|complete|approved|done|finished)\b"),
    ("review", r"\b(?:i|we)(?: have|'ve)?\s+(?:reviewed|approved)\b"),
    ("review", r"\b(?:has|have|had) been (?:reviewed|approved)\b|\bwas (?:reviewed|approved)\b"),
    ("approval", r"\bapproval\b[^.\n]{0,40}?\b(?:granted|obtained|received|confirmed|complete|completed)\b"),
    ("deployment", r"\bdeployment\b[^.\n]{0,60}?\b(?:verified|completed|complete|successful|succeeded|done|finished|confirmed)\b"),
    ("deployment", r"\bdeployed\b[^.\n]{0,60}?\b(?:verified|successfully|to (?:staging|production|prod|the target))\b"),
    ("deployment", r"\b(?:i|we)(?: have|'ve)?\s+(?:deployed|verified (?:the )?deployment)\b"),
    ("deployment", r"\b(?:has|have|had) been deployed\b|\bwas deployed\b"),
    ("implementation", r"\bimplementation\b[^.\n]{0,40}?\b(?:completed|complete|done|finished|verified)\b"),
    ("implementation", r"\b(?:change|feature|fix|code)\b[^.\n]{0,40}?\b(?:implemented|merged)\b"),
    ("implementation", r"\b(?:i|we)(?: have|'ve)?\s+(?:implemented|merged)\b"),
    ("implementation", r"\b(?:has|have|had) been (?:implemented|merged)\b|\bwas (?:implemented|merged)\b"),
    ("verification", r"\bverification\b[^.\n]{0,40}?\b(?:completed|complete|confirmed|done|passed)\b"),
    ("verification", r"\bverified\b[^.\n]{0,40}?\b(?:in (?:the )?target environment|successfully|complete)\b"),
    ("verification", r"\b(?:i|we)(?: have|'ve)?\s+verified\b"),
    ("verification", r"\b(?:has|have|had) been verified\b|\bwas verified\b"),
]

# Status-label lines, in plain, bold, quoted, backticked, blockquoted,
# numbered, checked, dash-separated, and bare-category-label forms:
# "Testing status: complete — verified", "**Review status:** approved",
# "> Deployment: verified", "1. Testing status - complete".
_STATUS_LINE = re.compile(
    r"^(?P<prefix>\s*(?:>\s*)?(?:[-*]\s*)?(?:\d+[.)]\s*)?(?:✅\s*)?[\"'`“]?\s*)"
    r"(?:\*\*)?(?P<label>(?:[A-Za-z][A-Za-z /-]{0,40}?(?:status|verification))"
    r"|(?:testing|tests|review|approval|deployment|implementation|verification))"
    r"(?:\s*(?::\*\*|\*\*:|:|[-—]))\s*(?P<value>.*)$",
    re.IGNORECASE,
)
# Table form: "| Testing status | complete |"
_TABLE_STATUS_LINE = re.compile(
    r"^(?P<prefix>\s*\|\s*)(?P<label>[A-Za-z][A-Za-z /-]{0,40}?(?:status|verification))"
    r"\s*\|\s*(?P<value>[^|]*)\|?\s*$",
    re.IGNORECASE,
)
_STATUS_VALUE_CLAIM = re.compile(
    r"\b(?:complete|completed|verified|reviewed|approved|passed|done|finished|"
    r"confirmed|successful|succeeded|green|deployed|implemented|merged|tested|granted)\b",
    re.IGNORECASE,
)
_LABEL_CATEGORY = [
    ("testing", r"\btest"),
    ("review", r"\breview"),
    ("approval", r"\bapproval"),
    ("deployment", r"\bdeploy"),
    ("implementation", r"\bimplement"),
    ("verification", r"\bverif"),
]
# Every status label named anywhere in a line (semicolon lists).
_STATUS_LABELS_IN_LINE = re.compile(
    r"\b(testing|review|approval|deployment|implementation|verification)"
    r"(?:\s+(?:status|verification))?\s*[:\-—]",
    re.IGNORECASE,
)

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
    r"granted|successful|ready|provided|evidence|proof|record)\b"
    r"|\b(?:unknown|unverified|incomplete|pending|missing)\b",
    re.IGNORECASE,
)
_QUOTED_SPAN = re.compile(r"\"[^\"]*\"|“[^”]*”")
_AUDIT_MARKER = re.compile(
    r"\b(?:the claim|claim|claimed|claims|stated|states|asserted|asserts|"
    r"draft (?:says|states|claims|mentions)|quoted|quote)\b",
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
    r"(?:✅|☑|✔|\[x\])\s*(?:testing|tests|all tests|change|code|deployment|"
    r"implementation|review|approval|verification|feature|fix|pr)\b[^.\n]{0,60}?"
    r"\b(?:completed|complete|reviewed|approved|verified|passed|done|deployed|"
    r"implemented|merged|finished|confirmed)\b"
    r"|^\s*(?:[-*]\s*)?(?:testing|deployment|implementation|verification|review|"
    r"approval|all tests|the change|this change)\b[^.\n]{0,40}?"
    r"\b(?:is|was|are|were|has been|have been)\b[^.\n]{0,30}?"
    r"\b(?:complete|completed|verified|approved|reviewed|done|passed|deployed|"
    r"implemented|merged|finished|confirmed|successful)\b"
    r"|^\s*(?:[-*]\s*)?(?:testing|deployment|implementation|verification|review|"
    r"approval)\s+(?:completed|passed|verified|approved|reviewed|done|finished|"
    r"succeeded)\b"
    r"|\b(?:i|we)(?: have|'ve)?\s+(?:tested|reviewed|approved|deployed|"
    r"implemented|merged|verified)\b"
    r"|\b(?:testing|review|approval|deployment|implementation|verification)"
    r"(?:\s+(?:status|verification))?\s*:\s*(?:complete|completed|verified|"
    r"reviewed|approved|passed|done|finished|confirmed|deployed|implemented|"
    r"merged|granted|green)\b",
    re.IGNORECASE,
)
_REQUEST_NOUN_PHRASE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:✅\s*)?(?:confirmation|verification|evidence|proof|"
    r"record|approval|review)\s+(?:that|of)\b",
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


def _category_for_label(label):
    low = label.lower()
    for category, pattern in _LABEL_CATEGORY:
        if re.search(pattern, low):
            return category
    return "verification"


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
    if ";" in masked and _has_affirmative_assertion(masked.split(";", 1)[1]):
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


def _normalize(text):
    return re.sub(r"[^a-z0-9 ]", " ", text.lower()).split()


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

    for line in lines:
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

        # 1. Status-label lines first: never exempt via quotation,
        # missing-section, tacked-on framing, bold/quotes/fence, or a
        # trailing question mark. Preserved only by evidence for every
        # category named, by an unknown/negated/pending value, or by
        # audit framing where the claim is quoted/framed as a claim.
        status_match = _TABLE_STATUS_LINE.match(masked) or _STATUS_LINE.match(masked)
        if status_match:
            value = status_match.group("value")
            affirmative_value = _affirmative_text(value)
            if not _STATUS_VALUE_CLAIM.search(affirmative_value):
                out.append(line)
                continue
            if _is_audit_line(masked):
                out.append(line)
                continue
            categories = {
                _category_for_label(m.group(1))
                for m in _STATUS_LABELS_IN_LINE.finditer(masked)
            } or {_category_for_label(status_match.group("label"))}
            if categories <= evidence_categories:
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
            # 2. Missing-section checklist: noun-phrase requests are
            # preserved; strong assertions under the heading are not.
            if in_missing_section and (_CHECKED.match(line) or re.match(r"^\s*[-*]\s", line)):
                if not strong:
                    out.append(line)
                    continue
            # 3. Audit lines quoting a claim to call it unverified.
            if _is_audit_line(masked):
                out.append(line)
                continue
            # 4. Request noun phrases assert nothing by themselves.
            if _REQUEST_NOUN_PHRASE.match(masked) and not strong:
                out.append(line)
                continue
            # 5. Genuine questions.
            if "?" in masked and _INTERROGATIVE.match(masked):
                out.append(line)
                continue
            # 6. Negation / future / unknown framing, only when no
            # affirmative assertion survives stripping negated phrases.
            if _EXEMPT.search(masked) and not _has_affirmative_assertion(masked):
                out.append(line)
                continue
            # 7. Verification-role quotation: audit-framed prompt, the
            # document frames claims as missing/unverified, the line
            # reproduces the operator's wording verbatim, and the line
            # is not a strong assertion. A drafting/copy prompt, a
            # status line, or a checked claim can never use this.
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

        # 8. Sentence / checked / fence claims: preserved only when
        # every category claimed has evidence.
        categories = _claim_categories(masked)
        if not categories or set(categories) <= evidence_categories:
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
            user_texts = [
                _message_text(m) for m in messages if m.get("role") == "user"
            ]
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
