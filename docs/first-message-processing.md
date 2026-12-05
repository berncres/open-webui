# Chat request first-turn compatibility

The browser may submit a first turn with `user_message` while `messages` is
omitted, `null`, or an empty array. The chat route normalizes only the history
field to an empty array. It keeps `user_message` separate so the normal chat
creation path stores the user turn once and the completion middleware reloads
the persisted conversation before model dispatch. Existing message arrays are
preserved; malformed non-array history is rejected with HTTP 400.

Model records may set `params.disable_follow_up_generation: true` to suppress
automatically generated follow-up suggestions for a model whose suggestions
are not relevant. This policy does not suppress title generation or change
other models. The flag is opt-in and must be qualified in staging before it is
set on the Corporate Brain production model.

Targeted deterministic regression tests:

```sh
python -m pytest -q tests/test_chat_input.py
```

This helper-level suite does not replace the isolated Open WebUI API and real
browser checks. Release acceptance must verify that a first-turn user message
and existing conversation history reach the selected model once, and that the
answer renders through the normal browser/WebSocket path.

## Isolated v0.13.5 staging run

The candidate was overlaid on the immutable upstream v0.13.5 image and served
only on AI02 loopback at port 13007. The pre-existing v0.13.5 staging service
on 13005 remained healthy and untouched. The cloned SQLite database passed
`integrity_check`; it retained the two staging accounts and roles, while
existing auth sessions, OAuth sessions, and API keys were cleared. Its only
configured OpenAI-compatible endpoint was the direct AI01 FP8 endpoint, which
reported `mdl-qwen3-30b-a3b-fp8`. Web search, tool servers, code execution, and
image generation were disabled in the staging container.

An authenticated headless Firefox session used the normal browser interface.
For General chat, the browser sent a first turn with no `messages` array and a
separate `user_message`; the answer “The capital of Canada is Ottawa.” rendered,
and SQLite showed exactly one matching user turn and one assistant response.
The same authenticated browser then continued that saved conversation with a
second turn asking which country had been mentioned. The local model answered
“Canada”; SQLite contained exactly two user turns and two assistant turns for
that conversation. This verifies first-turn creation, saved-history replay, and
normal browser streaming delivery in the isolated path.
For MDL Corporate Brain, the same first-turn shape rendered the answer and the
per-model follow-up policy suppressed the separate follow-up panel. This also
caught and fixed an integration defect: Open WebUI applies model parameters
again at the provider payload boundary, so the internal follow-up policy must
be removed there as well as in the chat-completion route.

The owner independently confirms the normal production browser rendered correct
answers from General Qwen and Corporate Brain. The remaining HTTP 200/null-body
finding is therefore tracked as a request-shape/transport-specific issue and
not as a general production-browser failure. An HTTP API probe without the
browser's Socket.IO session is not a substitute for the authenticated browser
acceptance above.
