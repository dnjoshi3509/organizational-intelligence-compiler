"""Deterministic Execution Compiler — Phase 6.

Pipeline:

    ContextPackageIR + ExecutionPatternConfig -> ExecutionSpecIR

Architectural boundary (see V1_SPECIFICATION.md sections 18-19 and
IMPLEMENTATION_PLAN.md ADR-019/ADR-020):

- The Context Compiler decides *what an agent needs to know* (owners,
  policies, decision rights, dependencies, missing information,
  escalations) from organizational intelligence.
- The Execution Compiler decides *how an agent is allowed to operate* with
  that already-compiled context: role, objective, required input
  categories, allowed/prohibited actions, escalation rules, success
  criteria, and the structured output contract.

This module therefore:
- Reads only `ContextPackageIR` and a static `ExecutionPatternConfig`.
- Never imports or accepts an `OrganizationModel`, and never reads YAML.
- Performs no new entity/policy/relationship/capability resolution -- it
  only reads fields the Context Compiler already resolved
  (`resolved_entities`, `applicable_policies`, `decision_rights`,
  `conditional_policies`, `missing_information`, `escalations`, and the
  compiled intent payload).
- Is deterministic and calls no LLM.
"""

from __future__ import annotations

from ..models import (
    AssessmentResultIR,
    ContextPackageIR,
    ExecuteContext,
    ExecutionSpecIR,
    Intent,
    OICModel,
    Trace,
)
from pydantic import Field

# Static per-role input-category contract for the Execute intent's bounded
# agent (V1_SPECIFICATION.md section 17 `input_requirements`, GOLDEN_DATA.md
# section 18). These name *categories* of already-compiled context data the
# agent must be given -- not newly resolved values.
REQUIRED_INPUTS: tuple[str, ...] = (
    "request",
    "owner",
    "applicable_policies",
    "decision_rights",
    "required_information",
)

# Static standing escalation contract for the Execute intent's bounded
# agent: conditions under which the agent must stop and escalate rather
# than proceed. This is a fixed catalog (like allowed/prohibited actions),
# not a report of which escalations are currently active for a given
# context -- that is `ContextPackageIR.escalations`, already computed by
# the Context Compiler. GOLDEN_DATA.md section 18 defines the first four;
# the last two cover escalation categories introduced in Phase 3/4.
ESCALATION_RULES: tuple[str, ...] = (
    "if_owner_missing",
    "if_unknown_system",
    "if_required_information_missing",
    "if_policy_conflict",
    "if_approval_threshold_unresolved",
    "if_prohibited_action_requested",
)

_BASE_SUCCESS_CRITERIA: tuple[str, ...] = (
    "request_classified",
    "applicable_policies_identified",
    "missing_information_identified",
)

# Escalation categories severe enough that the agent must not be allowed to
# assert a definitive assessment (see ADR-020).
_ASSESSMENT_BLOCKING_ESCALATIONS = frozenset({"unknown_system", "policy_conflict"})


class ExecutionPatternConfig(OICModel):
    """Static execution-pattern configuration (V1_SPECIFICATION.md section
    18: "Input: ContextPackageIR + Static execution-pattern configuration").

    This is deployment/pattern configuration, not organizational
    intelligence: it is never read from `OrganizationModel` or raw YAML.
    """

    target: str = "single_agent"
    role: str = "Change Assessment Agent"
    allowed_actions: list[str] = Field(
        default_factory=lambda: ["create_assessment", "route_to_team", "request_information"]
    )
    prohibited_actions: list[str] = Field(default_factory=lambda: ["approve_production_change"])


DEFAULT_EXECUTION_PATTERN_CONFIG = ExecutionPatternConfig()


def compile_execution(
    context: ContextPackageIR,
    config: ExecutionPatternConfig | None = None,
) -> ExecutionSpecIR:
    """Compile a bounded `ExecutionSpecIR` from an already-compiled
    `ContextPackageIR`.

    V1 defines a bounded agent action pattern for the Execute intent only
    (GOLDEN_DATA.md section 18 defines an execution specification only for
    Execute; Decide/Explain have no defined agent action vocabulary). A
    non-Execute context raises `ValueError` rather than fabricating one --
    see ADR-019.
    """
    if context.intent is not Intent.EXECUTE:
        raise ValueError(
            "The Execution Compiler currently supports the Execute intent only; "
            f"V1 does not define a bounded agent action pattern for intent "
            f"'{context.intent.value}'. See IMPLEMENTATION_PLAN.md ADR-019."
        )
    if not isinstance(context.payload, ExecuteContext):
        raise TypeError("An Execute-intent ContextPackageIR must carry an ExecuteContext payload")

    config = config or DEFAULT_EXECUTION_PATTERN_CONFIG
    trace: list[Trace] = []

    allowed_actions = _allowed_actions(context, config, trace)
    success_criteria = _success_criteria(context, trace)

    return ExecutionSpecIR(
        run_id=context.run_id,
        source_snapshot_id=context.source_snapshot_id,
        target=config.target,
        role=config.role,
        objective=context.objective,
        instructions=list(context.payload.required_actions),
        input_requirements=list(REQUIRED_INPUTS),
        allowed_actions=allowed_actions,
        prohibited_actions=list(config.prohibited_actions),
        escalation_rules=list(ESCALATION_RULES),
        success_criteria=success_criteria,
        output_schema=AssessmentResultIR.model_json_schema(),
        trace=trace,
    )


def _allowed_actions(
    context: ContextPackageIR,
    config: ExecutionPatternConfig,
    trace: list[Trace],
) -> list[str]:
    blocking = sorted(_ASSESSMENT_BLOCKING_ESCALATIONS.intersection(context.escalations))
    if not blocking:
        return list(config.allowed_actions)

    actions = [action for action in config.allowed_actions if action != "create_assessment"]
    trace.append(
        Trace(
            item="allowed_actions_restricted",
            source_type="execution_rule",
            source_id="assessment_block_rule",
            path=["escalations", *blocking],
            reason=(
                "'create_assessment' is withheld because the context reports "
                f"{' and '.join(blocking)}; the agent cannot safely assert a "
                "definitive assessment until this is resolved."
            ),
            intent=context.intent,
        )
    )
    return actions


def _success_criteria(context: ContextPackageIR, trace: list[Trace]) -> list[str]:
    criteria = list(_BASE_SUCCESS_CRITERIA)

    owner_ok = bool(context.resolved_entities.get("owner_teams")) and (
        "unknown_owner" not in context.escalations
    )
    if owner_ok:
        criteria.append("owner_identified")
    else:
        trace.append(
            Trace(
                item="success_criteria_owner_identified_omitted",
                source_type="execution_rule",
                source_id="owner_resolution_rule",
                path=["resolved_entities", "owner_teams"],
                reason=(
                    "'owner_identified' is omitted because no owning team could be "
                    "resolved for this context."
                ),
                intent=context.intent,
            )
        )

    approval_path_ok = (
        bool(context.decision_rights) or bool(context.conditional_policies)
    ) and "policy_conflict" not in context.escalations
    if approval_path_ok:
        criteria.append("approval_path_identified")
    else:
        trace.append(
            Trace(
                item="success_criteria_approval_path_identified_omitted",
                source_type="execution_rule",
                source_id="approval_path_rule",
                path=["decision_rights", "conditional_policies"],
                reason=(
                    "'approval_path_identified' is omitted because no governance "
                    "decision right could be confidently resolved for this context."
                ),
                intent=context.intent,
            )
        )

    if context.escalations:
        criteria.append("escalation_documented")

    return criteria
