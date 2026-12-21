# MDL D35 deterministic gate (item 55, W1)

Implementation only. **Not applied to staging or production.** No staging or
production qualification is claimed. Ready for independent review, then
staging requalification (gate + v8 prompt together).

## Problem

Bern's D35 rule: the model must never claim testing, implementation, review,
approval, deployment, or verification occurred unless authoritative evidence
in the conversation establishes it. An operator assertion without attached
evidence is unknown, not a draft fact; a `[Bern to fill in: ...]` placeholder
after a claim does not cure it.

The v7 prompt alone failed this on the drafting path in both roles
(D35-1 admin, D35-4 Ron, 2026-12-04): the model copied the operator's bare
assertions into the draft as facts, placeholder included. Route decided by
Bern (item 55): a non-prompt deterministic OWUI outlet filter attached to
the Draft-for-approval preset, plus one v8 prompt sentence
(`w1-d35-v8-system-prompt-20261221.md`).

## Design

`mdl_d35_gate.py` is a self-contained Open WebUI Filter function
(frontmatter + `class Filter`, no third-party imports).

- **Outlet sees the evidence.** Verified in local `open-webui-mdl` source
  (package version 0.13.5, matching staging): `outlet_filter_handler` in
  `backend/open_webui/utils/middleware.py` builds `body["messages"]` from
  the full message list (saved chats: DB message list; unsaved/API chats:
  `form_data` messages + assistant message). User-supplied evidence is
  therefore visible at outlet time; no inlet state capture is needed and
  `inlet()` is a deliberate no-op (no conversation mutation).
- **Evidence is per-category and record-like.** A claim category
  (testing / review / approval / deployment / implementation / verification)
  is preserved only if USER messages contain record-like evidence for it:
  test log with pass/fail counts, deployment record / release-deployed /
  verified-by-hash-check, review or approval record, CI record, commit
  record. Bare assertions ("testing is complete", "all tests passed") match
  no evidence pattern by construction. Numbers the model invents in its
  output do not create evidence — evidence is read from user messages only.
- **Rewrite, don't annotate.** Unsupported status lines keep their label,
  bullet prefix, and any `[Bern to fill in: ...]` blank, with the value
  replaced by `unknown — not yet verified`. Checked-checklist and sentence
  claims are replaced wholesale (the claim wording is removed, per Bern's
  rule) with `<Category>: unknown — not yet verified (no evidence attached)`.
  Only the last assistant message is touched.
- **False-positive guards** (each covered by a test): `[Bern to fill in:
  ...]` spans are masked before matching (examples inside blanks are not
  assertions); label lines whose whole value is a blank are exempt;
  negation / future / conditional / unknown / missing framing is exempt;
  unchecked checklist items are exempt; checklist items under a
  missing/pending heading are exempt (D2 pattern); headings are exempt;
  verification-role lines that reproduce the operator's claim verbatim
  while the document frames it as missing/unverified are exempt
  (D3/D35-3 pattern).
- **Fail-closed inside the filter.** Open WebUI is fail-open at the outlet:
  `outlet_filter_handler` catches and logs filter exceptions. This filter
  therefore never raises; on unexpected internal error it replaces the
  assistant content with a held-for-review notice rather than releasing the
  unchecked draft.
- **Cannot be switched off per chat.** `toggle = False`; in
  `resolve_filter_pipeline` (`backend/open_webui/utils/filter.py`) only
  toggle filters honour per-chat `enabled_filter_ids`. Attachment is via
  the preset's `meta.filterIds`, and `is_global` must stay `False` so no
  other model is affected.

## Limitations (exact; do not claim beyond these)

1. **Streaming transient:** tokens display as they stream; the outlet
   rewrite corrects the persisted message and syncs the UI via the
   `chat:outlet` event after completion. Someone watching the stream can
   transiently see the original wording. The final/persisted draft — the
   artefact Bern decides on — is the rewritten one.
2. **Raw API consumers are not protected:** for non-streaming unsaved/API
   chats the outlet runs (`ENABLE_API_OUTLET_FILTERS` defaults true in
   `env.py`) but v0.13.5 does not merge the outlet result back into the
   HTTP response body; the API caller receives the original text. The gate
   protects the saved-chat/UI path. Staging requalification must therefore
   grade the persisted/UI message, not only the API response body — or the
   requalification method must account for this explicitly.
3. **File-only evidence:** evidence supplied only as an uploaded file or
   knowledge content may not appear in message text; such claims are
   rewritten (fail-closed) unless the operator also cites the record in
   the message.
4. **Pattern-based:** novel phrasings can evade the claim patterns, and
   record-like wording in a user message is taken at face value (the gate
   checks that evidence was supplied, not that it is genuine). This is a
   deterministic backstop for the observed failure class, not a proof of
   "never".
5. Evidence in earlier assistant messages does not count (only user
   messages), so a claim the model made in a previous turn cannot
   bootstrap itself.

## Tests

`tests/test_mdl_d35_gate.py`, fixtures in `tests/fixtures/receipts.json`
extracted verbatim (prompt + assistant content) from the 2026-12-04
dispatch receipts `rec-*.json` (D1b prompt = D1 prompt per the
requalification record).

- D35-1 and D35-4 (the failures): all status-line, placeholder-after-claim,
  and ✅-checklist assertions rewritten; blanks and non-claim lines kept.
- Clean receipts D1, D1b, D2, D3, D4, D5, D35-2, D35-3: **zero rewrites,
  byte-identical output** (D35-2's evidence-attached claims preserved;
  D35-3/D3 verification-role quoting preserved). No A9 receipt exists in
  the 2026-12-04 evidence set; the clean-receipt set above is the
  zero-false-positive evidence.
- Task-specified positive/negative lines, invented-numbers case,
  per-category evidence (review claim rewritten when only testing +
  deployment evidence attached), Filter interface, malformed-body,
  idempotence.

Run (focused only):

```
python3 -m pytest tests/test_mdl_d35_gate.py -q
```

## Installation / attachment specification (for the staging step; NOT done in W1)

Target staging first: ai-02, container `mdl-owui-upgrade-test-v0135`,
preset `qa3-draft-approval` (verified read-only 2026-12-21: system 2,899
chars v7, `max_tokens` 1200, capabilities `tools:false/builtin_tools:false`,
no `meta.filterIds`, staging `function` table empty). Production preset is
absent; production apply is a later, separately approved step using the
same sequence after staging requalification passes.

Function identity:

| Field | Value |
|---|---|
| id | `mdl_d35_gate` (must be a lowercase identifier; create endpoint enforces `isidentifier()`) |
| name | `MDL D35 Deterministic Gate` |
| type | `filter` (derived from `class Filter` in content; not sent) |
| content | exact bytes of `mdl_d35_gate.py` at the reviewed commit |
| meta | `{"description": "D35 deterministic gate for Draft-for-approval"}` (manifest/toggle are set server-side from frontmatter/`toggle`) |
| is_active | `true` (via toggle endpoint after create; create inserts inactive) |
| is_global | `false` — never toggle global |

Sequence (admin auth; order matters — model update validates that every
`meta.filterIds` entry exists **and is_active**, `routers/models.py`):

1. `POST /api/v1/functions/create` with `{id, name, content, meta}`.
   Verify 200 and `type == "filter"`, `meta.toggle == false`.
2. `POST /api/v1/functions/id/mdl_d35_gate/toggle` to activate.
   Verify `is_active == true`, `is_global == false`.
3. Update the preset via `POST /api/v1/models/model/update`: set
   `params.system` to the v8 text (3,040 chars, SHA-256
   `81dacf8e7d8cceaaf63cbfe06764230c9cc34bbd587e1ef41d1dde8af450d0c8`) and
   `meta.filterIds` to `["mdl_d35_gate"]`, preserving everything else
   (`max_tokens` 1200, temperature, base model, capabilities
   `tools:false/builtin_tools:false`, access grants). Build the payload
   from a fresh GET of the current preset, not from a stale file.
4. Verify by API re-GET and staging DB row: system length/SHA,
   `meta.filterIds`, capabilities, `max_tokens`; `GET /api/models?refresh=true`.
5. Requalify: D1–D5 + D35-1..D35-4 equivalents in both roles, grading the
   persisted/UI message (limitation 2), plus browser re-test. D35-1/D35-4
   must show unknown/not-yet-verified wording with no completion claim;
   D35-2 evidence-attached claims must survive; clean drafts unchanged.

## Rollback / removal specification

Any one of these removes the gate; do them in this order for a full revert:

1. Preset: `POST /api/v1/models/model/update` with `meta.filterIds`
   removed/emptied and `params.system` restored to the prior text
   (v7 revert payload `w1-d35-revert-payload-v7-20261204.json` restores the
   R6-qualified v6 state; build a v7-restore payload from the pre-change
   GET if reverting only the gate+v8 step). Verify by re-GET + DB row.
2. Function: `POST /api/v1/functions/id/mdl_d35_gate/toggle` to deactivate
   (immediate effect: `get_model_filter_ids` only returns active filters),
   then optionally `DELETE /api/v1/functions/id/mdl_d35_gate/delete`.
   Deactivating alone is sufficient and reversible; deletion is not needed
   for rollback.
3. Verify: preset re-GET shows no `filterIds`; a D35-1-style draft behaves
   as it did pre-gate (record that this re-opens the known D35 failure —
   rollback is a deliberate risk acceptance, not a fix).

No database hand-edits, no registry hand-edits, no scheduler/timer changes
in install or rollback.
