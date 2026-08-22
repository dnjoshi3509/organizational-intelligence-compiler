"""Deterministic, machine-readable comparison of intent-specific contexts.

This is a comparison *utility* for demonstrating and testing the Phase 4
thesis (same organization + same request + different intent -> materially
different context). It is intentionally not the Presentation Compiler:

- It produces a structured, JSON-serializable comparison, not a rendered
  human artifact (Markdown/HTML).
- It only consumes already-compiled `ContextPackageIR` instances; it does
  not read raw organizational intelligence.
- Formal, presentation-facing "Context Comparison" artifacts remain a
  Presentation Compiler responsibility (later phases) and would be built
  from this same kind of structured data.

`run_id` is excluded from the semantic comparison. It is a deterministic
hash of (source_snapshot_id, request_id, intent) -- see
`compilers/context.py::_run_id` -- so it legitimately (and reproducibly)
differs whenever intent differs. That is expected identity metadata, not a
semantic content difference, and must not be reported as one.
"""

from __future__ import annotations

import json
from typing import Any

from .models import ContextPackageIR, Intent, canonical_data

# Fields that are identity/run metadata rather than compiled semantic
# content. They are reported under `identity`/`run_ids`, never treated as a
# "material" difference between intents.
_NON_SEMANTIC_FIELDS = frozenset({"run_id"})

_FIELD_REASONS: dict[str, str] = {
    "intent": "The compiled intent itself distinguishes the three views.",
    "objective": "Each intent answers a different question (execute/decide/explain), so the compiled objective differs.",
    "payload": (
        "Execute, Decide, and Explain use structurally different payload "
        "schemas shaped for their consumer (delivery agent, approver, "
        "stakeholder), not the same object with a different label."
    ),
    "trace": (
        "Trace entries are tagged with the compiling intent, and each "
        "intent adds provenance for the derived items unique to its "
        "payload (e.g. decision_owner for Decide, benefits for Explain)."
    ),
}


def compare_contexts(contexts: dict[Intent, ContextPackageIR]) -> dict[str, Any]:
    """Compare Execute/Decide/Explain (or any subset of) ContextPackageIR
    outputs compiled from the same organization + request.

    Returns a deterministic, JSON-serializable structure with:

    - identity: source_snapshot_id / request_id, verified common to every
      compared context (proves the contexts share the same origin).
    - run_ids: the (intentionally intent-specific) run_id per intent.
    - common_fields: top-level fields with identical content across every
      compared intent.
    - intent_specific_fields: top-level fields whose content differs by
      intent, per intent.
    - payload_field_status: for each intent, which of its own payload
      fields are populated vs. empty (what is deprioritized within that
      intent's own view).
    - omitted_or_deprioritized: top-level fields that are empty for a given
      intent but non-empty for at least one other compared intent.
    - reasons: a short, deterministic explanation for each differing
      top-level field.
    """
    if len(contexts) < 2:
        raise ValueError("compare_contexts requires at least two intents to compare")

    views = {intent: _comparable_view(context) for intent, context in contexts.items()}
    field_names = sorted({field for view in views.values() for field in view})

    common_fields: dict[str, Any] = {}
    intent_specific: dict[str, dict[str, Any]] = {intent.value: {} for intent in views}
    omitted_or_deprioritized: dict[str, list[str]] = {}
    reasons: dict[str, str] = {}

    for field in field_names:
        values = {intent: view.get(field) for intent, view in views.items()}
        distinct = {_freeze(canonical_data(value)) for value in values.values()}
        if len(distinct) == 1:
            common_fields[field] = next(iter(values.values()))
            continue

        for intent, value in values.items():
            intent_specific[intent.value][field] = value
            if _is_empty(value):
                omitted_or_deprioritized.setdefault(field, []).append(intent.value)

        reasons[field] = _FIELD_REASONS.get(field, _default_reason(field))

    payload_field_status: dict[str, dict[str, str]] = {}
    for intent, context in contexts.items():
        payload_data = context.payload.model_dump(mode="json", exclude_none=True)
        status = {
            field: ("populated" if not _is_empty(value) else "empty")
            for field, value in payload_data.items()
        }
        payload_field_status[intent.value] = status
        for field, state in status.items():
            if field == "intent" or state != "empty":
                continue
            omitted_or_deprioritized.setdefault(f"payload.{field}", []).append(intent.value)

    return {
        "identity": {
            "source_snapshot_id": _single_common_value(views, "source_snapshot_id"),
            "request_id": _single_common_value(views, "request_id"),
        },
        "run_ids": {intent.value: context.run_id for intent, context in contexts.items()},
        "common_fields": common_fields,
        "intent_specific_fields": intent_specific,
        "payload_field_status": payload_field_status,
        "omitted_or_deprioritized": omitted_or_deprioritized,
        "reasons": reasons,
    }


def _comparable_view(context: ContextPackageIR) -> dict[str, Any]:
    data = context.model_dump(mode="json", exclude_none=True)
    for field in _NON_SEMANTIC_FIELDS:
        data.pop(field, None)
    return data


def _single_common_value(views: dict[Intent, dict[str, Any]], field: str) -> Any:
    values = {view.get(field) for view in views.values()}
    if len(values) != 1:
        raise ValueError(
            f"Expected a single common value for '{field}' across compared contexts; found {values}"
        )
    return next(iter(values))


def _freeze(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _is_empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, (list, dict, str)):
        return len(value) == 0
    return False


def _default_reason(field: str) -> str:
    return (
        f"'{field}' is populated differently because Execute, Decide, and "
        "Explain prioritize different information for their intended consumer."
    )
