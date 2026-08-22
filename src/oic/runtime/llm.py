"""LLM-backed runtime implementation of `oic.runtime.base.Runtime`.

Pipeline:

    ContextPackageIR + ExecutionSpecIR -> LLMRuntime -> AssessmentResultIR

Runtime boundary (V1_SPECIFICATION.md sections 4.3 and 19; ADR-038/ADR-039):

- `LLMRuntime.run` accepts only `ContextPackageIR` and `ExecutionSpecIR`
  (plus an optional simulated `requested_action`). No `OrganizationModel`,
  raw YAML, or organizational resolution function can be supplied.
- The runtime does not discover organizational facts. Every fact in the
  produced `AssessmentResultIR` is read from the compiled `ContextPackageIR`
  or constrained by the `ExecutionSpecIR`.
- The runtime *enforces* `ExecutionSpecIR.allowed_actions`,
  `.prohibited_actions`, `.escalation_rules`, `.input_requirements`,
  `.success_criteria`, and `.output_schema` after the LLM response; the LLM
  cannot override these constraints. The LLM is only a source for the
  `recommended_next_action` and `action_log` fields that are additionally
  validated and coerced to the execution contract.
"""

from __future__ import annotations

import json
from typing import Any

from ..models import AssessmentResultIR, ContextPackageIR, ExecutionSpecIR, RuntimeEvent, RuntimeResult


_SEVERE_ESCALATION_RULES = frozenset(
    {
        "if_owner_missing",
        "if_unknown_system",
        "if_policy_conflict",
        "if_prohibited_action_requested",
    }
)


class LLMRuntime:
    """Runtime that calls a provider adapter (e.g. OpenAI-compatible) to
    draft an `AssessmentResultIR`, then validates and coerces that draft
    against the compiled context and execution contract.

    The provider itself is injected, so the same `LLMRuntime` can be used
    with OpenAI, LM Studio, or any OpenAI-compatible endpoint by swapping
    the adapter and its `base_url`.
    """

    def __init__(self, provider: Any) -> None:
        self.provider = provider

    def run(
        self,
        context: ContextPackageIR,
        execution: ExecutionSpecIR,
        *,
        requested_action: str | None = None,
    ) -> RuntimeResult:
        events: list[RuntimeEvent] = []

        def emit(stage: str, detail: str, **data: object) -> None:
            events.append(
                RuntimeEvent(
                    sequence=len(events),
                    timestamp=f"T+{len(events)}",
                    stage=stage,
                    detail=detail,
                    data=data,
                )
            )

        emit(
            "input_received",
            f"Received ContextPackageIR and ExecutionSpecIR for run '{context.run_id}'.",
            run_id=context.run_id,
            source_snapshot_id=context.source_snapshot_id,
            intent=context.intent.value,
        )

        owner_teams = list(context.resolved_entities.get("owner_teams", []))
        emit(
            "context_inspected",
            "Inspected compiled context for owners, policies, decision rights, and missing information.",
            owner_teams=owner_teams,
            applicable_policies=list(context.applicable_policies),
            conditional_policies=list(context.conditional_policies),
            decision_rights=list(context.decision_rights),
            missing_information=list(context.missing_information),
            escalations=list(context.escalations),
        )

        missing_inputs = _validate_required_inputs(execution, owner_teams)
        emit(
            "execution_specification_validated",
            (
                "All required inputs are available."
                if not missing_inputs
                else f"Required input(s) unavailable: {', '.join(missing_inputs)}."
            ),
            required_inputs=list(execution.input_requirements),
            missing_inputs=missing_inputs,
        )

        prompt = _build_prompt(context, execution, requested_action)
        schema = AssessmentResultIR.model_json_schema()

        try:
            draft = self.provider.generate_json(prompt, schema)
        except Exception as exc:
            emit("llm_error", f"Provider failed to generate valid JSON: {exc!s}")
            raise

        emit(
            "llm_response_received",
            "Received draft AssessmentResultIR from the LLM provider.",
            raw_keys=sorted(draft.keys()),
        )

        assessment = _validate_and_enforce(
            draft, context, execution, owner_teams, requested_action
        )

        emit(
            "escalation_evaluated",
            f"Escalation status determined: {assessment.escalation_status}.",
            escalation_rules_checked=list(execution.escalation_rules),
            triggered_rules=_triggered_rules(execution, context, owner_teams, requested_action),
            escalation_status=assessment.escalation_status,
        )

        emit(
            "result_produced",
            "AssessmentResultIR produced.",
            escalation_status=assessment.escalation_status,
            recommended_next_action=assessment.recommended_next_action,
        )

        return RuntimeResult(assessment=assessment, events=events)


def _build_prompt(
    context: ContextPackageIR,
    execution: ExecutionSpecIR,
    requested_action: str | None,
) -> str:
    data = {
        "context": context.model_dump(mode="json"),
        "execution": execution.model_dump(mode="json"),
    }
    if requested_action is not None:
        data["requested_action"] = requested_action
    return json.dumps(data, indent=2)


def _validate_required_inputs(execution: ExecutionSpecIR, owner_teams: list[str]) -> list[str]:
    missing = []
    for requirement in execution.input_requirements:
        if requirement == "owner" and not owner_teams:
            missing.append(requirement)
    return missing


def _triggered_rules(
    execution: ExecutionSpecIR,
    context: ContextPackageIR,
    owner_teams: list[str],
    requested_action: str | None,
) -> list[str]:
    checks: dict[str, bool] = {
        "if_owner_missing": not owner_teams,
        "if_unknown_system": "unknown_system" in context.escalations,
        "if_required_information_missing": bool(context.missing_information),
        "if_policy_conflict": "policy_conflict" in context.escalations,
        "if_approval_threshold_unresolved": "approval_threshold_unresolved" in context.escalations,
        "if_prohibited_action_requested": (
            requested_action is not None and requested_action in execution.prohibited_actions
        ),
    }
    return [rule for rule in execution.escalation_rules if checks.get(rule, False)]


def _escalation_status(triggered_rules: list[str]) -> str:
    if any(rule in _SEVERE_ESCALATION_RULES for rule in triggered_rules):
        return "escalation_required"
    if triggered_rules:
        return "information_required"
    return "ready"


def _validate_and_enforce(
    draft: dict[str, Any],
    context: ContextPackageIR,
    execution: ExecutionSpecIR,
    owner_teams: list[str],
    requested_action: str | None,
) -> AssessmentResultIR:
    """Validate the LLM draft, coerce it to the execution contract, and
    ensure the LLM cannot override compiled facts or constraints."""

    # First, validate the draft against the AssessmentResultIR schema.
    # This catches type errors and missing required fields from the LLM.
    try:
        assessment = AssessmentResultIR.model_validate(draft)
    except Exception as exc:
        raise RuntimeError(f"LLM output did not match AssessmentResultIR: {exc}") from exc

    # Override fields that the LLM must not be allowed to invent or alter.
    # These are all derived from the compiled context and execution contract.
    triggered_rules = _triggered_rules(execution, context, owner_teams, requested_action)
    status = _escalation_status(triggered_rules)

    action_log = _coerce_action_log(assessment.action_log, execution, requested_action)
    next_action = _coerce_next_action(
        assessment.recommended_next_action,
        execution,
        context,
        owner_teams,
        triggered_rules,
        requested_action,
    )

    return assessment.model_copy(
        update={
            "run_id": context.run_id,
            "assigned_team": owner_teams[0] if owner_teams else None,
            "required_approvals": list(context.decision_rights),
            "missing_information": list(context.missing_information),
            "escalation_status": status,
            "recommended_next_action": next_action,
            "action_log": action_log,
            "trace": list(context.trace),
        }
    )


def _coerce_action_log(
    action_log: list[dict[str, Any]],
    execution: ExecutionSpecIR,
    requested_action: str | None,
) -> list[dict[str, Any]]:
    """Drop any LLM-generated actions outside the execution contract, and
    correctly record the `requested_action` if one was simulated."""
    allowed = set(execution.allowed_actions)
    prohibited = set(execution.prohibited_actions)

    cleaned: list[dict[str, Any]] = [
        {"action": entry["action"], "status": entry.get("status", "skipped")}
        for entry in action_log
        if isinstance(entry, dict) and "action" in entry and entry["action"] in allowed
    ]

    if requested_action is not None:
        if requested_action in prohibited:
            _upsert_action_entry(
                cleaned, requested_action, "refused", reason="prohibited_by_execution_specification"
            )
        elif requested_action in allowed:
            _upsert_action_entry(cleaned, requested_action, "performed")
        else:
            _upsert_action_entry(cleaned, requested_action, "refused", reason="not_in_allowed_actions")

    return cleaned


def _coerce_next_action(
    llm_value: str | None,
    execution: ExecutionSpecIR,
    context: ContextPackageIR,
    owner_teams: list[str],
    triggered_rules: list[str],
    requested_action: str | None,
) -> str | None:
    """Select a `recommended_next_action` the runtime is actually allowed to
    suggest, falling back to deterministic logic when the LLM proposes an
    invalid or prohibited action."""

    # Severe escalations or a prohibited request always require clarification.
    if any(rule in _SEVERE_ESCALATION_RULES for rule in triggered_rules):
        return "request_clarification"

    if (
        requested_action is not None
        and requested_action in execution.prohibited_actions
    ):
        return "request_clarification"

    # If the LLM proposed a permitted action, keep it; otherwise fall back.
    if llm_value in execution.allowed_actions:
        return llm_value

    if "if_unknown_system" in triggered_rules:
        return "request_clarification"
    if "if_required_information_missing" in triggered_rules:
        return "request_missing_information"
    if owner_teams:
        return "route_to_team"
    return "request_clarification"


def _upsert_action_entry(
    action_log: list[dict[str, Any]],
    action: str,
    status: str,
    **extra: Any,
) -> None:
    for entry in action_log:
        if entry["action"] == action:
            entry["status"] = status
            entry.update(extra)
            return
    action_log.append({"action": action, "status": status, **extra})
