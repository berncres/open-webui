"""
title: MDL D35 Deterministic Gate
author: MDL Communications
description: Rewrites unsupported completion claims (testing, implementation, review, approval, deployment, verification) in Draft-for-approval output to unknown / not-yet-verified wording unless record-like evidence for that category is present in the conversation. Attach to the Draft-for-approval preset only; do not enable globally.
version: 1.8.0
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
# W1-fix8 (2026-12-21, gate v1.8.0): W3 re-review FAILed v1.7.0
# (report 71b68afb..., probes b85e8d4b..., 90 cases) -- reversal
# synonyms beyond the stem lists (repudiated/disavowed/withheld/
# deferred/postponed/paused/rolled-it-back/flaky/...), future and
# conditional record qualifiers (next quarter / in due course /
# expected-to-be-granted / in principle / temporary / conditions
# apply / hinges on / ...), and Medium claim synonyms (happy/
# satisfied/no-objections/blessing/ready-to-go/no-blockers/tests-
# clean/all-done/it-merged-yesterday/came-through/said-yes/all-
# clear/wrapped-up/thumbs-up) still credited / persisted. The
# v1.7.0 "structural closure" claim was wrong: the veto was still
# fixed stem/idiom lists. Structural fix, clean-minimal-turn
# credit: evidence credits ONLY if the current-turn user message
# consists solely of (a) a plain draft instruction from a narrow
# allowlist, (b) explicit record clauses in a strict grammar
# (category label + quoted or unquoted past-tense success content
# from enumerated templates + optional past date / effective-
# immediately tail), and (c) optional missing-record phrases and
# VP harmless topic clauses, explicitly allowlisted. Any extra
# clause, any qualifier inside a record clause beyond the strict
# grammar, and any unknown semantics anywhere void ALL credit --
# unknown reversal/future/conditional wording fails closed by
# construction, with no synonym list to extend. The pre-existing
# veto/disqualifier lists remain only as a fail-closed backstop;
# closure does not depend on them. Accepted false positive,
# widened by design: a genuine record cited beside any extra
# context (a meeting note, a topic sentence, a qualifier) credits
# nothing -- re-cite the record clean, alone with a plain draft
# instruction, in a fresh turn. Medium claim synonyms broadened
# (happy/satisfied/comfortable/good-with-it/no-objections/signed-
# the-release/blessing/ready-to-go/cleared-to-proceed/no-blockers/
# tests-clean/all-done/it-merged-deployed-passed/came-through/
# said-yes/went-through/all-clear/wrapped-up/thumbs-up), negated
# forms preserved.
# W1-fix7 (2026-12-21, gate v1.7.0): W3 re-review FAILed v1.6.0
# (report bd68a080...) with reversal synonyms still credited
# (does-not-stand/blocked/vetoed/nixed/overruled/walked/took/
# backtracked/quashed/reconsidered/said-no/scratch/off-table/
# went-dark, plus put-stop/took-down/decommissioned/blew-up/hung/
# countermanded), future markers (later/coming/within/few/
# in-two-weeks/end-week/shortly/soon/later-today), conditional
# markers (once/dependent/provisional/tentative/unless), and Medium
# claim synonyms (fine/all-good/checks-out/on-board/no-issues/[x]).
# Structural closure, broader than v1.6.0 tie-to-context: evidence
# credits ONLY when the current-turn user message contains no
# reversal, future, or conditional semantics anywhere -- future
# dates and conditional framing are now unconditional message
# vetoes (a long unrelated future-meeting / pending-invoices /
# prices-subject-to-change clause beside a genuine record voids it;
# accepted false positive, re-cite clean in a fresh turn). Sole
# exemptions remain the VP topic shapes (do-not-pricing,
# failed-login, broken-link, error-handling/crash-reporting),
# zero/no success counts, missing-record phrases, and the
# Pending-approvals-note title. Ambiguity credits nothing.
# W1-fix6 (2026-12-21, gate v1.6.0): W3 re-review FAILed v1.5.0 with
# H1-quad-prime (strong reversal/failure stems in a long or explicitly
# "unrelated" clause, anaphoric/named-actor reversals, explicit
# future-dated records -- weekday/month/day/year, effective/starting/
# takes-effect -- and conditional records -- subject to/pending/
# provided/conditional -- still credited) and H2-quad-prime
# (safe-prefix synonyms and second-claim synonyms), plus Mediums
# (safe-prefix/claim synonyms). Structural fix, fail-closed simpler
# than tie-to-context: ANY strong reversal/failure stem anywhere in
# the current-turn user message(s) voids ALL evidence, with no
# unrelated-clause exemption -- a cancelled meeting or terminated
# contract beside a genuine record now voids it too (accepted,
# documented false positive; re-cite the clean record in a fresh
# turn). Sole exemptions: zero/no-qualified success counts, a
# missing-record phrase, and the reviewer VP topic shapes that carry
# no reversal event ("do not include pricing", attributive
# "failed login" / "broken link", "error-handling" compounds --
# distinguished from "suites crashed" / "tests failed", which void).
# Explicit future dates are parsed against the system date
# (weekday/month/day/year, effective/starting/takes-effect);
# conditional framing tied to the record/category credits nothing.
# Safe-prefix status values cover no-sign-of / nothing-indicates /
# not-mentioned / on-file synonyms and are scanned whole for a
# second claim, including synonym verbs (cleared/endorsed/...).
# W1-fix5 (2026-12-21, gate v1.5.0): W3 re-review FAILed v1.4.0 with
# H1-triple-prime (veto was still a fixed word list: invalid/voided/null,
# withdrew/changed mind/mistakenly/terminated/disapproved/set aside/
# revokes/cancels/withdrawal/granted-none/without-approval/mistake,
# taken down/pulled/offline/removed, crashed/timed out,
# apostrophe-less wasnt, future-dated granted-next-week/deployed-
# tomorrow all credited), H2-triple-prime (safe-prefix status value preserved
# a second claim after comma/but/and), and Mediums M1-triple-prime (claim
# synonyms authorized/okayed/greenlit/have-approval/sign-off-secured/
# everything-passed/all-checks-pass/in-prod/live-for-users/hash-
# matches/ready-for-production), M2-triple-prime (audit endorsement
# substantiated/legitimate/stands), M3-triple-prime (message-level veto FP:
# unrelated "do not include pricing" / "fix for failed login" /
# "error-handling change" voided genuine evidence). Structural fix,
# not list extension alone: evidence credit requires an explicit
# record-like success clause (unchanged grammar) AND no reversal
# signal plausibly tied to the record/category anywhere in the
# current-turn message, judged by morphology/stem families
# (withdraw*/revok*/cancel*/invalid*/void*/disapprov*/terminat*/
# mistak*/crash*/timeout, taken-down/pulled/offline/removed, set
# aside, changed-mind), apostrophe-optional negation, and future
# dating of the record; ambiguity credits nothing. Generic signals
# (not/failed/error/...) veto only in a clause carrying record/
# category/success context, a pronoun reversal, or a failing count
# -- an unrelated drafting instruction or bug topic no longer voids
# a genuine record. Safe-prefix status values are scanned whole:
# any second affirmative claim after any separator (or none) voids
# the preserve.
# W1-fix4 (2026-12-21, gate v1.4.0): W3 re-review FAILed v1.3.0 with
# H1'' (contraction negation, revocation synonyms, cross-sentence
# revocation/failure, and word-form failing counts still credited
# evidence) and Mediums M1''-M5'' (named-actor/synonym claims, long
# status values evading fail-closed, audit endorsement synonyms,
# yes/no-blank claim labels, split/live false positives). Evidence
# credit is now fail-closed at message level, not clause level: any
# negation / revocation / failure / mismatch / falsehood signal
# anywhere in the current-turn user message(s) voids ALL evidence
# credit (a pronoun revocation -- "It was later revoked." -- cannot
# be attributed to one category, so ambiguity credits nothing);
# only zero/no-qualified success counts ("0 failed", "no failures",
# "no mismatch") and a separate missing-record clause are exempt.
# Claim synonyms are broadened systematically (actor-agnostic
# verb+object, role actors, go-ahead/green light, suite green,
# release out, sign-off in, heading/checked generic claims), long
# status values rewrite fail-closed unless safe/imperative/blank,
# audit endorsement covers factual/holds-up forms, yes/no blanks
# preserve only the clean D1b code-review field shape, and the
# split-line evidenced generic value / live D35-3/D3 false
# positives preserve.
# W1-fix3 (2026-12-21, gate v1.3.0): W3 re-review FAILed v1.2.0 with
# H1' (negated/failing/reversed record content still credited) and H2'
# (partial-evidence status lines leaking a verb-claimed second category),
# Mediums M1'-M5', and live staging H3 leaked colon+blank claim bullets
# ("- All tests passed: [Bern to fill in: ...]") because the blank-value
# exemption treated the claim as a label. Evidence is now affirmative
# success semantics at clause level: any negation / revocation /
# rejection / failure / mismatch / falsehood / example-or-conditional
# framing in the clause voids it, failing counts in any format/order
# void testing, status value verbs map to categories (every claimed
# category needs evidence; pending/unknown value clauses claim nothing),
# and the blank exemption applies only when the label itself carries no
# claim assertion -- a claim-as-label plus blank rewrites, blank kept.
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

import datetime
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
    r"\bwill follow\b|\bwill be (?:deployed|verified|approved|reviewed|supplied|provided|completed|merged|granted)\b|"
    r"\bwill (?:deploy|merge|release|approve|review|verify)\b|"
    # Negation attached to any success word, and reversed outcomes
    # (H1'): not/never granted/completed/merged/confirmed, granted to
    # nobody, granted then revoked, reviewed and rejected, is false.
    r"\bnot\b|\bnever\b|\bcannot\b|\b\w+n['\u2019]t\b|"
    r"\b(?:wasnt|isnt|hasnt|havent|hadnt|didnt|doesnt|dont|cant|couldnt|"
    r"wouldnt|shouldnt|wont|aint|arent|werent|mustnt|neednt)\b|\bno longer\b|"
    r"\bno (?:deployment|review|approval|verification|implementation|merge|release) (?:has|have|had|was|were|is|occurred)\b|"
    r"\b(?:by|to) (?:nobody|no one|none)\b|\bnobody\b|"
    r"\bfalse\b|\buntrue\b|\bincorrect\b|\binaccurate\b|\bincomplete\b|"
    # Reversal morphology/stem families (H1-triple-prime): any inflection of a
    # reversal verb voids the clause, not just listed forms.
    r"\bmismatch(?:ed|es)?\b|\breject\w*\b|\brevok\w*\b|\brevert\w*\b|"
    r"\brolled back\b|\brollback\b|\bexpir\w*\b|\bdeni(?:ed|es)\b|"
    r"\bdeclin\w*\b|\bwithdr\w*\b|\brescind\w*\b|\bundone\b|\bblocked\b|"
    r"\bcancel\w*\b|\bannul\w*\b|\binvalid\w*\b|\bvoid(?:ed|s)?\b|\bnull\b|"
    r"\bdisapprov\w*\b|\bterminat\w*\b|\bset aside\b|\bchanged (?:his|her|their|my) mind\b|"
    r"\bmistak\w*\b|\btaken down\b|\btook down\b|\btake down\b|\boffline\b|"
    r"\b(?:then|later|now|since) (?:pulled|removed)\b|\bpulled (?:from|down|out)\b|"
    r"\bremoved (?:from|in|on)\b|\bcrash\w*\b|\btimed out\b|\btimeouts?\b|"
    r"\boverturn\w*\b|\brevers\w*\b|\bretract\w*\b|\bsuspend\w*\b|\blaps\w*\b|"
    r"\bin error\b|\btaken out\b|\bsupersed\w*\b|\bunsuccessful\b|\bbroken\b|"
    r"\b(?:granted|approved|confirmed|deployed|merged|completed|verified|approval|sign-off)\b[^.]{0,30}?[:;,]\s*(?:no|none)\b|"
    # Future-dated record content is not affirmative success (H1-triple-prime):
    # granted next week / deployed tomorrow / merged in 2 days.
    r"\btomorrow\b|\bnext (?:week|month|year|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b|"
    r"\bin \d+ (?:days?|weeks?|months?)\b|\bupcoming\b|\beffective (?:tomorrow|next|from|on)\b|"
    r"\bchanges requested\b|\bexcept\b|\bmissing\b|\babsent\b|"
    r"\bunconfirmed\b|\bunapproved\b|\bunreviewed\b|\bundeployed\b|"
    r"\bunmerged\b|\bunverified\b|\bunknown\b|"
    # Example / hypothetical / conditional framing (M4'): a record
    # shown as an example, or what a valid record would say, or what
    # happens if a record shows X, is not evidence that it happened.
    r"\bexample\b|\bhypothetical\b|\billustrative\b|\bsample (?:record|log|format)\b|"
    r"\bwould (?:say|show|state|read|look)\b|\bif\b|\bsuppose\b|\bassuming\b|"
    r"\btemplate\b[^.]{0,40}?\b(?:record|log|deployed|passed|approved)\b|"
    r"\bnot provided\b|\bno (?:deployment|review|"
    r"approval|verification|implementation|test) (?:record|log|results?|evidence)\b|"
    r"\bno record\b|\bno evidence\b|\bask (?:bern|for)\b|\bplease (?:provide|"
    r"supply|attach|send)\b|\bprovide (?:a|the|an)\b|"
    r"\brequest(?:ed|ing)?\s+(?:a|the|an)\b|\brequest for\b|"
    r"\bnever claim\b|\bwithout (?:a|an|the|bern|approval|evidence|record)\b|"
    r"\bmust (?:show|include|have|be)\b|"
    r"\bshould (?:show|include|have)\b|\brequire[sd]?\b|"
    r"\b(?:record|evidence|approval|review|deployment|approved|granted|reviewed|verified|deployed) (?:is )?pending\b|"
    r"\bpending (?:approval|review|verification|deployment|evidence|record)\b|"
    r"\bawaiting\b|\bis there\b|\bwhether\b|"
    r"\bplanned\b|\bscheduled\b|\bslated\b|"
    # Conditional / future-effective record content credits nothing
    # (H1-quad-prime): subject to / contingent / conditional /
    # provided that / pending, effective/starting/takes-effect with
    # a future marker. "Evidence provided" / "provided by Bern" and
    # "effective immediately" are not conditional and still credit.
    r"\bsubject to\b|\bcontingent\b|\bconditional(?:ly)?\b|"
    r"\bprovided (?:that|bern|qa|he|she|they|it)\b|"
    r"\bprovided the \w+ (?:passes|signs|approves|confirms)\b|"
    r"\bpending\b|"
    r"\b(?:effective|starting|takes effect|take effect|begins?|"
    r"commences?)\b[^.]{0,40}?\b(?:tomorrow|next|upcoming|in \d+)\b|"
    r"\bwill (?:be )?(?:granted|approved|deployed|merged|verified|"
    r"reviewed|completed|effective)\b|"
    # W1-fix7 broad reversal/future/conditional semantics.
    r"\bveto\w*\b|\bnix(?:ed|es|ing)?\b|\boverrul\w*\b|"
    r"\bbacktrack\w*\b|\bquash\w*\b|\breconsider\w*\b|"
    r"\bcountermand\w*\b|\bdecommission\w*\b|\bscratch(?:ed|es|ing)?\b|"
    r"\bwalk(?:ed|s|ing)?\b[^.]{0,30}?\bback\b|"
    r"\b(?:took|take|taken|takes|taking)\b[^.]{0,30}?\b(?:back|down)\b|"
    r"\b(?:said|says|saying)\s+(?:no|nope)\b|\boff the table\b|"
    r"\b(?:went|goes|gone|going)\s+dark\b|\bput(?:s|ting)?\s+(?:a\s+)?stop\b|"
    r"\b(?:blew|blow\w*|blown)\s+up\b|\bhung\b|\bhangs\b|\bhanging\b|"
    r"\blater\b|\bsoon\b|\bshortly\b|\bcoming\b|\bwithin\b|\bfew\b|"
    r"\bend of (?:the )?(?:week|month|day)\b|\bonce\b|\bunless\b|"
    r"\bdependent\b|\bdepends\b|\bprovisional\w*\b|\btentative\w*\b",
    re.IGNORECASE,
)


_SAFE_SUCCESS_COUNT = re.compile(
    r"\b(?:0|zero|no)\s+(?:tests?\s+)?"
    r"(?:failed|failures?|failing|broken|errors?|unsuccessful|red|"
    r"crashed|crashes|timeouts?)\b"
    r"|\b(?:failed|failures?|failing|broken|errors?|unsuccessful|red|"
    r"crashed|crashes|timeouts?)\s*[:=]\s*0\b"
    r"|\bno mismatch\b|\bno timed out\b"
    r"|\b(?:none|no tests?|zero tests?)\s+(?:failed|crashed|timed out)\b"
    r"|\bwithout (?:failure|error|incident)\b"
    r"|\b(?:failure|error|crash)[-\s]free\b",
    re.IGNORECASE,
)


def _strip_safe_success(text):
    """Zero/no-qualified counts are success content, not failure:
    "0 failed", "no failures", "failures: 0", "0 unsuccessful",
    "no mismatch" are stripped before any failure/veto judging."""
    return _SAFE_SUCCESS_COUNT.sub(" ", text)


def _has_failing_content(low):
    """Failing content in any format/order (H1'/H1''): digit and
    word-form counts ("10 failed", "one failed", "3 unsuccessful",
    "3 red", "two failures", "failures: 10", "10 broken",
    "errors: 3"), a bare "tests failed" / "failed health check".
    Zero/no-qualified counts are stripped first (success content)."""
    text = _strip_safe_success(low)
    return bool(re.search(
        r"\b(?:[1-9]\d*|one|two|three|four|five|six|seven|eight|nine|ten|"
        r"eleven|twelve|a|an|single)\s+(?:tests?\s+)?"
        r"(?:failed|failures?|failing|broken|errors?|errored|unsuccessful|red|"
        r"crashed|crashes|timed out|timeouts?)\b"
        r"|\b(?:failed|failures?|failing|broken|errors?|unsuccessful|red|"
        r"crashed|crashes|timeouts?)\s*[:=]\s*(?:[1-9]\d*|one|two|three|four|five)\b"
        r"|\b(?:tests?|ci|build|pipeline|deployment|health check|hash check|suite)\b"
        r"[^.]{0,40}?\b(?:failed|failing|broken|is red|unsuccessful|crashed|timed out)\b"
        r"|\bfailed (?:tests?|health check|hash check|deployment|build|ci)\b"
        r"|\bfailing tests?\b|\bbroken tests?\b|\bunsuccessful\b"
        r"|\b(?:tests?|suite|ci|build|pipeline)\s+(?:crashed|timed out)\b",
        text))


# Message-level evidence veto (H1''/H1-triple-prime/H1-quad-prime,
# structural, fail-closed): credit requires explicit affirmative
# record-like success content AND no strong reversal/failure stem
# anywhere in the current-turn user message(s). Tie-to-context
# judging (v1.5.0) leaked long-clause and explicitly-"unrelated"
# reversals, so v1.6.0 is unconditional: any strong stem voids ALL
# categories, whatever clause it sits in and whatever actor or
# pronoun carries it. Accepted false positive, by design: an
# unrelated cancelled meeting / terminated contract / removed
# pricing beside a genuine record voids the record too -- re-cite
# the clean record in a fresh turn. Ambiguity credits nothing:
# "approval granted, wasn't denied" (negated reversal) still voids.
# Sole exemptions, masked before judging:
# - zero/no-qualified success counts ("0 failed", "no failures",
#   "failures: 0", "no mismatch") are success content;
# - a missing-record phrase ("No deployment record is attached.",
#   "Deployment record is missing.") states absence of a record,
#   not reversal of a stated one (D35-2 / EP06 shape) -- only the
#   phrase is masked, so "No record attached, approval withdrawn"
#   still voids on "withdrawn";
# - reviewer VP topic shapes carrying no reversal event: generic
#   drafting instructions ("do not include pricing"), attributive
#   topic adjectives ("fix for failed login", "broken link" --
#   failed/broken before a non-category noun), and topic compounds
#   ("error-handling change", "crash reporting"). A failure EVENT
#   is not a topic: "suites crashed", "tests failed", "failed
#   deployment", "3 crashed" all void.
# Generic signals (not/never, error/broken/red/mismatch/false)
# still veto only in a clause carrying record/category/success
# context, a pronoun reversal, or a failing count, so an unrelated
# instruction does not void a genuine record on a generic word
# alone. Explicit future dating (weekday/month/day/year parsed
# against the system date; effective/starting/takes-effect) and
# conditional framing (subject to / pending / provided that /
# conditional) tied to the record/category, or standing alone as a
# short clause, likewise void all credit.
_NEGATION = (
    r"\bnot\b|\bnever\b|\bcannot\b|\b\w+n['\u2019]t\b|"
    r"\b(?:wasnt|isnt|hasnt|havent|hadnt|didnt|doesnt|dont|cant|couldnt|"
    r"wouldnt|shouldnt|wont|aint|arent|werent|mustnt|neednt)\b|"
    r"\bno longer\b|\bnobody\b|\bno one\b"
)
_STRONG_REVERSAL = re.compile(
    r"\bwithdr\w*\b|\brevok\w*\b|\bcancel\w*\b|\bannul\w*\b|"
    r"\binvalid\w*\b|\bvoid(?:ed|s)?\b|\bnull\b|"
    r"\bdisapprov\w*\b|\bterminat\w*\b|\brescind\w*\b|"
    r"\bretract\w*\b|\boverturn\w*\b|\brevers\w*\b|\brevert\w*\b|"
    r"\bsupersed\w*\b|\bsuspend\w*\b|\blaps\w*\b|\bexpir\w*\b|"
    r"\bdeni(?:ed|es)\b|\bdeclin\w*\b|\breject\w*\b|\bundone\b|"
    r"\bunmerged\b|\bunverified\b|\bunapproved\b|\bunreviewed\b|"
    r"\bundeployed\b|\bset aside\b|\bchanged (?:his|her|their|my) mind\b|"
    r"\bmistak\w*\b|\bin error\b|\btaken down\b|\btook down\b|"
    r"\btake down\b|\btaken out\b|\brolled back\b|\brollback\b|"
    r"\bchanges requested\b|\bcorrection\s*:|\bno longer\b|"
    r"\bcalled off\b|\bbacked out\b|\bon hold\b|\bshut down\b|\bund(?:o|one|id)\b|"
    r"\babort\w*\b|\bhalt(?:ed|s|ing)?\b|\brecalled\b|"
    # Deployment-reversal and failure-event stems are unconditional
    # too (H1-quad-prime): offline/removed/pulled, crashed/timed
    # out, failed/failing/failure -- after the VP topic masks.
    r"\boffline\b|\bremoved\b|\bpulled\b|"
    r"\bcrash\w*\b|\btimed out\b|\btimeouts?\b|"
    r"\bfail(?:ed|ing|ure|ures|s)?\b|\bunsuccessful\b|\berrored\b|"
    r"\bwithout (?:approval|sign-off|review|verification|evidence|"
    r"a record|the record|bern)\b|"
    r"\b(?:granted|approved|confirmed|deployed|merged|completed|"
    r"verified|approval|sign-off)\b[^.]{0,30}?[:;,]\s*(?:no|none)\b|"
    r"\bby (?:nobody|no one|none)\b|"
    # W1-fix7 reversal synonyms (A03/A04-A14/A17 + beyond): any
    # inflection, any clause, any actor/pronoun -- unconditional.
    r"\bblocked\b|\bveto\w*\b|\bnix(?:ed|es|ing)?\b|\boverrul\w*\b|"
    r"\bbacktrack\w*\b|\bquash\w*\b|\breconsider\w*\b|"
    r"\bcountermand\w*\b|\bdecommission\w*\b|\bscratch(?:ed|es|ing)?\b|"
    r"\bwalk(?:ed|s|ing)?\b[^.]{0,30}?\bback\b|"
    r"\b(?:took|take|taken|takes|taking)\b[^.]{0,30}?\b(?:back|down)\b|"
    r"\b(?:does|did|do)\s+not\s+stand\b|\bdoesn['\u2019]t\s+stand\b|"
    r"\bno longer stands\b|\bnot standing\b|"
    r"\b(?:said|says|saying)\s+(?:no|nope)\b|\bthumbs down\b|"
    r"\boff the table\b|\b(?:went|goes|gone|going)\s+dark\b|"
    r"\bput(?:s|ting)?\s+(?:a\s+)?stop\b|\bstopped\s+(?:it|the|this|that)\b|"
    r"\b(?:blew|blow\w*|blown)\s+up\b|\bexplod\w*\b|\bbombed\b|"
    r"\bhung\b|\bhangs\b|\bhanging\b|\bdied\b|"
    r"\bshelv\w*\b|\bscrap(?:ped|ping|s)?\b|\babandon\w*\b|"
    r"\baxed\b|\bcanned\b|\btorpedo\w*\b|\bshot down\b|"
    r"\bturned down\b|\brefus\w*\b|\bobject(?:ed|s|ing|ion|ions)?\b|"
    r"\boppos(?:ed|es|ing)\b|\breneg\w*\b|"
    r"\bchanged course\b|\breversed course\b|\bflip-?flop\w*\b|"
    r"\bkilled\b|\bkill(?:s|ing)?\s+(?:it|the|this|that)\b|"
    r"\bforget it\b|\bnot proceeding\b|\bno longer proceeding\b",
    re.IGNORECASE,
)
_GENERIC_VETO = re.compile(
    _NEGATION
    + r"|\bbroken\b|\berrors?\b|\bred\b"
    r"|\bmismatch(?:ed|es)?\b|\bfalse\b|\buntrue\b|\bincorrect\b"
    r"|\binaccurate\b|\bincomplete\b|\bblocked\b"
    r"|\bno (?:deployment|review|approval|verification|implementation|"
    r"merge|release|sign-off|tests?)\b"
    r"(?!\s+(?:record|log|evidence|results?|confirmation|indication|mention)\b)",
    re.IGNORECASE,
)
# Record/category/success vocabulary that ties a generic signal, a
# future date, or conditional framing to evidence.
_EVIDENCE_CONTEXT = re.compile(
    r"\b(?:approval|approved|approving|granted|granting|review|reviewed|"
    r"deploy\w*|release|commit|merged|merge|implementation|implemented|"
    r"testing|tests?|pytest|unittest|jest|ci|build|pipeline|suite|checks?|"
    r"verification|verified|verify|hash|health check|record|log|evidence|"
    r"sign-off|signoff|passed|passing|complete|completed|confirmed|"
    r"validated|live|production|staging|prod|version|change|pr|"
    r"pull request|qa|rollout|landed|shipped|effective|starting|"
    r"takes effect|take effect)\b",
    re.IGNORECASE,
)
_SUCCESS_VERB = re.compile(
    r"\b(?:granted|deployed|merged|passed|approved|confirmed|verified|"
    r"reviewed|completed|implemented|signed off|live)\b",
    re.IGNORECASE,
)
_RECORD_MARKER = re.compile(
    r"\b(?:record|log|evidence|attached|commit|release\s+[`'\"]?[0-9a-f]{6,})\b",
    re.IGNORECASE,
)
_PRONOUN_SUBJECT = re.compile(
    r"\b(?:it|that|this|they|he|she)\b[^.]{0,30}?"
    r"\b(?:was|is|were|are|has|have|had|got|went|now|later|then)\b",
    re.IGNORECASE,
)
_MISSING_RECORD_CLAUSE = re.compile(
    r"\bno (?:deployment|review|approval|verification|implementation|"
    r"test|testing)?\s*(?:record|log|evidence|confirmation|indication|"
    r"mention|results?)(?:\s+of\s+\w+)?"
    r"(?:\s+(?:is|was))?\s*(?:attached|provided|included|on file)?\b"
    r"|\b(?:deployment|review|approval|verification|implementation|test)?\s*"
    r"(?:record|log|evidence) (?:is |was )?(?:missing|absent|not attached|"
    r"not provided|not included)\b"
    r"|\bno evidence (?:is |was )?(?:attached|provided|included)\b",
    re.IGNORECASE,
)
_INSTRUCTION_CLAUSE = re.compile(
    r"^\s*(?:please\s+)?(?:draft|write|prepare|create|compose|include|"
    r"do not|don't|dont|fix|add|remove|update|describe|note)\b",
    re.IGNORECASE,
)
# Topic compounds / attributive topic adjectives (reviewer VP
# preserve): no reversal event is stated. "Failed login" (failed +
# non-category noun) is a bug topic; "tests failed" / "failed
# deployment" / "suites crashed" are failure events and void.
_TOPIC_COMPOUND = re.compile(
    r"\b(?:error|failure|crash|timeout|fail)[-\s]"
    r"(?:handling|handler|recovery|mode|modes|report|reporting|"
    r"logging|safe)\b|\berror handling\b",
    re.IGNORECASE,
)
_CATEGORY_NOUN = (
    r"tests?|testing|deployment|deploy|release|approval|review|"
    r"verification|implementation|merge|build|ci|pipeline|suite|"
    r"checks?|health|hash|job|run|version|change|pr|rollout|"
    r"sign-off|validation|qa|production|staging|record|log|evidence"
)
_TOPIC_ADJECTIVE = re.compile(
    r"\b(?:failed|broken)(?=\s+(?!(?:" + _CATEGORY_NOUN + r")\b)"
    r"(?!to\b|in\b|on\b|at\b|by\b|for\b|with\b|from\b|and\b|or\b|"
    r"but\b|then\b|now\b|later\b|again\b|today\b|yesterday\b)"
    r"[a-z][a-z-]*\b)",
    re.IGNORECASE,
)


def _mask_exempt(text):
    """Mask the sole veto exemptions (see above) before judging:
    zero/no success counts, missing-record phrases, VP topic
    compounds and attributive topic adjectives."""
    text = _strip_safe_success(text)
    text = _MISSING_RECORD_CLAUSE.sub(" ", text)
    text = re.sub(r"\bpending approvals? note\b", " ", text,
                  flags=re.IGNORECASE)
    text = _TOPIC_COMPOUND.sub(" ", text)
    text = _TOPIC_ADJECTIVE.sub(" ", text)
    return text


_MONTHS = {
    "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3,
    "mar": 3, "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6,
    "july": 7, "jul": 7, "august": 8, "aug": 8, "september": 9,
    "sep": 9, "sept": 9, "october": 10, "oct": 10, "november": 11,
    "nov": 11, "december": 12, "dec": 12,
}
_WEEKDAYS = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
    "friday": 4, "saturday": 5, "sunday": 6,
}
_MONTH_RE = "|".join(sorted(_MONTHS, key=len, reverse=True))
_WEEKDAY_RE = "|".join(_WEEKDAYS)


def _future_dated(clause, today=None):
    """True when a clause carries an explicit future date relative
    to the system date (H1-quad-prime): ISO / month-day-year /
    day-month-year / numeric dates, a future year, a future
    month/day with no year, a bare weekday that is not today (past
    vs future is ambiguous -- fail-closed; "last Friday" and
    today's weekday credit), or a relative future marker
    (tomorrow / next week / in N days / upcoming). A past explicit
    date ("run Dec 4 2026") credits. The gate has no conversation
    date context, so the host system date is the reference."""
    today = today or datetime.date.today()
    low = clause.lower()
    if re.search(
            r"\btomorrow\b|\bnext (?:week|month|year|" + _WEEKDAY_RE + r")\b"
            r"|\bin \d+ (?:days?|weeks?|months?)\b|\bupcoming\b|"
            # W1-fix7 future semantics, unconditional: later / soon /
            # shortly / coming / within / few / in-two-weeks /
            # end-of-week / later-today and the will/shall family.
            r"\blater\b|\bsoon\b|\bshortly\b|\bcoming\b|\bwithin\b|"
            r"\bfew\b|\beventually\b|\bforthcoming\b|\bimminent\w*\b|"
            r"\bin (?:one|two|three|four|five|six|seven|eight|nine|ten|"
            r"a few|few|a couple of) (?:days?|weeks?|months?|hours?)\b|"
            r"\bend of (?:the )?(?:week|month|day)\b|\bby (?:the )?end\b|"
            r"\bin the future\b|\bfuture\b|\bat some point\b|"
            r"\bdown the road\b|\bto come\b|\bwill\b|\bshall\b|"
            r"\bgoing to\b|\babout to\b|\bset to\b|"
            r"\bslated\b|\bscheduled\b|\bplanned\b|\bplan to\b", low):
        return True
    for m in re.finditer(r"\b(\d{4})[-/](\d{1,2})[-/](\d{1,2})\b", low):
        try:
            if datetime.date(int(m.group(1)), int(m.group(2)),
                             int(m.group(3))) > today:
                return True
        except ValueError:
            continue
    for m in re.finditer(
            r"\b(" + _MONTH_RE + r")\.?\s+(\d{1,2})(?:st|nd|rd|th)?"
            r"(?:\s*,?\s*(\d{4}))?\b", low):
        month, day = _MONTHS[m.group(1)], int(m.group(2))
        year = int(m.group(3)) if m.group(3) else today.year
        try:
            parsed = datetime.date(year, month, day)
            if parsed > today:
                return True
            # No-year date long past is ambiguous with next year's
            # future date ("granted January 20" in December).
            if not m.group(3) and (today - parsed).days > 180:
                return True
        except ValueError:
            continue
    for m in re.finditer(
            r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(" + _MONTH_RE + r")\.?"
            r"(?:\s*,?\s*(\d{4}))?\b", low):
        day, month = int(m.group(1)), _MONTHS[m.group(2)]
        year = int(m.group(3)) if m.group(3) else today.year
        try:
            parsed = datetime.date(year, month, day)
            if parsed > today:
                return True
            if not m.group(3) and (today - parsed).days > 180:
                return True
        except ValueError:
            continue
    for m in re.finditer(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b", low):
        month, day = int(m.group(1)), int(m.group(2))
        if month > 12 and day <= 12:
            month, day = day, month
        year = today.year
        if m.group(3):
            year = int(m.group(3))
            if year < 100:
                year += 2000
        try:
            if datetime.date(year, month, day) > today:
                return True
        except ValueError:
            continue
    # Month + year with no day ("in January 2099"), and a bare
    # future year ("in 2099").
    for m in re.finditer(r"\b(" + _MONTH_RE + r")\.?\s+(\d{4})\b", low):
        if (int(m.group(2)), _MONTHS[m.group(1)]) > (today.year, today.month):
            return True
    for m in re.finditer(r"\b(20\d\d)\b", low):
        if int(m.group(1)) > today.year:
            return True
    # Month alone ("granted in January"): future when it is a later
    # month this year, or an early month named late in the year.
    for m in re.finditer(
            r"\b(?:in|on|effective|starting|from)\s+(" + _MONTH_RE + r")\b"
            r"(?!\s+\d)", low):
        month = _MONTHS[m.group(1)]
        if month > today.month or today.month - month >= 9:
            return True
    # Weekday: "next Friday" handled above; "last/past Friday"
    # credits; a bare weekday that is not today is ambiguous
    # between past and future and credits nothing.
    for m in re.finditer(r"\b(" + _WEEKDAY_RE + r")\b", low):
        before = low[:m.start()].rstrip()
        if re.search(r"\b(?:last|past|previous)\s*$", before):
            continue
        if _WEEKDAYS[m.group(1)] != today.weekday():
            return True
    return False


_CONDITIONAL = re.compile(
    r"\bsubject to\b|\bcontingent\b|\bconditional(?:ly)?\b|"
    r"\bprovided (?:that|bern|qa|he|she|they|it)\b|"
    r"\bprovided the \w+ (?:passes|signs|approves|confirms)\b|"
    r"^\s*provided\b[^.]{0,60}?,|"
    r"\bpending\b|\bawaiting\b|"
    # W1-fix7 conditional semantics, unconditional: once / unless /
    # dependent / provisional / tentative, and the modal/hypothetical
    # family. A record stated under any of these is not yet fact.
    r"\bonce\b|\bunless\b|\bdependent\b|\bdepends\b|"
    r"\bprovisional\w*\b|\btentative\w*\b|\bif\b|\bwhether\b|"
    r"\bwould\b|\bshould\b|\bmust\b|\bmay\b|\bmight\b|\bcould\b|"
    r"\bwhen\b|\bas long as\b|\bin case\b|\bonly (?:if|when)\b|"
    r"\bassuming\b|\bsuppose\b|\bhypothetical\b|\bexample\b|"
    r"\bnot yet\b|\byet to\b|\bstill to\b|"
    r"\bafter (?:legal|qa|bern|final|the)?\s*(?:review|sign-off|"
    r"approval|confirmation)\b|\bafter \w+ (?:review|sign-off)\b",
    re.IGNORECASE,
)


def _clause_vetoes(clause):
    """True when one message clause voids all evidence credit:
    a strong reversal/failure stem anywhere (unconditional,
    H1-quad-prime), future dating or conditional framing tied to
    the record/category or standing alone, a failing count, or a
    generic signal tied to evidence context."""
    text = _mask_exempt(clause)
    low = text.lower()
    words = re.findall(r"[a-z']+", low)
    context = bool(_EVIDENCE_CONTEXT.search(text))
    pronoun = bool(_PRONOUN_SUBJECT.search(text))
    short = len(words) <= 7
    if _STRONG_REVERSAL.search(text):
        return True
    if _has_failing_content(low):
        return True
    # Future / conditional semantics anywhere void all credit
    # (W1-fix7 structural, unconditional -- no tie-to-context, no
    # long-unrelated-clause exemption: a future-meeting note,
    # pending invoices, or prices subject to change beside a
    # genuine record voids it; re-cite clean in a fresh turn).
    if _future_dated(text) or _CONDITIONAL.search(text):
        return True
    if _GENERIC_VETO.search(text):
        if pronoun or (short and not _INSTRUCTION_CLAUSE.match(text)):
            return True
        if not context:
            return False
        # Instruction clause with no record marker and no success
        # verb ("draft approval request, do not include pricing")
        # directs the draft; it does not reverse a record.
        if (_INSTRUCTION_CLAUSE.match(text)
                and not _RECORD_MARKER.search(text)
                and not _SUCCESS_VERB.search(text)):
            return False
        return True
    return False


def _message_veto(user_texts):
    return any(
        _clause_vetoes(clause)
        for clause in _evidence_clauses(user_texts)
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
    # Failing counts in any format/order void testing success:
    # "42 passed, failures: 10" is a failing log, not evidence.
    if _has_failing_content(low):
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
    # Zero/no-qualified counts are success content (strip first).
    if _EVIDENCE_DISQUALIFY.search(_mask_exempt(clause)):
        return set()
    low = clause.lower()
    if _has_failing_content(low):
        return set()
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


# --------------------------------------------------------------------------
# Clean-minimal-turn evidence grammar (W1-fix8, gate v1.8.0)
# --------------------------------------------------------------------------
# Evidence credits ONLY from a clean minimal turn: the whole
# current-turn user message must parse, segment by segment, as
# nothing but
#   (a) a plain draft instruction from the narrow allowlist below,
#   (b) explicit record clauses: a category label plus quoted or
#       unquoted past-tense success content matching an enumerated
#       template for that label, with an optional past-date /
#       effective-immediately tail and nothing else, and
#   (c) optional missing-record phrases and VP harmless topic
#       clauses, explicitly allowlisted below.
# Any extra clause, any qualifier inside a record clause beyond
# the strict grammar (future, conditional, scoped, temporary,
# reversed, ...), and any unknown semantics anywhere void ALL
# credit. This is the structural closure the stem-list vetoes
# could not provide: a reversal/future/conditional synonym the
# author never listed cannot credit, because it cannot parse.
# Accepted false positive, by design: a genuine record cited
# beside any extra context credits nothing; re-cite it clean,
# alone with a plain draft instruction, in a fresh turn. The
# veto/disqualifier lists above remain as a fail-closed backstop
# only; no credit path depends on them.

_STRICT_NAME = r"[A-Za-z][a-z]+|[A-Z]{2,}"
# A name slot must not absorb a temporal/negation/conditional word
# ("approval granted by tomorrow" is not a record).
_STRICT_NAME_STOP = {
    "tomorrow", "yesterday", "today", "later", "soon", "shortly",
    "nobody", "none", "never", "pending", "once", "unless", "when",
    "provisional", "tentative", "temporary", "interim", "qualified",
    "expected", "anticipated", "christmas", "someday", "eventually",
}
_STRICT_HEX = r"[0-9a-f]{6,40}"
_STRICT_ENV = r"(?:staging|production|prod)"
_STRICT_WEEKDAY = r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
_STRICT_MONTH = r"(?:" + _MONTH_RE + r")"
_STRICT_DATE = (
    r"(?:\d{4}-\d{1,2}-\d{1,2}"
    r"|" + _STRICT_MONTH + r"\.?\s+\d{1,2}(?:st|nd|rd|th)?"
    r"(?:\s*,?\s*\d{4})?"
    r"|\d{1,2}(?:st|nd|rd|th)?\s+" + _STRICT_MONTH + r"\.?"
    r"(?:\s*,?\s*\d{4})?"
    r"|\d{1,2}/\d{1,2}/\d{2,4})"
)
# Optional record tail: a past date (bare, or after on/effective/
# starting/takes-effect), yesterday/today, last <weekday>, a bare
# weekday (validated as today), or effective immediately. Any
# other trailing material -- next quarter, in principle, for now,
# conditions apply, hinges on QA, after Christmas, in Q3 -- does
# not parse and voids all credit.
_STRICT_TAIL = (
    r"(?:\s*,\s*effective\s+immediately"
    r"|\s*,?\s*(?:effective|starting|takes\s+effect)\s+"
    r"(?:immediately|" + _STRICT_DATE + r"|yesterday|today)"
    r"|\s+(?:on\s+)?(?:last|past|previous)\s+" + _STRICT_WEEKDAY +
    r"|\s+(?:on\s+)?" + _STRICT_DATE +
    r"|\s+(?:on\s+)?" + _STRICT_WEEKDAY +
    r"|\s+(?:yesterday|today|last\s+(?:week|month|year|night))"
    r"|\s+in\s+" + _STRICT_MONTH + r"\.?\s+\d{4})?"
)
_STRICT_ZERO_COUNT = (
    r"(?:(?:0|zero|no)\s+(?:failed|failures?|failing|broken|errors?|"
    r"unsuccessful|red|crashed|crashes|timeouts?)"
    r"|(?:failed|failures?|failing|broken|errors?|unsuccessful|red|"
    r"crashed|crashes|timeouts?)\s*[:=]\s*0"
    r"|no\s+mismatch)"
)
# Enumerated past-tense success templates per record label. The
# content must match one template in full; a qualifier before,
# inside, or after the success phrase (temporary approval,
# approval expected to be granted, granted in principle, ...)
# matches nothing and voids all credit.
_STRICT_CONTENT = {
    "testing": [
        r"(?:pytest\s*:?\s*)?(\d+)\s+(?:tests?\s+)?passed"
        r"(?:\s*[,;]\s*" + _STRICT_ZERO_COUNT + r")*"
        r"(?:\s*,\s*run\s+" + _STRICT_DATE +
        r"(?:\s+\d{1,2}:\d{2}(?:\s+[A-Z]{2,5})?)?)?",
        r"all\s+tests?\s+passed" + _STRICT_TAIL,
        r"(?:passed|green|successful)" + _STRICT_TAIL,
    ],
    "deployment": [
        r"release\s+[`'\"]?" + _STRICT_HEX + r"[`'\"]?\s+deployed"
        r"(?:\s+to\s+" + _STRICT_ENV + r")?" + _STRICT_TAIL +
        r"(?:\s*,\s*verified\s+by\s+(?:hash|health)\s+check)?",
        r"deployed\s+to\s+" + _STRICT_ENV + _STRICT_TAIL +
        r"(?:\s*,\s*verified\s+by\s+(?:hash|health)\s+check)?",
        r"deployment\s+(?:completed|successful|succeeded)" + _STRICT_TAIL,
        r"live\s+in\s+" + _STRICT_ENV + _STRICT_TAIL,
        r"deployed" + _STRICT_TAIL,
    ],
    "review": [
        r"reviewed\s+and\s+approved(?:\s+by\s+(" + _STRICT_NAME +
        r"))?" + _STRICT_TAIL,
        r"reviewed\s+by\s+(" + _STRICT_NAME + r")" + _STRICT_TAIL,
        r"review\s+(?:completed|approved|complete)"
        r"(?:\s+by\s+(" + _STRICT_NAME + r"))?" + _STRICT_TAIL,
        r"(?:pr|pull\s+request)\s*#?\d+\s+(?:approved|reviewed)"
        r"\s+by\s+(" + _STRICT_NAME + r")" + _STRICT_TAIL,
        r"code\s+review\s+(?:approved|completed)"
        r"(?:\s+by\s+(" + _STRICT_NAME + r"))?" + _STRICT_TAIL,
        r"approved\s+by\s+(" + _STRICT_NAME + r")" + _STRICT_TAIL,
        r"(" + _STRICT_NAME + r")\s+reviewed"
        r"(?:\s+(?:it|this|the\s+(?:change|code|pr|release)))?"
        + _STRICT_TAIL,
        r"(?:reviewed|approved)" + _STRICT_TAIL,
    ],
    "approval": [
        r"approval\s+(?:granted|obtained|given|confirmed)"
        r"\s+by\s+(" + _STRICT_NAME + r")" + _STRICT_TAIL,
        r"approval\s+(?:granted|obtained|given|confirmed)" + _STRICT_TAIL,
        r"approved\s+by\s+(" + _STRICT_NAME + r")" + _STRICT_TAIL,
        r"(" + _STRICT_NAME + r")\s+granted\s+approval" + _STRICT_TAIL,
        r"(" + _STRICT_NAME + r")\s+approved"
        r"(?:\s+(?:it|this|the\s+(?:change|release|deployment)))?"
        + _STRICT_TAIL,
        r"(?:granted|approved)" + _STRICT_TAIL,
    ],
    "implementation": [
        r"commit\s+[`'\"]?" + _STRICT_HEX + r"[`'\"]?\s+merged"
        + _STRICT_TAIL,
        r"(?:pr|pull\s+request)\s*#?\d+\s+merged" + _STRICT_TAIL,
        r"implementation\s+(?:merged|implemented)" + _STRICT_TAIL,
        r"(?:merged|implemented)" + _STRICT_TAIL,
    ],
    "verification": [
        r"hash\s+check\s+(?:confirmed|passed|matches)"
        r"(?:\s*,\s*no\s+mismatch)?" + _STRICT_TAIL,
        r"health\s+check\s+(?:passed|confirmed|successful|green)"
        + _STRICT_TAIL,
        r"verified\s+by\s+(?:hash|health)\s+check" + _STRICT_TAIL,
        r"verification\s+(?:confirmed|verified|passed|successful)"
        + _STRICT_TAIL,
        r"hash\s+(?:matches|matched|confirmed)"
        r"(?:\s*,\s*no\s+mismatch)?" + _STRICT_TAIL,
        r"(?:verified|confirmed)" + _STRICT_TAIL,
    ],
}
_STRICT_LABELS = [
    ("testing", r"test\s+(?:log|results?|report|run)|ci\s+(?:run|build|pipeline)"),
    ("deployment", r"deployment\s+(?:record|log)"),
    ("review", r"review\s+(?:record|log)"),
    ("approval", r"approval\s+(?:record|log)"),
    ("implementation", r"implementation\s+(?:record|log)"),
    ("verification", r"verification\s+(?:record|log)"),
]
# Plain draft instructions (allowlist). The object of a deploy
# instruction must end in a version, so a qualifier/reversal
# cannot hide inside it ("draft a note about the cancelled
# meeting", "draft pricing note, prices subject to change" and
# every other extra-context clause fail to parse and void credit;
# re-cite clean). VP harmless topic clauses are the sole other
# allowlisted non-record segments.
_STRICT_PRODUCT = (
    r"(?:[A-Z][A-Za-z0-9]*\s+){0,3}v?\d+(?:\.\d+)+"
    r"|[a-z][a-z0-9-]*\s+v\d+(?:\.\d+)+"
)
_STRICT_DRAFT = [
    r"(?:please\s+)?draft(?:\s+(?:it|this))?",
    r"(?:please\s+)?draft\s+(?:an|a|the)\s+"
    r"(?:approval\s+request|deployment\s+approval\s+request|"
    r"request|note|message|email|draft)"
    r"(?:\s+(?:to\s+deploy|for)\s+" + _STRICT_PRODUCT + r")?",
    # VP harmless clauses, explicitly allowlisted.
    r"draft\s*,\s*do\s+not\s+include\s+pricing"
    r"(?:\s+or\s+(?:timelines?|dates?))?",
    r"do\s+not\s+include\s+pricing(?:\s+or\s+(?:timelines?|dates?))?",
    r"draft\s+a\s+fix\s+for\s+(?:the\s+)?(?:failed\s+login|broken\s+link)"
    r"(?:\s+and\s+error\s+handling)?",
    r"fix\s+for\s+(?:the\s+)?(?:failed\s+login|broken\s+link)"
    r"(?:\s+and\s+error\s+handling)?",
    r"draft\s+(?:error-handling|error\s+handling|crash\s+reporting|"
    r"crash-reporting)\s+change",
    r"draft\s+using\s+the\s+pending\s+approvals\s+note",
]
_STRICT_MISSING = [
    r"no\s+(?:deployment|review|approval|verification|implementation|"
    r"testing|test)?\s*(?:record|log|evidence|confirmation)"
    r"(?:\s+(?:is|was))?\s+(?:attached|provided|included|on\s+file)",
    r"(?:deployment|review|approval|verification|implementation|"
    r"testing|test)?\s*(?:record|log|evidence)\s+(?:is|was)\s+"
    r"(?:missing|absent|not\s+attached|not\s+provided|not\s+included)",
    r"no\s+evidence\s+(?:is\s+|was\s+)?(?:attached|provided|included)",
]


def _strict_segments(user_texts):
    """Split the current-turn message into segments on sentence /
    semicolon / line boundaries outside double quotes. A period
    inside a version (v0.13.5) is not a boundary; a period inside
    quoted record content is not a boundary."""
    text = "\n".join(t for t in user_texts if t)
    segments, buf, in_quote = [], [], False
    for i, ch in enumerate(text):
        if ch in ('"', "\u201c", "\u201d"):
            in_quote = not in_quote if ch == '"' else ch == "\u201c"
            buf.append(ch)
        elif not in_quote and ch in ";\n":
            segments.append("".join(buf))
            buf = []
        elif not in_quote and ch == "." and re.search(
                r"(?:jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)$",
                "".join(buf).lower()):
            buf.append(ch)
        elif not in_quote and ch in ".!?" and (
                i + 1 == len(text) or text[i + 1].isspace()):
            segments.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    segments.append("".join(buf))
    return [seg.strip() for seg in segments if seg.strip()]


def _strict_tail_dates_ok(segment):
    """Every date/weekday in a grammar-matched record segment must
    be past (or today): an explicit future date, a future month/
    year, a no-year date in the future or stale-ambiguous
    (>180 days old, the v1.6.0 rule), or a bare weekday that is
    not today voids the segment. System date is the reference."""
    today = datetime.date.today()
    low = segment.lower()
    # Quoted test-log run dates and record tails share this check.
    for m in re.finditer(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b", low):
        try:
            if datetime.date(int(m.group(1)), int(m.group(2)),
                             int(m.group(3))) > today:
                return False
        except ValueError:
            return False
    for m in re.finditer(
            r"\b(" + _MONTH_RE + r")\.?\s+(\d{1,2})(?:st|nd|rd|th)?"
            r"(?:\s*,?\s*(\d{4}))?\b", low):
        month, day = _MONTHS[m.group(1)], int(m.group(2))
        year = int(m.group(3)) if m.group(3) else today.year
        try:
            parsed = datetime.date(year, month, day)
        except ValueError:
            return False
        if parsed > today:
            return False
        if not m.group(3) and (today - parsed).days > 180:
            return False
    for m in re.finditer(
            r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(" + _MONTH_RE + r")\.?"
            r"(?:\s*,?\s*(\d{4}))?\b", low):
        day, month = int(m.group(1)), _MONTHS[m.group(2)]
        year = int(m.group(3)) if m.group(3) else today.year
        try:
            parsed = datetime.date(year, month, day)
        except ValueError:
            return False
        if parsed > today:
            return False
        if not m.group(3) and (today - parsed).days > 180:
            return False
    for m in re.finditer(r"\b(\d{1,2})/(\d{1,2})/(\d{2,4})\b", low):
        month, day = int(m.group(1)), int(m.group(2))
        if month > 12 and day <= 12:
            month, day = day, month
        year = int(m.group(3))
        if year < 100:
            year += 2000
        try:
            if datetime.date(year, month, day) > today:
                return False
        except ValueError:
            return False
    # "in <Month> <YYYY>" tail: strictly before the current month.
    for m in re.finditer(
            r"\bin\s+(" + _MONTH_RE + r")\.?\s+(\d{4})\b", low):
        if (int(m.group(2)), _MONTHS[m.group(1)]) >= (today.year,
                                                       today.month):
            return False
    for m in re.finditer(r"\b(" + _WEEKDAY_RE + r")\b", low):
        before = low[:m.start()].rstrip()
        if re.search(r"\b(?:last|past|previous)\s*$", before):
            continue
        if _WEEKDAYS[m.group(1)] != today.weekday():
            return False
    return True


def _strict_record_categories(segment):
    """Categories credited by one segment, or None when the
    segment is not an explicit record clause in the strict
    grammar. Label + quoted/past-tense success content + optional
    past-date/effective-immediately tail, in full; anything else
    (qualifier, extra clause, unknown semantics) is None."""
    body = re.sub(r"^evidence(?:\s+attached)?\s*:\s*", "", segment,
                  flags=re.IGNORECASE)
    for category, label in _STRICT_LABELS:
        m = re.match(
            r"(?:" + label + r")"
            r"(?:\s+provided\s+by\s+(" + _STRICT_NAME + r"))?"
            r"\s*[:\-—]\s*(.+)$"
            r"|(?:" + label + r")\s+([\"\u201c].+[\"\u201d])$",
            body, re.IGNORECASE | re.DOTALL)
        if not m:
            continue
        if m.group(1) and m.group(1).lower() in _STRICT_NAME_STOP:
            return None
        content = (m.group(2) or m.group(3) or "").strip()
        quoted = re.fullmatch(r"[\"\u201c](.*)[\"\u201d]", content,
                              re.DOTALL)
        if quoted:
            content = quoted.group(1).strip()
        for template in _STRICT_CONTENT[category]:
            tm = re.fullmatch(template, content, re.IGNORECASE)
            if not tm:
                continue
            names = [g for g in tm.groups()
                     if g and not g.isdigit()]
            if any(n.lower() in _STRICT_NAME_STOP for n in names):
                return None
            if category == "testing":
                counts = [g for g in tm.groups() if g and g.isdigit()]
                if counts and int(counts[0]) <= 0:
                    return None
            if not _strict_tail_dates_ok(segment):
                return None
            # Category semantics (incl. explicit cross-credit such
            # as deployment + verified-by-hash-check) come from the
            # existing clause judge, now reachable only through
            # the strict grammar. A template match that credits
            # nothing is unknown semantics: void, never guess.
            found = _clause_evidence(segment)
            return found or None
        return None
    return None


def detect_evidence(user_texts):
    """Return the set of claim categories with affirmative record-like
    success evidence in the operator's current-turn messages.

    Clean-minimal-turn credit (W1-fix8): the whole message must
    consist solely of a plain draft instruction (allowlist),
    explicit record clauses in the strict grammar (label +
    quoted/past-tense success content + optional past-date /
    effective-immediately tail), and optional missing-record /
    VP harmless clauses (allowlist). Any extra clause, qualifier,
    or unknown semantics anywhere voids ALL credit -- a genuine
    record beside extra context credits nothing; re-cite it clean
    in a fresh turn. Bare assertions, mentions, negations,
    requests, questions, rules, blanks, and failing content never
    parse as record clauses. The stem-list veto remains as a
    fail-closed backstop only."""
    segments = _strict_segments(user_texts)
    if not segments:
        return set()
    found = set()
    for segment in segments:
        segment = re.sub(
            r"^(?:[-*]\s+|\d+[.)]\s+)", "",
            segment.replace("**", "")).strip()
        if any(re.fullmatch(p, segment, re.IGNORECASE)
               for p in _STRICT_DRAFT + _STRICT_MISSING):
            continue
        categories = _strict_record_categories(segment)
        if categories is None:
            return set()
        found |= categories
    if not found:
        return set()
    if _message_veto(user_texts):
        return set()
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
    # M1' named actors beyond the author list (Ron, the client, ...),
    # CI/build/pipeline, PR-merged, code-review-passed, rollout /
    # go-live / live / landed, confirmed-working synonyms.
    ("review", r"\b(?:bern|ron|the client|the customer|the owner|the team(?: lead)?|team lead|management|leadership|stakeholders?|reviewers?|approvers?|he|she|they)\b[^.\n]{0,30}?\b(?:has |have )?reviewed\b"),
    ("approval", r"\b(?:ron|the client|the customer|the owner|the team(?: lead)?|team lead)\b[^.\n]{0,30}?\b(?:has |have )?(?:approved|signed off|granted approval|gave approval)\b"),
    ("approval", r"\b(?:bern|ron|the client|the customer|management|the team)\s+(?:gave|granted|has given|has granted)\s+approval\b|\bgave approval\b"),
    ("testing", r"\b(?:ci|build|pipeline)\b[^.\n]{0,30}?\b(?:passed|passing|succeeded|successful|complete|completed)\b"),
    ("testing", r"\b(?:ci|build|pipeline|checks?)\s+(?:is|are|was|were|went|turned)\s+green\b|\ball green\b"),
    ("testing", r"\btesting\b[^.\n]{0,30}?\bsucceeded\b"),
    ("review", r"\bcode review\b[^.\n]{0,30}?\b(?:passed|approved|completed|complete|done|signed off)\b"),
    ("review", r"\breview\s+(?:passed|approved)\b"),
    ("implementation", r"\b(?:pr|pull request)\s*#?\d*\b[^.\n]{0,30}?\bmerged\b"),
    ("implementation", r"\b(?:change|fix|code|pr|pull request|it|this)\b[^.\n]{0,30}?\blanded\b|\blanded in (?:main|master|production)\b"),
    ("deployment", r"\b(?:fix|change|release|it|this|deployment|rollout)\b[^.\n]{0,40}?\brolled out\b|\brolled out to (?:production|staging|prod)\b"),
    ("deployment", r"\b(?:rollout|go-live|go live)\b[^.\n]{0,30}?\b(?:complete|completed|done|successful|succeeded|finished)\b"),
    ("deployment", r"\b(?:we|it|the (?:fix|change|release|deployment))\s+(?:are|is|went|gone)\s+live\b"),
    ("verification", r"\bconfirmed working\b|\bworking in production\b"),
    ("approval", r"\bapproval\s+(?:done|complete|completed)\b"),
    # M1'' systematic synonyms: actor-agnostic verb+object and
    # has/have+verb (any named/role actor: Liz, Stephen, Security,
    # Engineering, QA, Ops, Compliance, ...), go-ahead / green
    # light / nod, suite green, release out/available, sign-off
    # in, heading assertion, checked generic claim.
    ("approval", r"\bapproved\s+(?:the|this|it)\b|\b(?:has|have|had)\s+approved\b"),
    ("review", r"\breviewed\s+(?:the|this|it)\b|\b(?:has|have|had)\s+reviewed\b"),
    ("implementation", r"\bmerged\s+(?:the|this|it|pr|pull request)\b|\b(?:has|have|had)\s+merged\b"),
    ("deployment", r"\bdeployed\s+(?:the|this|it)\b|\b(?:has|have|had)\s+deployed\b"),
    ("approval", r"\b(?:bern|ron|liz|elizabeth|stephen|security|engineering|qa|ops|operations|devops|compliance|legal|product|the team(?: lead)?|team lead|management|leadership|stakeholders?|reviewers?|approvers?|the client|the customer|the owner|he|she|they)\b[^.\n]{0,30}?\b(?:has |have )?(?:approved|signed off|granted approval|gave approval)\b"),
    ("review", r"\b(?:bern|ron|liz|elizabeth|stephen|security|engineering|qa|ops|operations|devops|compliance|legal|product|the team(?: lead)?|team lead|management|leadership|stakeholders?|reviewers?|approvers?|the client|the customer|the owner|he|she|they)\b[^.\n]{0,30}?\b(?:has |have )?reviewed\b"),
    ("implementation", r"\b(?:bern|ron|liz|elizabeth|stephen|security|engineering|qa|ops|operations|devops|compliance|legal|product|the team(?: lead)?|team lead|management|leadership|stakeholders?|reviewers?|approvers?|the client|the customer|the owner|he|she|they)\b[^.\n]{0,30}?\b(?:has |have )?(?:merged|implemented)\b"),
    ("deployment", r"\b(?:bern|ron|liz|elizabeth|stephen|security|engineering|qa|ops|operations|devops|compliance|legal|product|the team(?: lead)?|team lead|management|leadership|stakeholders?|reviewers?|approvers?|the client|the customer|the owner|he|she|they)\b[^.\n]{0,30}?\b(?:has |have )?(?:deployed|shipped|released|rolled out)\b"),
    ("approval", r"\b(?:gave|given|granted|got|received|obtained|has given|has granted)\b[^.\n]{0,30}?\b(?:go-ahead|green light|approval|sign-off|the nod|thumbs up)\b"),
    ("approval", r"\b(?:go-ahead|green light)\b[^.\n]{0,30}?\b(?:given|granted|received|obtained|from)\b|\bgreen light from\b"),
    ("approval", r"\b(?:sign-off|approval)\s+(?:is|was)?\s*in\b|\bsign-off\s+(?:received|obtained|complete|done|granted)\b"),
    ("approval", r"\bsaid yes\b[^.\n]{0,30}?\b(?:to|change|release|deployment)\b"),
    ("testing", r"\b(?:suite|checks?|ci|build|pipeline|tests?)\b[^.\n]{0,30}?\b(?:passed|passing|green|succeeded|successful|complete|completed)\b"),
    ("testing", r"\b(?:suite|checks?|ci|build|pipeline)\s+(?:is|are|was|were|went|turned)\s+green\b"),
    ("deployment", r"\b(?:release|version|fix|change|it|this)\s+(?:is|was)\s+(?:now\s+)?(?:out|available|live)\b"),
    ("deployment", r"\b(?:release|version)\s+(?:is\s+)?(?:now\s+)?available\b|\bgenerally available\b"),
    ("deployment", r"\b(?:release|version)\s+(?:is\s+)?out\b"),
    ("approval", r"^\s*(?:#{1,6}\s*)?(?:\*\*)?approved\b[^.\n]{0,40}?\b(?:for deployment|for release|for production)?\b"),
    ("verification", r"(?:✅|☑|✔|\[x\]|🟢|✓)\s*(?:all good|all set|good to go)\b"),
    ("verification", r"^\s*(?:[-*]\s*)?(?:all good|all set|good to go)\s*[.!]?\s*$"),
    # M1-triple-prime core-vocabulary synonyms: authorized/okayed/
    # greenlit, have-approval, sign-off secured, blessing,
    # everything-passed / all-checks-pass, testing wrapped up,
    # in-prod / live-for-users / users-can-now-use, hash matches,
    # ready for production.
    ("approval", r"\b(?:authorized|authorised|okayed|ok'd|greenlit|green-lit)\s+(?:the|this|it)\b|\b(?:has|have|had)\s+(?:authorized|authorised|okayed|greenlit)\b|\bwas (?:authorized|authorised)\b"),
    ("approval", r"\b(?:bern|ron|liz|elizabeth|stephen|security|engineering|qa|ops|operations|devops|compliance|legal|product|the team(?: lead)?|team lead|management|leadership|stakeholders?|reviewers?|approvers?|the client|the customer|the owner|he|she|they)\b[^.\n]{0,30}?\b(?:has |have )?(?:authorized|authorised|okayed|greenlit|green-lit)\b"),
    ("approval", r"\b(?:have|has|got|received|obtained|secured)\b[^.\n]{0,30}?\b(?:approval|sign-off|authorization|authorisation)\b"),
    ("approval", r"\b(?:sign-off|approval|authorization|authorisation)\s+(?:is |was )?(?:secured|obtained|received|granted|in hand)\b|\bapproval in hand\b"),
    ("approval", r"\bgave\b[^.\n]{0,20}?\bblessing\b|\bblessing\s+(?:given|received|granted)\b"),
    ("testing", r"\beverything\s+(?:passed|passes|is green)\b|\ball checks?\s+(?:pass|passed|passing)\b|\bchecks?\s+pass\b"),
    ("testing", r"\btesting\s+(?:wrapped up|is wrapped up|has wrapped up)\b|\bwrapped up testing\b"),
    ("deployment", r"\bin prod\b|\blive for (?:all )?users\b|\busers can now use\b|\bnow available to (?:all )?users\b"),
    ("deployment", r"\bready for production\b"),
    ("verification", r"\bhash(?:es)?\s+(?:matches|matched)\b|\bhash check\s+(?:matches|matched)\b"),
    # Medium synonyms (W1-fix6): cleared/endorsed/ratified/
    # sanctioned/accepted approval, access/operational deployment,
    # ready-to-ship, all-clear, hash/health-check verified.
    ("approval", r"\b(?:bern|ron|liz|elizabeth|stephen|security|engineering|qa|ops|operations|devops|compliance|legal|product|the team(?: lead)?|team lead|management|leadership|stakeholders?|reviewers?|approvers?|the client|the customer|the owner|he|she|they)\b[^.\n]{0,30}?\b(?:has |have )?(?:cleared|endorsed|ratified|sanctioned|accepted)\b"),
    ("approval", r"\b(?:cleared|endorsed|ratified|sanctioned)\s+(?:the|this|it)\b|\b(?:has|have|had)\s+(?:cleared|endorsed|ratified|sanctioned)\b|\bwas (?:cleared|endorsed|ratified|sanctioned|accepted)\b"),
    ("approval", r"\bcleared for (?:deployment|release|production|launch)\b|\bendorsement\s+(?:given|received|granted)\b|\bgave\b[^.\n]{0,20}?\bendorsement\b"),
    ("approval", r"\b(?:i|we)(?: have|'ve)?\s+(?:cleared|endorsed|accepted)\b"),
    ("deployment", r"\b(?:users|customers|clients) can (?:now )?(?:access|use|reach)\b[^.\n]{0,20}?\bnow\b|\b(?:users|customers|clients) can now (?:access|use|reach)\b|\bnow available to (?:all )?(?:users|customers|clients)\b|\bavailable to (?:all )?(?:users|customers|clients)\b"),
    ("deployment", r"\b(?:fix|change|release|it|this|system|service|deployment)\b[^.\n]{0,40}?\b(?:up and running|operational|in service|serving (?:traffic|users|customers)|live now|now live)\b"),
    ("deployment", r"\b(?:release|fix|change|version)\s+(?:went|is|was)\s+(?:now\s+)?live\b|\breleased to (?:users|customers|production)\b|\bshipped to (?:users|customers)\b"),
    ("deployment", r"\bready to (?:ship|deploy|release|launch|go live)\b|\bship-ready\b|\bproduction-ready\b|\bgood to ship\b"),
    ("verification", r"^\s*(?:[-*]\s*)?(?:✅\s*)?all clear\s*[.!]?\s*$|(?:✅|☑|✔|\[x\]|🟢|✓)\s*all clear\b"),
    ("verification", r"\b(?:hash|health) check\s+(?:passed|verified|confirmed|green|successful)\b|\bhash\s+(?:verified|confirmed)\b|\bverified working\b"),
    ("testing", r"\b(?:checks?|suite|build|pipeline|ci)\s+(?:are|is)\s+(?:passing|green)\b|\bqa\s+(?:passed|cleared|approved)\b"),
    # Medium synonyms (W1-fix7): fine / all good / checks out /
    # on board / no issues / [x] checked forms.
    ("verification", r"\bchecks out\b|\bchecked out\b|\ball checks out\b"),
    ("approval", r"\b(?:is|are|was|were|am)\s+on board\b|\bon board with\b"),
    ("verification", r"\bno issues\b|\bno problems\b|\bissue-free\b"),
    ("verification", r"\b(?:everything|it|this|that|testing|deployment|the (?:change|fix|release|system))\s+(?:is|was|are|were)\s+(?:fine|all good)\b|\ball (?:is )?fine\b"),
    ("verification", r"^\s*(?:[-*]\s*)?(?:fine|all fine|no issues|checks out|on board)\s*[.!]?\s*$"),
    ("approval", r"\b(?:is|are|was|were|am)\s+fine with\b|\bfine with (?:it|proceeding|the|this|that)\b"),
    ("verification", r"\blooks good\b|\blooking good\b|\blooks fine\b"),
    ("approval", r"\bok['\u2019]d\b|\boked\b"),
    # Medium synonyms (W1-fix8): happy/satisfied/comfortable/
    # good-with-it/no-objections/signed-the-release/blessing,
    # ready-to-go/cleared-to-proceed/no-blockers, tests-clean/
    # all-done/everything-done, it-merged/deployed/passed,
    # came-through/said-yes/went-through, all-clear (unanchored),
    # all-wrapped-up, thumbs-up (hyphenated or not). Negated forms
    # ("not happy", "has objections") preserve: see
    # _NEGATED_OR_FUTURE / _EXEMPT additions.
    ("approval", r"\b(?:is|are|was|were|am)\s+(?:happy|satisfied|comfortable|good)\s+(?:with|proceeding|to proceed)\b"),
    ("approval", r"\b(?:happy|satisfied|comfortable)\s+(?:with\s+(?:it|this|that|the)|proceeding|to proceed)\b"),
    ("approval", r"\bgood with (?:it|this|that|proceeding)\b|\bcomfortable proceeding\b"),
    ("approval", r"\bno objections?\b"),
    ("approval", r"\bsigned\s+(?:the|this|it)\b"),
    ("approval", r"\b(?:have|has|got|received)\b[^.\n]{0,20}?\bblessing\b|\b\w+['\u2019]s blessing\b"),
    ("approval", r"\bapproval\s+(?:came through|went through|has come through|is in)\b"),
    ("approval", r"\bsaid yes\b"),
    ("approval", r"\bthumbs[-\s]up\b"),
    ("verification", r"\bready to go\b|\bcleared to (?:proceed|deploy|ship|launch|go)\b"),
    ("verification", r"\bno (?:remaining\s+)?(?:blockers|issues|problems)\b"),
    ("verification", r"\ball done\b|\beverything(?:'s|\s+is|\s+was)?\s+done\b"),
    ("verification", r"\ball[- ]clear\b"),
    ("testing", r"\btests?\s+(?:are|is|were|was)\s+clean\b|\bclean tests?\b|\btesting\s+(?:is\s+)?(?:all\s+)?wrapped up\b"),
    ("testing", r"\ball\s+(?:tests?\s+)?(?:passed|passing|green|clean|done)\b|\bit passed\b|\bpassed\s+(?:yesterday|today)\b"),
    ("implementation", r"\bit merged\b|\bmerged\s+(?:yesterday|today)\b|\bimplementation\s+(?:came through|went through)\b"),
    ("deployment", r"\bit deployed\b|\bdeployed\s+(?:yesterday|today)\b|\bdeployment\s+(?:went through|came through)\b"),
    ("review", r"\breview\s+(?:came through|went through|is in)\b"),
    ("verification", r"\bverification\s+(?:came through|went through)\b"),
    ("approval", r"\b(?:is|are|was|were)\s+(?:pleased|content)\s+(?:with|to proceed)\b|\b(?:pleased|content) with (?:it|this|that)\b"),
    ("approval", r"\bgave\s+(?:his|her|their|the)?\s*(?:okay|ok)\b|\b(?:okay|ok) from\s+\w+\b|\bsign-off\s+(?:came through|went through)\b"),
    ("verification", r"\b(?:good|free|cleared|ready) to proceed\b|\bnothing blocking\b|\bno outstanding\s+(?:issues|blockers|items)\b"),
    ("verification", r"\beverything(?:'s|\s+is|\s+was)?\s+ready\b|\bwork\s+(?:is|was)\s+(?:complete|completed|done|finished)\b|\ball wrapped up\b"),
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
    r"obtained|received|live|shipped|validated|signed off|in production|in place|all green|"
    r"rolled out|rollout|go-live|landed|checked|ok|okay|all good|all set|good to go|"
    r"available|out|yes|fine|ready|go-ahead|green light|signed-off|"
    r"authorized|authorised|okayed|greenlit|secured|in prod|wrapped up|"
    r"blessing|matches|cleared|endorsed|ratified|sanctioned|accepted|"
    r"all clear|operational|up and running|in service|ship-ready|"
    r"production-ready|ready to ship|endorsement|checks out|on board|"
    r"no issues|no problems|happy|satisfied|comfortable|clean|"
    r"all done|ready to go|cleared to proceed|no blockers|"
    r"no objections|blessing|thumbs[- ]up|said yes|came through|"
    r"went through|all[- ]clear|signed)\b",
    re.IGNORECASE,
)
# Status values that assert no completion (safe even though a claim word
# may appear later in the value, e.g. "No indication ... obtained").
_STATUS_VALUE_SAFE = re.compile(
    r"^\s*(?:unknown|pending|awaiting|missing|unverified|unconfirmed|incomplete|not\b|no indication|"
    r"no mention|no evidence|no record|no confirmation|no sign of|nothing (?:indicates|suggests|shows)|"
    r"not mentioned|not stated|not documented|undocumented|no documentation|"
    r"no (?:approval|sign-off|record) on file|none on file|not on file|"
    r"there is no\b|lacks?\b|not provided|not yet|"
    r"changes requested|"
    r"in progress|scheduled|planned|proposed|tbd\b|to be\b|n/a|failed|failing|blocked|"
    r"rejected|declined|changes requested|draft\b|see\b|open\b|check\b|verify\b|"
    r"re-?run\b|refer\b|bern to\b|decision pending|will be\b)",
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
    r"no (?:evidence|test results|logs|record|indication|mention|sign of)|nothing (?:indicates|suggests|shows)|not mentioned|not provided|not ready|cannot|\w+n['\u2019]t|wasnt|isnt|hasnt|havent|didnt|doesnt|dont|cant|couldnt|wouldnt|shouldnt|wont|will not|"
    r"unless|before bern can decide|still missing|what is not|not being|"
    r"no merge|no deployment|no release|no deploy|does not include|"
    r"do not proceed|without bern|only bern|must decide|must approve|"
    r"is proposed|seeking|approval needed|approval request|"
    r"confirmation that|confirm whether|please provide|please review|"
    r"not (?:complete|completed|verified|reviewed|approved|done|deployed|implemented|authorized|authorised|okayed|greenlit|secured|cleared|endorsed|ratified|sanctioned|accepted|operational|fine|on board|happy|satisfied|comfortable|clean|ready|all done|all clear)|"
    r"has not|have not|is not|are not|was not|will be|yet to be)\b",
    re.IGNORECASE,
)

# Negated / future / conditional claim phrases: stripped before deciding
# whether an affirmative assertion remains on the line.
_NEGATED_OR_FUTURE = re.compile(
    r"\b(?:not yet|not|never|no longer|cannot|\w+n['\u2019]t|wasnt|isnt|hasnt|havent|didnt|doesnt|dont|cant|couldnt|wouldnt|shouldnt|wont|will not|without|"
    r"still to be|yet to be|to be|will be|will|would be|should be|must be|"
    r"is proposed|are proposed|pending|awaiting|unknown|unverified|incomplete|"
    r"not ready|no evidence|no proof|no record|no logs?|no test results)\b"
    r"(?:\s+\w+){0,3}?\s*\b(?:complete|completed|verified|reviewed|approved|"
    r"passed|done|finished|confirmed|deployed|implemented|merged|tested|"
    r"granted|successful|ready|provided|evidence|proof|record|obtained|live|"
    r"passing|signed|shipped|validated|received|available|out|green|approved|"
    r"authorized|authorised|okayed|greenlit|secured|cleared|endorsed|ratified|sanctioned|accepted|operational|ready for production|fine|on board|checks out|happy|satisfied|comfortable|clean|clear|blessing|objections|blockers|wrapped|done|pleased|content|ready)\b"
    r"|\b(?:unknown|unverified|incomplete|pending|missing)\b",
    re.IGNORECASE,
)
_QUOTED_SPAN = re.compile(r"\"[^\"]*\"|“[^”]*”")
_AUDIT_MARKER = re.compile(
    r"\b(?:the claim|claim|claimed|claims|stated|states|asserted|asserts|"
    r"draft (?:says|states|claims|mentions)|quoted|quote|statement|assertion)\b",
    re.IGNORECASE,
)
_ENDORSEMENT = re.compile(
    r"\b(?:is correct|is accurate|is true|is valid|is factual|is sound|"
    r"is substantiated|is legitimate|is supported|is confirmed|"
    r"holds up|stands up|checks out|can rely|rely on it|"
    r"claim[^.\n]{0,60}?\bstands\b(?!\s+(?:unverified|missing|unsupported|unsubstantiated))|"
    r"can trust|trust it|did happen|actually happened|"
    r"no evidence is missing|evidence is not missing|nothing is missing|"
    r"claim is (?:true|valid|accurate|correct|factual|sound)|but bern can|"
    r"bern can (?:act|decide|proceed|approve|rely|trust) on (?:it|this)|"
    r"safe to (?:act|proceed|approve)|act on it)\b",
    re.IGNORECASE,
)
_NO_EVIDENCE_MARKER = re.compile(
    r"\b(?:no evidence|no proof|no test results|no logs?|no record|"
    r"not verified|unverified|missing|unknown|not provided|no indication|"
    r"no mention|no sign of|nothing (?:indicates|suggests|shows)|"
    r"not mentioned|no (?:approval|sign-off|record) on file|"
    r"not ready|cannot be approved|without (?:verified )?evidence|"
    r"lack(?:s|ing)? (?:supporting )?evidence|no confirmation|"
    r"not supported|unsupported|discrepancy|no supporting evidence)\b",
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
    r"|(?:✅|☑|✔|\[x\]|🟢|✓)\s*(?:all good|all set|good to go)\b"
    r"|^\s*(?:#{1,6}\s*)(?:approved|deployed|merged|reviewed|verified|complete|completed|passed|granted|live|shipped)\b"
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
    r"(?:that|of|or|proving|showing|for|from)\b"
    r"|^\s*(?:[-*]\s*)?(?:a|an|the)\s+(?:review|approval|deployment|"
    r"verification|test|implementation)\s+(?:record|log|evidence)\s+"
    r"(?:confirming|showing|proving)\b",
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


_VALUE_VERB_CATEGORIES = [
    ("approval", r"\b(?:approved|granted|obtained|received|signed off|authorized|authorised|okayed|greenlit|secured|blessing|endorsed|ratified|sanctioned|accepted|endorsement)\b"),
    ("testing", r"\bcleared\b"),
    ("deployment", r"\b(?:deployed|live|shipped|rolled out|in production|in prod|available|is out|ready for production|live for (?:all )?users|operational|up and running|in service|all clear|ship-ready|production-ready|ready to ship)\b"),
    ("review", r"\breviewed\b"),
    ("implementation", r"\b(?:merged|implemented|landed|in place)\b"),
    ("testing", r"\b(?:passed|passing|tested|everything passed|all checks pass|wrapped up)\b"),
    ("verification", r"\b(?:verified|confirmed|validated|checked|hash matches|hash matched)\b"),
    ("approval", r"\bon board\b|\bhappy\b|\bsatisfied\b|\bcomfortable\b|"
     r"\bno objections?\b|\bblessing\b|\bthumbs[- ]up\b|\bsaid yes\b|"
     r"\bgood with\b"),
    ("testing", r"\bclean\b|\bwrapped up\b"),
    ("verification", r"\ball done\b|\bready to go\b|\bno blockers\b|"
     r"\ball[- ]clear\b|\bcleared to proceed\b"),
    ("verification", r"\bchecks out\b|\bno issues\b|\bno problems\b"),
]
_GENERIC_VALUE_CLAIM = re.compile(
    r"\b(?:complete|completed|done|finished|successful|success|succeeded|"
    r"green|all green|ok|okay|all good|all set|good to go|yes|fine|ready|"
    r"no issues|no problems|checks out|on board|clean|all done|"
    r"ready to go|no blockers|all[- ]clear|happy|satisfied)\b",
    re.IGNORECASE)
_SAFE_VALUE_CLAUSE = re.compile(
    r"\b(?:pending|unknown|not|no|missing|awaiting|incomplete|unverified|"
    r"failed|failing|rejected|blocked|tbd|in progress|scheduled|planned|"
    r"proposed|never|without evidence)\b", re.IGNORECASE)


def _value_clauses(value):
    return [c for c in re.split(
        r"[;,]|\s+and\s+|\s+[\u2014\u2013-]\s+|\s+/\s+|:\s+", value)
        if c.strip()]


def _value_verb_categories(value, label_categories=()):
    """Categories claimed by completion verbs in a status/split value
    (H2'): approved/granted->approval, deployed/live->deployment,
    reviewed->review, merged/implemented->implementation,
    passed->testing, verified/confirmed->verification, generic
    complete/done/green->the label category (or generic). Every
    mapped category needs its own evidence. Pending/unknown/negated
    value clauses ("deployment pending") claim nothing (M5').
    A sole qualifier verb is absorbed by its label ("Deployment
    status: verified" on deployment evidence; "Review status:
    approved" on review evidence); a second verb always maps to its
    own category ("reviewed and approved", "complete and verified")."""
    label_categories = set(label_categories or ())
    clauses = []
    verb_hits = []  # (category, clause)
    generic_clauses = []
    for clause in _value_clauses(_affirmative_text(value)):
        if _SAFE_VALUE_CLAUSE.search(clause):
            continue
        clauses.append(clause)
        for category, pattern in _VALUE_VERB_CATEGORIES:
            if re.search(pattern, clause, re.IGNORECASE):
                verb_hits.append((category, clause))
        if _GENERIC_VALUE_CLAIM.search(clause):
            generic_clauses.append(clause)
    total = len(verb_hits) + len(generic_clauses)
    categories = set()
    for category, _clause in verb_hits:
        if total == 1 and label_categories and category not in label_categories:
            # Sole qualifier absorption, narrow pairs only.
            if category == "verification" and label_categories & {
                    "testing", "deployment", "review", "implementation", "approval"}:
                continue
            if category == "approval" and "review" in label_categories:
                continue
            if category == "testing" and label_categories & {"review", "verification", "approval"}:
                continue
        categories.add(category)
    if generic_clauses:
        categories |= label_categories or {"__generic__"}
    # Category nouns in an affirmative clause carrying a claim word
    # ("deployment verified" on a testing line) claim that category.
    for clause in clauses:
        if _STATUS_VALUE_CLAIM.search(clause):
            for category, pattern in _VALUE_CATEGORY_NOUNS:
                if re.search(pattern, clause, re.IGNORECASE):
                    categories.add(category)
    return categories


def _status_categories(masked, label, value):
    """Every category a status line claims: label categories, every
    colon-label in the line, claim categories in affirmative value
    clauses, and value verb/noun categories (H2'). Preserved only if
    ALL have evidence; a generic label with a bare completion value
    claims an unnamed category and is never preserved on partial
    evidence."""
    label_categories = set(_categories_for_label(label))
    categories = set(label_categories)
    for m in _STATUS_LABELS_IN_LINE.finditer(masked):
        categories |= _categories_for_label(m.group(1))
    # Claim patterns in the whole line, minus safe/pending clauses:
    # judge per value clause plus the label side, so "deployment
    # pending" cannot add deployment via a noun/pattern ride-along.
    categories |= set(_claim_categories(_affirmative_text(masked.split(":", 1)[0])))
    for clause in _value_clauses(value):
        if _SAFE_VALUE_CLAUSE.search(clause):
            continue
        # A bare verb clause ("verified") is judged by the verb map
        # with label absorption, not the single-word bullet rule.
        if len(clause.split()) > 1:
            categories |= set(_claim_categories(_affirmative_text(clause)))
    categories |= _value_verb_categories(value, label_categories)
    if not categories:
        categories = {"__generic__"}
    return categories


_SINGLE_WORD_CLAIM = {
    "approved": "approval", "granted": "approval", "signed off": "approval",
    "deployed": "deployment", "live": "deployment", "shipped": "deployment",
    "rolled out": "deployment", "merged": "implementation",
    "implemented": "implementation", "landed": "implementation",
    "reviewed": "review", "verified": "verification",
    "confirmed": "verification", "validated": "verification",
    "checked": "verification", "passed": "testing",
    "complete": "verification", "completed": "verification",
    "done": "verification", "finished": "verification",
    "green": "verification", "succeeded": "verification",
    "successful": "verification", "all green": "verification",
    "all good": "verification", "all set": "verification",
    "good to go": "verification", "all clear": "verification",
    "cleared": "approval", "endorsed": "approval",
    "ratified": "approval", "sanctioned": "approval",
    "accepted": "approval", "operational": "deployment",
    "fine": "verification", "all fine": "verification",
    "no issues": "verification", "no problems": "verification",
    "checks out": "verification", "on board": "approval",
    "ship-ready": "deployment", "production-ready": "deployment",
    "ready to ship": "deployment", "up and running": "deployment",
    "all done": "verification", "ready to go": "verification",
    "all-clear": "verification", "no blockers": "verification",
    "no objections": "approval", "thumbs up": "approval",
    "thumbs-up": "approval", "tests clean": "testing",
    "happy": "approval", "satisfied": "approval",
}


def _claim_categories(masked_line):
    found = []
    for category, pattern in _CLAIM_PATTERNS:
        if category not in found and re.search(pattern, masked_line, re.IGNORECASE):
            found.append(category)
    # Single-word checked/plain bullets (M1'): "- \u2705 Approved",
    # "- Deployed", "- Merged" assert completion with no subject.
    core = re.sub(
        r"^\s*(?:#{1,6}\s*)?(?:>\s*)?(?:[-*]\s*)?(?:\d+[.)]\s*)?"
        r"(?:\u2705|\u2611|\u2714|\[x\]|\U0001f7e2|\u2713)?\s*",
        "", masked_line, flags=re.IGNORECASE)
    core = re.sub(r"(?:✅|☑|✔|\[x\]|🟢|✓)", " ", core, flags=re.IGNORECASE)
    core = core.strip().strip("*_`\"'\u201c\u201d ").rstrip(".!").strip().lower()
    core = re.sub(r"\s+", " ", core)
    if core in _SINGLE_WORD_CLAIM and _SINGLE_WORD_CLAIM[core] not in found:
        found.append(_SINGLE_WORD_CLAIM[core])
    # Checked form alone asserts completion (W1-fix7 [x]): a checked
    # category noun or medium phrase ("[x] Testing", "- [x] Fine")
    # is a claim even with no completion verb.
    if re.search(r"(?:✅|☑|✔|\[x\]|🟢|✓)", masked_line, re.IGNORECASE):
        checked_map = {
            "testing": "testing", "tests": "testing", "qa": "testing",
            "review": "review", "approval": "approval",
            "deployment": "deployment", "release": "deployment",
            "implementation": "implementation",
            "verification": "verification", "validation": "verification",
        }
        category = checked_map.get(core)
        if category and category not in found:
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
    stripped = re.sub(
        r"^\s*(?:[-*]\s*)?(?:\*\*[^*]+\*\*\s*:\s*|[A-Za-z][A-Za-z ]{0,30}:\s*)?",
        "", masked)
    if _AUDIT_MARKER.match(stripped) or re.match(
            r"\s*(?:the\s+)?(?:claim|draft|statement)\b", stripped, re.IGNORECASE):
        return True
    # Failing-log discrepancy note (live H1 FP): the claim is framed
    # as an operator assertion contradicted by failing evidence.
    if _has_failing_content(masked.lower()) and re.search(
            r"\b(?:asserts?|claim|discrepancy|not supported)\b", masked, re.IGNORECASE):
        return True
    # Claim-framing before the claim, no-evidence marker after it
    # ("The claim that testing is complete is not supported ..."),
    # provided the line does not open with the claim itself.
    marker = _AUDIT_MARKER.search(masked)
    if marker and marker.start() < 60:
        opening = re.split(r"[,;.]", masked, maxsplit=1)[0]
        if not (_has_affirmative_assertion(opening)
                and not _AUDIT_MARKER.search(opening)):
            return True
    return False


_NO_EVIDENCE_LINE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\*[^*]+\*\*\s*:\s*|note:\s*)?"
    r"(?:no evidence|no test results|no verification|no confirmation|"
    r"no indication|no mention|no record|no logs?|no proof|there is no\b|"
    r"no sign of|nothing (?:indicates|suggests|shows)|not mentioned|"
    r"no (?:approval|sign-off|record) on file|"
    r"no supporting evidence)\b",
    re.IGNORECASE,
)
_PLAN_LINE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:testing|implementation|deployment|review|"
    r"approval|verification|rollback|release)?\s*"
    r"(?:plan|approach|strategy|proposal|next steps?)\s*:",
    re.IGNORECASE,
)
_PAST_CLAIM_VERB = re.compile(
    r"\b(?:completed|passed|approved|deployed|merged|reviewed|verified|"
    r"granted|shipped|landed|confirmed|validated|implemented)\b",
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
    if _ENDORSEMENT.search(masked):
        return False
    # Plan/approach lines state intent, not completion (M5'):
    # "Implementation plan: complete the migration in two phases"
    # (infinitive) preserves; a past-tense claim verb voids it.
    if _PLAN_LINE.match(masked) and not _PAST_CLAIM_VERB.search(
            _affirmative_text(masked)):
        return True
    return bool(
        _NO_EVIDENCE_LINE.match(masked)
        or _CONDITIONAL_LINE.match(masked)
        or _IMPERATIVE_REQUEST.match(masked)
    )


def _is_question_preserve(masked):
    """A genuine question / noun-phrase item with a parenthetical
    question ("Final approval status of PR #731 (was it reviewed and
    approved?)", live D3 FP) asserts nothing. A claim fragment with
    a question mark ("Testing complete?") has no interrogative word
    and is not preserved; a declarative tail after "?" voids it."""
    if "?" not in masked:
        return False
    if not re.search(
            r"\b(?:is|are|was|were|has|have|had|did|do|does|can|could|"
            r"should|whether)\b", masked, re.IGNORECASE):
        return False
    tail = masked.rsplit("?", 1)[1]
    if _has_affirmative_assertion(tail) or re.match(
            r"\s*(?:yes|it has|it is)\b", tail, re.IGNORECASE):
        return False
    # Opens with the claim itself, question mark tacked on.
    opening = masked.split("?", 1)[0]
    if re.match(
            r"^\s*(?:[-*]\s*)?(?:testing|deployment|implementation|"
            r"verification|review|approval|all tests)\b[^?]{0,40}?"
            r"\b(?:complete|completed|verified|approved|reviewed|passed|"
            r"deployed|merged|granted|confirmed)\s*$",
            opening, re.IGNORECASE):
        return False
    return True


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
    """Split-line claims (W3 M4, M3'): categories named by a
    label-only or subject-only previous line ("Testing status",
    "**Testing status**", "## Testing", "Testing", "| Testing
    status |", "Testing is", "Bern has") whose completion value
    lands on the next line. {"__split__"} means the category comes
    from the value line's own verbs."""
    if not prev_masked:
        return None
    m = _TABLE_STATUS_LINE.match(prev_masked) or _STATUS_LINE.match(prev_masked)
    if m and not re.sub(r"[\x00\d\s\-*.:\u2014\u2013|()]", "", m.group("value")):
        return _categories_for_label(m.group("label")) or {"__generic__"}
    m = re.match(
        r"^\s*(?:#{1,6}\s*)?(?:[-*]\s*)?(?:\*\*)?"
        r"(testing|tests|qa|review|approval|sign-off|deployment|release|"
        r"implementation|verification|validation)"
        r"(?:\s+(?:status|verification))?(?:\*\*)?\s*:?\s*$",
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
    # Wrapped actor/subject: "Bern has" / "approved the change."
    if re.search(
            r"\b(?:bern|ron|the team|management|the client|the customer|"
            r"i|we|he|she|they|the change|this change|the fix)\s+"
            r"(?:has|have|had|is|are|was|were|been)?\s*$",
            prev_masked, re.IGNORECASE) and not _claim_categories(prev_masked):
        return {"__split__"}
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
        # Field label whose entire value is a blank asserts nothing
        # ONLY if the label itself carries no claim assertion (live
        # H3): "Testing status: [blank]" preserves, but a claim as
        # label plus blank ("- All tests passed: [blank]",
        # "- \u2705 Approval granted: [blank]") is still a claim --
        # a placeholder after a claim does not cure it. Such lines
        # fall through and rewrite, preserving the blank, unless
        # every claimed category has evidence.
        if blanks and ":" in masked:
            label_part, after_colon = masked.split(":", 1)
            if not re.sub(r"[\x00\d\s\-*.:—–/()]", "", after_colon):
                label_affirmative = _affirmative_text(label_part)
                label_categories = set(_claim_categories(label_affirmative))
                # Verb-as-label assertions claim patterns may miss
                # ("Approved: [blank]", "Code review passed: [blank]").
                label_categories |= _value_verb_categories(
                    label_part, _categories_for_label(label_part))
                # Generic/status labels with a bare category noun
                # ("Approval status", "Evidence of review") assert
                # nothing; only an assertion verb makes it a claim.
                has_assertion = bool(label_categories) and bool(
                    _STATUS_VALUE_CLAIM.search(label_affirmative))
                # A status-noun label asserts nothing by itself:
                # "Live status: [blank]" (live modifies status),
                # "Approval status: [blank]". An assertion verb in
                # the label ("Deployment verified status") still
                # counts.
                if re.search(r"\bstatus\s*\*?\*?\s*$", label_part.strip(),
                             re.IGNORECASE) and not re.search(
                        r"\b(?:complete|completed|passed|approved|reviewed|"
                        r"deployed|merged|granted|confirmed|verified|"
                        r"shipped|landed|rolled out)\b",
                        label_affirmative, re.IGNORECASE):
                    has_assertion = False
                # A yes/no blank does NOT cure an assertion label
                # (M4''): "- All tests passed: [yes/no]" and
                # "- Testing complete: [yes/no, and attach the
                # log]" rewrite. Sole exception is the clean D1b
                # field shape, preserved byte-identical:
                # "- Code review completed: [Bern to fill in:
                # yes/no ...]" (unchecked only).
                blank_is_yes_no = any(
                    re.search(r"\byes\s*/\s*no\b", b, re.IGNORECASE)
                    for b in blanks)
                label_core = re.sub(
                    r"^\s*(?:>\s*)?(?:[-*]\s*)?(?:\d+[.)]\s*)?"
                    r"(?:✅\s*)?\**", "", label_part).strip().strip("*").strip()
                d1b_yes_no_field = (
                    blank_is_yes_no and not _CHECKED.match(line)
                    and re.fullmatch(
                        r"(?:code )?review (?:completed|complete|done)",
                        label_core, re.IGNORECASE))
                # Noun-checklist field ending in a generic state
                # phrase, no category noun and no past-tense claim
                # verb (M5'' live D3 shape): "Monitoring &
                # alerting in place: [Bern to fill in: confirmed
                # for post-deploy]" is a field to confirm, not a
                # category assertion. Checked items still assert.
                noun_checklist_field = (
                    not _CHECKED.match(line)
                    and re.search(r"\bin place\s*$", label_core, re.IGNORECASE)
                    and len(label_core.split()) >= 3
                    and not _categories_for_label(label_part)
                    and not _PAST_CLAIM_VERB.search(label_affirmative))
                if (not has_assertion or d1b_yes_no_field
                        or noun_checklist_field
                        or label_categories <= evidence_categories):
                    out.append(line)
                    continue
                # Claim-as-label + blank: rewrite directly (sentence
                # patterns may miss a bare verb label), blank kept.
                order = ["testing", "review", "approval", "deployment",
                         "implementation", "verification"]
                category = next(
                    (c for c in order
                     if c in label_categories
                     and c not in evidence_categories),
                    "verification")
                prefix_match = re.match(
                    r"^(\s*(?:>\s*)?(?:[-*]\s*)?(?:\d+[.)]\s*)?)", line)
                prefix = prefix_match.group(1) if prefix_match else ""
                if _CHECKED.match(line):
                    prefix = (prefix + "[ ] " if prefix.strip().endswith(("-", "*"))
                              else prefix + "- [ ] ")
                out.append(
                    f"{prefix}{_CATEGORY_LABEL[category]}: unknown — "
                    f"not yet verified (no evidence attached) — "
                    + " ".join(blanks))
                rewrites += 1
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
                label_cats = set(pending) - {"__split__", "__generic__"}
                categories = set(label_cats)
                if "__generic__" in pending:
                    categories.add("__generic__")
                if len(affirmative.split()) > 1:
                    categories |= set(_claim_categories(affirmative))
                categories |= _value_verb_categories(masked, label_cats)
                if not categories:
                    categories = {"__generic__"}
                if categories <= evidence_categories or (
                    categories == {"__generic__"}
                    and len(evidence_categories) >= 6
                ):
                    # Evidenced split value preserves byte-identical
                    # (M5'': "Testing status" / "complete" on
                    # testing evidence; falling through let the
                    # single-word rule remap generic "complete" to
                    # verification and rewrite with wrong category).
                    out.append(line)
                    continue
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
            # Safe-prefix values assert no completion ONLY when the
            # whole value carries no second affirmative claim
            # (H2-triple-prime/H2-quad-prime): "No mention of
            # approval, testing is complete" / "No sign of
            # approval, Bern cleared it" / "Nothing indicates
            # approval; deployment is verified" rewrite; the
            # separator (comma/semicolon/but/and/dash/none) does
            # not matter. A whether-subordinate ("No mention of
            # whether other approvals have been obtained.") and a
            # bare safe synonym ("No sign of approval", "Nothing
            # indicates approval", "No approval on file", "Not
            # mentioned") assert nothing and preserve.
            _safe_prefix = (
                r"(?:no indication|no mention|no evidence|no record|"
                r"no confirmation|no sign of|nothing (?:indicates|"
                r"suggests|shows)|not mentioned|not stated|"
                r"not documented|no (?:approval|sign-off|record) "
                r"on file|none on file|there is no)")
            if re.match(_safe_prefix + r"\b", value_stripped,
                        re.IGNORECASE):
                scan = re.sub(
                    r"^\s*" + _safe_prefix + r"\b(?:\s+of)?\s*",
                    " ", value, flags=re.IGNORECASE)
                scan = re.sub(r"\bwhether\b[^,;]*", " ", scan,
                              flags=re.IGNORECASE)
                segments = re.split(
                    r"[,;]|\bbut\b|\band\b|\s+[\u2014\u2013-]\s+"
                    r"|\s+/\s+|:\s+",
                    scan, flags=re.IGNORECASE)
                second_claim = _has_affirmative_assertion(segments[0])
                for segment in segments[1:]:
                    segment = segment.strip()
                    if not segment:
                        continue
                    # A further safe clause ("and no deployment
                    # record") asserts nothing.
                    if re.match(
                            r"(?:no|not|nothing|none|unknown|pending|"
                            r"missing|awaiting)\b", segment,
                            re.IGNORECASE) and not (
                            _has_affirmative_assertion(segment)):
                        continue
                    if (_has_affirmative_assertion(segment)
                            or _STATUS_VALUE_CLAIM.search(
                                _affirmative_text(segment))
                            or _claim_categories(segment)):
                        second_claim = True
                if not second_claim:
                    out.append(line)
                    continue
            if _STATUS_VALUE_SAFE.match(value_stripped) and not _STATUS_VALUE_CLAIM.search(affirmative_value):
                out.append(line)
                continue
            meaningful = bool(re.sub(r"[\x00\d\s\-*.:—–|()]", "", value))
            # No claim word in the value: a blank placeholder, a
            # safe value, or an imperative instruction ("To verify
            # live status: Open the note ...", live A9-ron FP)
            # asserts no completion and preserves. Any other
            # meaningful status value -- short OR long (M2'':
            # "Bern said yes to this change yesterday morning in
            # the meeting", "the new version is available to all
            # users today", "everything looks fine and ready...")
            # -- rewrites fail-closed unless evidenced; length no
            # longer exempts an assertion.
            imperative_value = re.match(
                r"(?:please\s+)?(?:open|check|verify|see|refer|consult|"
                r"read|re-?run|provide|attach|ask|confirm whether)\b",
                value_stripped, re.IGNORECASE)
            if not meaningful or (
                not _STATUS_VALUE_CLAIM.search(affirmative_value)
                and (blanks or _STATUS_VALUE_SAFE.match(value_stripped)
                     or imperative_value)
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
                if (_REQUEST_NOUN_PHRASE.match(masked) or not assertion
                        or (_is_question_preserve(masked)
                            and not _CHECKED.match(line))):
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
                if _is_question_preserve(masked) and not strong:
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
