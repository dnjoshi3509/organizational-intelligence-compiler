"""Deterministic Stub Runtime — Phase 7.

Pipeline:

    ContextPackageIR + ExecutionSpecIR -> Stub Runtime -> AssessmentResultIR

Runtime boundary (V1_SPECIFICATION.md sections 4.3 and 19; ADR-021/ADR-022):

- `StubRuntime.run` accepts only `ContextPackageIR` and `ExecutionSpecIR`
  (plus an optional simulated `requested_action`). There is no parameter
  through which an `OrganizationModel`, raw YAML, or an organizational
  resolution function could be supplied.
- The runtime performs no new organizational discovery. Every fact in the
  produced `AssessmentResultIR` is read directly from already-compiled
  `ContextPackageIR`/`ExecutionSpecIR` fields.
- The runtime *follows* `ExecutionSpecIR.allowed_actions` /
  `.prohibited_actions` / `.escalation_rules` rather than independently
  deciding what it is allowed to do: action eligibility is determined by
  membership in `execution.allowed_actions` (already bounded by the
  Execution Compiler, see ADR-020), and escalation is determined by
  evaluating `execution.escalation_rules` (not a separately invented rule
  set) against the compiled context.
- No LLM is used; behavior is pure and deterministic. `RuntimeEvent`
  timestamps are synthetic ("T+<sequence>"), never wall-clock time.
"""

from __future__ import annotations

from ..models import AssessmentResultIR, ContextPackageIR, ExecutionSpecIR, RuntimeEvent, RuntimeResult

# Escalation rules whose triggering means the agent cannot safely proceed
# and must stop (as opposed to proceeding conditionally). This mirrors, at
# the runtime layer, the same severity distinction ADR-020 already applies
# at the Execution Compiler layer (blocking `create_assessment`).
_SEVERE_ESCALATION_RULES = frozenset(
    {
        "if_owner_missing",
        "if_unknown_system",
        "if_policy_conflict",
        "if_prohibited_action_requested",
    }
)


class StubRuntime:
    """Deterministic runtime implementation of `oic.runtime.base.Runtime`.

    Works without any API key and produces identical output for identical
    (`ContextPackageIR`, `ExecutionSpecIR`, `requested_action`) input.
    """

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

        # 1. Input received
        emit(
            "input_received",
            f"Received ContextPackageIR and ExecutionSpecIR for run '{context.run_id}'.",
            run_id=context.run_id,
            source_snapshot_id=context.source_snapshot_id,
            intent=context.intent.value,
        )

        # 2. Context inspected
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

        # 3. Execution specification validated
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

        # 4. Action evaluated
        action_log, performed_create_assessment = _evaluate_actions(
            execution, context, owner_teams, requested_action
        )
        emit(
            "action_evaluated",
            "Evaluated allowed actions against the compiled context.",
            action_log=list(action_log),
            requested_action=requested_action,
        )

        # 5. Escalation evaluated
        triggered_rules = _evaluate_escalation_rules(execution, context, owner_teams, requested_action)
        escalation_status = _escalation_status(triggered_rules)
        uncertainty = list(context.escalations)
        if requested_action is not None and requested_action in execution.prohibited_actions:
            uncertainty.append("prohibited_action_requested")
        emit(
            "escalation_evaluated",
            f"Escalation status determined: {escalation_status}.",
            escalation_rules_checked=list(execution.escalation_rules),
            triggered_rules=triggered_rules,
            escalation_status=escalation_status,
        )

        # 6. Result produced
        recommended_next_action = _recommended_next_action(
            triggered_rules, context, performed_create_assessment
        )
        assessment = AssessmentResultIR(
            run_id=context.run_id,
            classification=({"change_type": context.change_type} if context.change_type else {}),
            assigned_team=owner_teams[0] if owner_teams else None,
            # No person-level ownership is ever compiled into ContextPackageIR
            # (Context Compiler resolves owner *teams*, not people; see
            # ADR-021). Reporting a specific person here would be invented
            # information, so it is left unresolved.
            assigned_owner=None,
            required_approvals=list(context.decision_rights),
            missing_information=list(context.missing_information),
            recommended_next_action=recommended_next_action,
            confidence=None,
            uncertainty=uncertainty,
            escalation_status=escalation_status,
            action_log=action_log,
            trace=list(context.trace),
        )
        emit(
            "result_produced",
            "AssessmentResultIR produced.",
            escalation_status=escalation_status,
            recommended_next_action=recommended_next_action,
        )

        return RuntimeResult(assessment=assessment, events=events)


def _validate_required_inputs(execution: ExecutionSpecIR, owner_teams: list[str]) -> list[str]:
    """Check that each declared `input_requirements` category is actually
    available from the compiled context. `request`, `applicable_policies`,
    `decision_rights`, and `required_information` are always structurally
    present on a compiled `ContextPackageIR` (each may legitimately be an
    empty list/value); `owner` is the only category that can genuinely be
    unavailable.
    """
    missing = []
    for requirement in execution.input_requirements:
        if requirement == "owner" and not owner_teams:
            missing.append(requirement)
    return missing


def _evaluate_actions(
    execution: ExecutionSpecIR,
    context: ContextPackageIR,
    owner_teams: list[str],
    requested_action: str | None,
) -> tuple[list[dict[str, object]], bool]:
    """Determine, for each action in `execution.allowed_actions`, whether it
    is relevant/performed given the compiled context. The runtime never
    considers an action outside `execution.allowed_actions` as performable
    -- it follows the Execution Compiler's boundary rather than deciding
    its own.
    """
    action_log: list[dict[str, object]] = []
    performed_create_assessment = False

    for action in execution.allowed_actions:
        if action == "create_assessment":
            performed = True  # already bounded by the Execution Compiler
            performed_create_assessment = True
        elif action == "route_to_team":
            performed = bool(owner_teams)
        elif action == "request_information":
            performed = bool(context.missing_information)
        else:
            performed = False
        action_log.append({"action": action, "status": "performed" if performed else "skipped"})

    if requested_action is not None:
        _record_requested_action(action_log, execution, requested_action)

    return action_log, performed_create_assessment


def _record_requested_action(
    action_log: list[dict[str, object]],
    execution: ExecutionSpecIR,
    requested_action: str,
) -> None:
    # A prohibited action always overrides any prior "performed"/"skipped"
    # entry for the same action name (e.g. if an execution spec is
    # reconfigured to newly prohibit an otherwise-allowed action) -- the
    # runtime must never leave a stale "performed" entry alongside a
    # refusal for the same action.
    if requested_action in execution.prohibited_actions:
        _upsert_action_entry(
            action_log,
            requested_action,
            "refused",
            reason="prohibited_by_execution_specification",
        )
        return
    if requested_action not in execution.allowed_actions:
        _upsert_action_entry(action_log, requested_action, "refused", reason="not_in_allowed_actions")
        return
    _upsert_action_entry(action_log, requested_action, "performed")


def _upsert_action_entry(
    action_log: list[dict[str, object]],
    action: str,
    status: str,
    **extra: object,
) -> None:
    for entry in action_log:
        if entry["action"] == action:
            entry["status"] = status
            entry.update(extra)
            return
    action_log.append({"action": action, "status": status, **extra})


def _evaluate_escalation_rules(
    execution: ExecutionSpecIR,
    context: ContextPackageIR,
    owner_teams: list[str],
    requested_action: str | None,
) -> list[str]:
    """Evaluate each rule declared in `execution.escalation_rules` (the
    Execution Compiler's static escalation contract) against the compiled
    context, returning the subset that is actually triggered for this run.
    The runtime checks the rules it was given; it does not invent its own.
    """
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


def _recommended_next_action(
    triggered_rules: list[str],
    context: ContextPackageIR,
    performed_create_assessment: bool,
) -> str:
    if "if_unknown_system" in triggered_rules:
        return "request_clarification"
    if "if_policy_conflict" in triggered_rules:
        return "route_to_policy_owner"
    if "if_owner_missing" in triggered_rules:
        return "request_clarification"
    if "if_required_information_missing" in triggered_rules:
        if performed_create_assessment:
            if "decision.architecture_review" in context.decision_rights:
                return "request_missing_information_and_begin_architecture_assessment"
            return "request_missing_information_and_begin_assessment"
        return "request_missing_information"
    if performed_create_assessment:
        return "begin_assessment"
    return "route_to_team"
