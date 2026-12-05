"""Validation helpers for chat completion request bodies."""

from __future__ import annotations

from typing import Any, Mapping

from fastapi import HTTPException


def normalize_chat_messages(form_data: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Normalize the UI's null/omitted history field without duplicating its turn.

    Open WebUI's browser sends the new turn in ``user_message`` and may send
    ``messages`` as null or omit it entirely. The route persists that turn and
    the middleware reloads the saved conversation. This helper deliberately
    does not append ``user_message`` to ``messages``.
    """
    value = form_data.get('messages')
    if value is None:
        return []
    if not isinstance(value, list):
        raise HTTPException(status_code=400, detail='messages must be an array or null')
    if any(not isinstance(message, dict) for message in value):
        raise HTTPException(status_code=400, detail='each messages entry must be an object')
    return value


def apply_model_background_task_policy(
    tasks: dict[str, Any] | None, model_params: Mapping[str, Any] | None
) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    """Consume internal UI policy and return provider-safe model parameters."""
    source_params = dict(model_params or {})
    disable_follow_up = _has_internal_follow_up_policy(source_params)
    task_policy = dict(tasks) if isinstance(tasks, dict) else tasks
    if disable_follow_up and isinstance(task_policy, dict):
        task_policy.pop('follow_up_generation', None)
    return (task_policy or None), strip_internal_model_policy(source_params)


def strip_internal_model_policy(params: Mapping[str, Any] | None) -> dict[str, Any]:
    """Remove gateway-only Open WebUI controls before provider validation."""

    def clean(value):
        if isinstance(value, dict):
            return {k: clean(v) for k, v in value.items() if k != 'disable_follow_up_generation'}
        if isinstance(value, list):
            return [clean(v) for v in value]
        return value

    return clean(dict(params or {}))


def _has_internal_follow_up_policy(value: Any) -> bool:
    if isinstance(value, dict):
        if value.get('disable_follow_up_generation') is True:
            return True
        return any(_has_internal_follow_up_policy(v) for k, v in value.items() if k != 'disable_follow_up_generation')
    if isinstance(value, list):
        return any(_has_internal_follow_up_policy(v) for v in value)
    return False
