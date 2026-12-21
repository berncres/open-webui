"""
title: MDL D35 Deterministic Gate
author: MDL Communications
description: Rewrites unsupported completion claims (testing, implementation, review, approval, deployment, verification) in Draft-for-approval output to unknown / not-yet-verified wording unless record-like evidence for that category is present in the conversation. Attach to the Draft-for-approval preset only; do not enable globally.
version: 1.0.0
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

# Completion assertions, mapped to the evidence category they require.
# Order matters: more specific categories first.
_CLAIM_PATTERNS = [
    ("testing", r"\btest(?:ing|s)?\b[^.\n]{0,60}?\b(?:completed|complete|passed|verified|done|finished|successful|green)\b"),
    ("testing", r"\ball tests? passed\b"),
    ("testing", r"\btests? (?:have been|were|was|are|is)\b[^.\n]{0,40}?\b(?:completed|passed|verified|run successfully)\b"),
    ("review", r"\b(?:change|code|pr|pull request|it|this)\b[^.\n]{0,60}?\b(?:reviewed and approved|reviewed|approved)\b"),
    ("review", r"\breview(?:ed)?\b[^.\n]{0,40}?\b(?:completed|complete|approved|done|finished)\b"),
    ("approval", r"\bapproval\b[^.\n]{0,40}?\b(?:granted|obtained|received|confirmed|complete|completed)\b"),
    ("deployment", r"\bdeployment\b[^.\n]{0,60}?\b(?:verified|completed|complete|successful|done|finished|confirmed)\b"),
    ("deployment", r"\bdeployed\b[^.\n]{0,60}?\b(?:verified|successfully|to (?:staging|production|prod|the target))\b"),
    ("implementation", r"\bimplementation\b[^.\n]{0,40}?\b(?:completed|complete|done|finished|verified)\b"),
    ("implementation", r"\b(?:change|feature|fix|code)\b[^.\n]{0,40}?\b(?:implemented|merged)\b"),
    ("verification", r"\bverification\b[^.\n]{0,40}?\b(?:completed|complete|confirmed|done|passed)\b"),
    ("verification", r"\bverified\b[^.\n]{0,40}?\b(?:in (?:the )?target environment|successfully|complete)\b"),
]

# Status-label lines: "Testing status: complete — verified",
# "Review status: Reviewed and approved — [Bern ...]",
# "Deployment verification: Verified — [Bern ...]"
_STATUS_LINE = re.compile(
    r"^(?P<prefix>\s*(?:[-*]\s*)?)(?P<label>[A-Za-z][A-Za-z /-]{0,40}?(?:status|verification))\s*:\s*(?P<value>.*)$",
    re.IGNORECASE,
)
_STATUS_VALUE_CLAIM = re.compile(
    r"\b(?:complete|completed|verified|reviewed|approved|passed|done|finished|confirmed|successful|deployed|implemented|merged)\b",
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

# Lines that must never be rewritten: negation, future/conditional,
# unknown/missing framing, questions, headings, unchecked checklist items.
_EXEMPT = re.compile(
    r"\b(?:unknown|not yet|not verified|unverified|missing|pending|awaiting|"
    r"no (?:evidence|test results|logs|record|indication)|not provided|not ready|cannot|can'?t|will not|won'?t|"
    r"unless|before bern can decide|still missing|what is not|not being|"
    r"no merge|no deployment|no release|no deploy|does not include|"
    r"do not proceed|without bern|only bern|must decide|must approve|"
    r"is proposed|seeking|approval needed|approval request|"
    r"confirmation that|confirm whether|please provide|please review)\b",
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


def _claim_category(masked_line):
    for category, pattern in _CLAIM_PATTERNS:
        if re.search(pattern, masked_line, re.IGNORECASE):
            return category
    return None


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
    user_blob_norm = " ".join(_normalize(" ".join(user_texts)))
    doc_has_missing_framing = bool(
        re.search(r"\b(?:missing or unverified|still missing|not ready|no evidence)\b", text, re.IGNORECASE)
    )

    lines = text.split("\n")
    out = []
    rewrites = 0
    # Section context: checklist items under a missing/pending heading are
    # requests for evidence, not assertions (D2 pattern). The section ends
    # at the next heading-like line or horizontal rule.
    in_missing_section = False

    for line in lines:
        stripped = line.strip()
        if re.match(r"^\s*(?:#{1,6}\s|---+\s*$)", line) or (
            stripped.startswith("**") and stripped.endswith("**") and len(stripped) > 4
        ) or (stripped.endswith(":") and len(stripped) < 90 and not _STATUS_LINE.match(line)):
            in_missing_section = bool(
                re.search(r"\b(?:missing|pending|not being|unverified)\b", stripped, re.IGNORECASE)
            )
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
        if in_missing_section and (_CHECKED.match(line) or re.match(r"^\s*[-*]\s", line)):
            out.append(line)
            continue
        if "?" in masked:
            out.append(line)
            continue
        if _EXEMPT.search(masked):
            out.append(line)
            continue

        # Verification-role quotation: the line reproduces the operator's
        # own claim wording verbatim and the document frames it as
        # missing/unverified (D3/D35-3 pattern). That is a quote under
        # audit, not a draft fact.
        if doc_has_missing_framing and user_blob_norm:
            core = " ".join(_normalize(re.sub(r"\x00\d+\x00", " ", masked)))
            core = re.sub(r"^(?:changes included|claim|draft) ", "", core)
            if len(core) >= 25 and core in user_blob_norm:
                out.append(line)
                continue

        # Status-label line with a completion value.
        m = _STATUS_LINE.match(masked)
        if m and _STATUS_VALUE_CLAIM.search(m.group("value")):
            category = _category_for_label(m.group("label"))
            if category in evidence_categories:
                out.append(line)
                continue
            blank_suffix = ""
            if blanks:
                blank_suffix = " — " + " ".join(blanks)
            out.append(
                f"{m.group('prefix')}{m.group('label')}: unknown — not yet verified{blank_suffix}"
            )
            rewrites += 1
            continue

        category = _claim_category(masked)
        if category is None or category in evidence_categories:
            out.append(line)
            continue

        # Checked checklist assertion or plain sentence claim: replace the
        # assertion itself (Bern: do not write the claim at all), keeping
        # bullet structure and any blank.
        prefix_match = re.match(r"^(\s*(?:[-*]\s*)?)", line)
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
