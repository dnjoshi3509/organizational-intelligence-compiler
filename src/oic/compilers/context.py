"""Deterministic Context Compiler — Phase 3 foundation + Phase 4 intent shaping.

Pipeline:

    OrganizationModel + RequestIR + Intent -> ContextPackageIR

Phase 3 implemented the common, intent-agnostic foundation: entity
resolution, relationship traversal, ownership, capability relevance, policy
resolution, decision rights, dependency identification, missing-information
detection, conflict detection, and provenance. That logic is unchanged here.

Phase 4 adds materially different Execute / Decide / Explain payloads built
from the same common foundation (see `_build_execute_payload`,
`_build_decide_payload`, `_build_explain_payload`). Execute, Decide, and
Explain are different *projections* of the same resolved facts, not the same
object with a different `intent` label.

Invariants preserved:
- No LLM is used; behavior is pure and deterministic.
- Only the validated OrganizationModel and RequestIR are read; no raw YAML.
- No organizational fact is invented; unresolved/uncertain information is
  surfaced explicitly via missing_information, conditional_policies, and
  escalations.
- Every applicable policy, decision right, owner, and intent-specific
  derived item (decision owner, risk classification, benefits, audience)
  has a provenance Trace.
"""

from __future__ import annotations

import hashlib

from .. import graph
from ..models import (
    ContextPackageIR,
    ContextPayload,
    DecideContext,
    DecisionRight,
    Entity,
    ExecuteContext,
    ExplainContext,
    Intent,
    OrganizationModel,
    Policy,
    RequestIR,
    Trace,
    canonical_json,
)

REQUIRED_INFORMATION_FIELDS = (
    "expected_data_volume",
    "refresh_frequency",
    "security_classification",
    "service_level_requirement",
)

_OBJECTIVES: dict[Intent, str] = {
    Intent.EXECUTE: "assess_and_route_change",
    Intent.DECIDE: "determine_whether_change_should_proceed",
    Intent.EXPLAIN: "explain_change_to_stakeholder",
}

# The Explain intent's audience is intrinsic to what "Explain" means (see
# V1_SPECIFICATION.md 2.3: consumer = Client / Account Team). It is not an
# organizational fact resolved from YAML, so it is a fixed constant rather
# than something the compiler could get wrong or invent per-request.
_EXPLAIN_AUDIENCE: tuple[str, ...] = ("client", "account_team")


def compile_context(
    organization: OrganizationModel,
    request: RequestIR,
    intent: Intent,
) -> ContextPackageIR:
    entities_by_id = {entity.id: entity for entity in organization.entities}
    trace: list[Trace] = []
    escalations: list[str] = []

    account_ids = [request.account_id] if request.account_id in entities_by_id else []
    system_ids = [ref for ref in request.system_refs if ref in entities_by_id]

    owner_teams = _resolve_owners(organization, entities_by_id, system_ids, intent, trace, escalations)
    capabilities = _relevant_capabilities(organization, owner_teams, request.change_type)

    applicable_policies, conditional_policies, decision_rights = _resolve_policies(
        organization, request, intent, trace, escalations
    )
    _detect_policy_conflict(organization, applicable_policies, intent, trace, escalations)

    dependencies = _resolve_dependencies(entities_by_id, system_ids)
    missing_information = _detect_missing_information(request, trace, escalations)

    resolved_entities = {
        "account": account_ids,
        "systems": system_ids,
        "owner_teams": owner_teams,
        "capabilities": capabilities,
    }

    payload = _build_payload(
        intent=intent,
        organization=organization,
        entities_by_id=entities_by_id,
        request=request,
        owner_teams=owner_teams,
        system_ids=system_ids,
        applicable_policies=applicable_policies,
        conditional_policies=conditional_policies,
        decision_rights=decision_rights,
        dependencies=dependencies,
        missing_information=missing_information,
        escalations=escalations,
        trace=trace,
    )

    return ContextPackageIR(
        run_id=_run_id(organization, request, intent),
        source_snapshot_id=organization.source_snapshot_id,
        request_id=request.request_id,
        intent=intent,
        objective=_OBJECTIVES[intent],
        change_type=request.change_type,
        resolved_entities=resolved_entities,
        applicable_policies=applicable_policies,
        conditional_policies=conditional_policies,
        decision_rights=decision_rights,
        dependencies=dependencies,
        missing_information=missing_information,
        escalations=escalations,
        payload=payload,
        trace=trace,
    )


def _resolve_owners(
    organization: OrganizationModel,
    entities_by_id: dict[str, Entity],
    system_ids: list[str],
    intent: Intent,
    trace: list[Trace],
    escalations: list[str],
) -> list[str]:
    owner_teams: list[str] = []
    for system_id in system_ids:
        owner_team = graph.owner_team_of(organization, system_id)
        if owner_team is None:
            escalations.append("unknown_owner")
            trace.append(
                Trace(
                    item=f"owner:{system_id}",
                    source_type="relationship",
                    source_id=system_id,
                    path=[system_id, "owned_by"],
                    reason=f"{entities_by_id[system_id].name} has no owning team on record.",
                    intent=intent,
                )
            )
            continue
        if owner_team not in owner_teams:
            owner_teams.append(owner_team)
        trace.append(
            Trace(
                item=f"owner:{system_id}",
                source_type="relationship",
                source_id=system_id,
                path=[system_id, "owned_by", owner_team],
                reason=(
                    f"{entities_by_id[system_id].name} is owned by "
                    f"{entities_by_id[owner_team].name}."
                ),
                intent=intent,
            )
        )
    return owner_teams


def _relevant_capabilities(
    organization: OrganizationModel,
    owner_teams: list[str],
    change_type: str,
) -> list[str]:
    """Identify owner-team capabilities relevant to this change type.

    Relevance is determined by matching capability-id keywords against
    change-type keywords (e.g. "production_data_pipeline" -> "data" matches
    "cap.data_integration" and "cap.data_engineering"). This is a documented
    heuristic (ADR-012); see IMPLEMENTATION_PLAN.md.
    """
    tokens = {token for token in change_type.split("_") if token}
    capabilities: list[str] = []
    for team_id in owner_teams:
        for capability_id in graph.capabilities_of(organization, team_id):
            local_name = capability_id.split(".", 1)[-1]
            if any(token in local_name for token in tokens) and capability_id not in capabilities:
                capabilities.append(capability_id)
    return capabilities


def _resolve_policies(
    organization: OrganizationModel,
    request: RequestIR,
    intent: Intent,
    trace: list[Trace],
    escalations: list[str],
) -> tuple[list[str], list[str], list[str]]:
    applicable_policies: list[str] = []
    conditional_policies: list[str] = []
    decision_rights: list[str] = []

    for policy in organization.policies:
        if policy.applies_to.get("change_type") != request.change_type:
            continue

        if policy.threshold and not _threshold_satisfied(policy.threshold, request):
            conditional_policies.append(policy.id)
            escalations.append("approval_threshold_unresolved")
            trace.append(
                Trace(
                    item=f"conditional_policy:{policy.id}",
                    source_type="policy",
                    source_id=policy.id,
                    path=[policy.id, "threshold", *sorted(policy.threshold)],
                    reason=(
                        f"{policy.name} cannot be evaluated because the required "
                        "threshold input has not been supplied."
                    ),
                    intent=intent,
                )
            )
            continue

        applicable_policies.append(policy.id)
        trace.append(
            Trace(
                item=f"policy:{policy.id}",
                source_type="policy",
                source_id=policy.id,
                path=[policy.id, "applies_to", request.change_type],
                reason=policy.rationale,
                intent=intent,
            )
        )
        for requirement in policy.requirements:
            if requirement not in decision_rights:
                decision_rights.append(requirement)
            trace.append(
                Trace(
                    item=f"decision_right:{requirement}",
                    source_type="policy",
                    source_id=policy.id,
                    path=[policy.id, "requires", requirement],
                    reason=policy.rationale,
                    intent=intent,
                )
            )

    return applicable_policies, conditional_policies, decision_rights


def _threshold_satisfied(threshold: dict, request: RequestIR) -> bool:
    if "estimated_effort_hours" in threshold:
        supplied = request.supplied_facts.get("estimated_effort_hours")
        if supplied is None:
            return False
        return supplied >= threshold["estimated_effort_hours"]
    return True


def _detect_policy_conflict(
    organization: OrganizationModel,
    applicable_policy_ids: list[str],
    intent: Intent,
    trace: list[Trace],
    escalations: list[str],
) -> None:
    policies_by_id = {policy.id: policy for policy in organization.policies}
    applicable = set(applicable_policy_ids)
    seen: set[tuple[str, str]] = set()
    for policy_id in applicable_policy_ids:
        for other_id in policies_by_id[policy_id].contradicts:
            if other_id not in applicable:
                continue
            pair = tuple(sorted((policy_id, other_id)))
            if pair in seen:
                continue
            seen.add(pair)
            escalations.append("policy_conflict")
            trace.append(
                Trace(
                    item="policy_conflict",
                    source_type="policy",
                    source_id=pair[0],
                    path=[pair[0], "contradicts", pair[1]],
                    reason=f"{pair[0]} and {pair[1]} impose conflicting requirements.",
                    intent=intent,
                )
            )


def _resolve_dependencies(entities_by_id: dict[str, Entity], system_ids: list[str]) -> list[str]:
    sources, targets = _source_and_target(entities_by_id, system_ids)

    dependencies: list[str] = [f"{source.name} access" for source in sources]
    if sources and targets:
        dependencies.append("data mapping")
    dependencies.extend(f"{target.name} integration" for target in targets)
    return dependencies


def _detect_missing_information(
    request: RequestIR,
    trace: list[Trace],
    escalations: list[str],
) -> list[str]:
    if request.unresolved_entities:
        escalations.append("unknown_system")
        for term in request.unresolved_entities:
            trace.append(
                Trace(
                    item=f"unresolved:{term}",
                    source_type="request",
                    source_id=request.request_id,
                    path=[request.request_id, "system_refs", term],
                    reason=f"'{term}' does not resolve to a known organizational system.",
                    intent=request.intent,
                )
            )
        return ["system_identity", "system_owner"]

    return [field for field in REQUIRED_INFORMATION_FIELDS if field not in request.supplied_facts]


def _build_payload(
    *,
    intent: Intent,
    organization: OrganizationModel,
    entities_by_id: dict[str, Entity],
    request: RequestIR,
    owner_teams: list[str],
    system_ids: list[str],
    applicable_policies: list[str],
    conditional_policies: list[str],
    decision_rights: list[str],
    dependencies: list[str],
    missing_information: list[str],
    escalations: list[str],
    trace: list[Trace],
) -> ContextPayload:
    """Build the intent-specific payload (Phase 4).

    Execute, Decide, and Explain each project the same resolved facts
    (owners, policies, decision rights, dependencies, missing information,
    escalations) into a purpose-shaped structure for their consumer, per
    V1_SPECIFICATION.md sections 2.1-2.3 and 14.1-14.3. They are not the same
    object with a different `intent` label.
    """
    if intent is Intent.EXECUTE:
        return _build_execute_payload(
            organization=organization,
            owner_teams=owner_teams,
            decision_rights=decision_rights,
            dependencies=dependencies,
            missing_information=missing_information,
            escalations=escalations,
            intent=intent,
            trace=trace,
        )
    if intent is Intent.DECIDE:
        return _build_decide_payload(
            organization=organization,
            request=request,
            applicable_policies=applicable_policies,
            conditional_policies=conditional_policies,
            decision_rights=decision_rights,
            dependencies=dependencies,
            missing_information=missing_information,
            escalations=escalations,
            intent=intent,
            trace=trace,
        )
    return _build_explain_payload(
        entities_by_id=entities_by_id,
        request=request,
        system_ids=system_ids,
        decision_rights=decision_rights,
        missing_information=missing_information,
        escalations=escalations,
        intent=intent,
        trace=trace,
    )


def _build_execute_payload(
    *,
    organization: OrganizationModel,
    owner_teams: list[str],
    decision_rights: list[str],
    dependencies: list[str],
    missing_information: list[str],
    escalations: list[str],
    intent: Intent,
    trace: list[Trace],
) -> ExecuteContext:
    """Execute context prioritizes: owners, actions, dependencies, required
    information, applicable policies (via decision rights), and escalation.
    """
    decision_rights_by_id: dict[str, DecisionRight] = {
        right.id: right for right in organization.decision_rights
    }

    required_actions: list[str] = []
    if owner_teams:
        required_actions.append("route_to_team")
    if missing_information:
        required_actions.append("request_missing_information")
    if "decision.architecture_review" in decision_rights:
        required_actions.append("complete_architecture_review")
    if "decision.security_classification" in decision_rights:
        required_actions.append("complete_security_classification")

    # The requesting/primary owner (the system whose change was requested)
    # is the one who routes work to each decision-right holder. Using only
    # the primary owner avoids fabricating a many-to-many routing matrix
    # that the organization data does not actually assert.
    primary_owner = owner_teams[0] if owner_teams else None
    handoffs: list[str] = []
    if primary_owner is not None:
        for right_id in decision_rights:
            right = decision_rights_by_id.get(right_id)
            if right is None:
                continue
            local_name = right_id.split(".", 1)[-1]
            handoffs.append(f"{primary_owner} -> {right.holder_team} ({local_name})")
            trace.append(
                Trace(
                    item=f"handoff:{primary_owner}->{right.holder_team}",
                    source_type="decision_right",
                    source_id=right_id,
                    path=[primary_owner, right_id, right.holder_team],
                    reason=f"{right.name} is held by {right.holder_team}.",
                    intent=intent,
                )
            )

    prerequisites = [right_id.split(".", 1)[-1] for right_id in decision_rights]

    return ExecuteContext(
        required_actions=required_actions,
        accountable_owners=owner_teams,
        handoffs=handoffs,
        prerequisites=prerequisites,
        # Allowed/prohibited actions are a static execution-pattern boundary
        # owned by the Execution Compiler (V1_SPECIFICATION.md section 18),
        # not the Context Compiler. Left empty here by design; see ADR-015.
        allowed_actions=[],
        prohibited_actions=[],
        dependencies=dependencies,
        required_information=missing_information,
        escalations=escalations,
    )


def _build_decide_payload(
    *,
    organization: OrganizationModel,
    request: RequestIR,
    applicable_policies: list[str],
    conditional_policies: list[str],
    decision_rights: list[str],
    dependencies: list[str],
    missing_information: list[str],
    escalations: list[str],
    intent: Intent,
    trace: list[Trace],
) -> DecideContext:
    """Decide context prioritizes: objective, value, risk, effort, decision
    authority, approval conditions, and unresolved decision information. It
    intentionally omits delivery-level detail (handoffs, allowed actions).
    """
    risk = _classify_risk(applicable_policies, escalations)
    trace.append(
        Trace(
            item="risk_classification",
            source_type="derived",
            source_id="risk_heuristic",
            path=["applicable_policies", str(len(applicable_policies))],
            reason=(
                f"Risk classified as '{risk}' based on {len(applicable_policies)} "
                "applicable governance polic" + ("y" if len(applicable_policies) == 1 else "ies") + "."
            ),
            intent=intent,
        )
    )

    decision_owner, owner_policy_id = _resolve_decision_owner(
        organization, applicable_policies, conditional_policies, decision_rights
    )
    if decision_owner is not None:
        policies_by_id: dict[str, Policy] = {policy.id: policy for policy in organization.policies}
        source_policy = policies_by_id.get(owner_policy_id) if owner_policy_id else None
        trace.append(
            Trace(
                item="decision_owner",
                source_type="policy" if source_policy else "decision_right",
                source_id=owner_policy_id or decision_owner,
                path=(
                    [owner_policy_id, "requires", decision_owner]
                    if owner_policy_id
                    else [decision_owner]
                ),
                reason=(
                    source_policy.rationale
                    if source_policy is not None
                    else "First resolved decision right is used as the default decision authority."
                ),
                intent=intent,
            )
        )

    # Approval conditions are the same governance decision rights Execute
    # sees, expressed in the vocabulary a decision-maker reads (local
    # condition names rather than full decision-right IDs).
    approval_conditions = [right_id.split(".", 1)[-1] for right_id in decision_rights]

    if escalations or conditional_policies or missing_information:
        recommendation = "conditional_approval_pending_information_and_reviews"
    else:
        recommendation = "approve"

    return DecideContext(
        business_objective=request.text,
        # No commercial/value model exists in the V1 organizational
        # intelligence; left empty rather than inventing a figure (see
        # ADR-016). estimated_effort/estimated_cost remain unset for the
        # same reason.
        expected_value=[],
        risk=risk,
        decision_owner=decision_owner,
        approval_conditions=approval_conditions,
        commercial_implications=[],
        dependencies=dependencies,
        missing_information=missing_information,
        recommendation=recommendation,
    )


def _build_explain_payload(
    *,
    entities_by_id: dict[str, Entity],
    request: RequestIR,
    system_ids: list[str],
    decision_rights: list[str],
    missing_information: list[str],
    escalations: list[str],
    intent: Intent,
    trace: list[Trace],
) -> ExplainContext:
    """Explain context prioritizes: audience, proposed change, affected
    systems, benefits, risks, assumptions, and next steps -- a stakeholder
    narrative rather than a delivery or approval artifact.
    """
    sources, targets = _source_and_target(entities_by_id, system_ids)

    if len(sources) == 1 and len(targets) == 1:
        change_description = f"Add {sources[0].name} data to {targets[0].name}."
    else:
        change_description = request.text

    benefits: list[str] = []
    for target in targets:
        primary_name = _primary_capability_name(entities_by_id, target, request.change_type)
        if primary_name is None:
            continue
        benefits.append(f"expanded {primary_name.lower()} coverage")
        trace.append(
            Trace(
                item=f"benefit:{target.id}",
                source_type="entity",
                source_id=target.id,
                path=[target.id, "has_capability", primary_name],
                reason=f"{target.name} provides {primary_name}, which this change expands.",
                intent=intent,
            )
        )
    for source in sources:
        benefits.append(f"improved availability of {source.name} information")
        trace.append(
            Trace(
                item=f"benefit:{source.id}",
                source_type="entity",
                source_id=source.id,
                path=[source.id],
                reason=f"{source.name} is the data source being made available through this change.",
                intent=intent,
            )
        )

    risks: list[str] = []
    if "decision.security_classification" in decision_rights:
        risks.append("security classification")
    if len(system_ids) >= 2:
        risks.append("integration complexity")
    if "decision.architecture_review" in decision_rights:
        risks.append("architecture review requirement")

    assumptions = [f"{source.name} access can be provided" for source in sources]
    if missing_information:
        assumptions.append("required data characteristics will be confirmed")

    next_steps: list[str] = []
    if missing_information:
        next_steps.append("collect missing information")
    if "impact_assessment" in request.requested_outcome:
        next_steps.append("complete impact assessment")
    if "decision.architecture_review" in decision_rights:
        next_steps.append("perform architecture review")
    if "estimate" in request.requested_outcome:
        next_steps.append("confirm estimate")

    if any(reason in escalations for reason in ("unknown_system", "policy_conflict", "unknown_owner")):
        status = "escalated"
    elif missing_information or "approval_threshold_unresolved" in escalations:
        status = "information_required"
    else:
        status = "ready_for_review"

    trace.append(
        Trace(
            item="audience",
            source_type="intent_definition",
            source_id=intent.value,
            path=[intent.value, "audience"],
            reason="The Explain intent is defined for client/account-team stakeholder communication.",
            intent=intent,
        )
    )

    return ExplainContext(
        audience=list(_EXPLAIN_AUDIENCE),
        summary=request.text,
        change_description=change_description,
        affected_systems=system_ids,
        expected_benefits=benefits,
        risks=risks,
        assumptions=assumptions,
        next_steps=next_steps,
        status=status,
    )


def _source_and_target(
    entities_by_id: dict[str, Entity], system_ids: list[str]
) -> tuple[list[Entity], list[Entity]]:
    sources = [
        entities_by_id[sid]
        for sid in system_ids
        if entities_by_id[sid].attributes.get("system_type") == "source_system"
    ]
    targets = [
        entities_by_id[sid]
        for sid in system_ids
        if entities_by_id[sid].attributes.get("system_type") == "analytics_platform"
    ]
    return sources, targets


def _primary_capability_name(
    entities_by_id: dict[str, Entity], entity: Entity, change_type: str
) -> str | None:
    """Return the name of a capability of `entity` that is *not* part of the
    change-type-relevant capability set (see `_relevant_capabilities`), i.e.
    its primary/domain capability rather than its pipeline-relevant one.
    """
    tokens = {token for token in change_type.split("_") if token}
    for capability_id in entity.capabilities:
        local_name = capability_id.split(".", 1)[-1]
        if any(token in local_name for token in tokens):
            continue
        capability_entity = entities_by_id.get(capability_id)
        if capability_entity is not None:
            return capability_entity.name
    return None


def _classify_risk(applicable_policies: list[str], escalations: list[str]) -> str:
    """Deterministic risk-classification heuristic (ADR-012-style, see
    ADR-017): more applicable governance policies implies more risk, and an
    active policy conflict implies high risk. This is a simple V1 proxy, not
    a real risk model.
    """
    if "policy_conflict" in escalations:
        return "high"
    if len(applicable_policies) >= 2:
        return "medium"
    if len(applicable_policies) == 1:
        return "low"
    return "unclassified"


def _resolve_decision_owner(
    organization: OrganizationModel,
    applicable_policies: list[str],
    conditional_policies: list[str],
    decision_rights: list[str],
) -> tuple[str | None, str | None]:
    """Resolve the decision authority for whether to proceed.

    Preference order: the decision right required by a policy whose local
    name/id indicates it governs approval (applicable first, then
    conditional -- a conditional approval-threshold policy still identifies
    who *would* approve). Falls back to the first resolved decision right.
    Returns (decision_owner_id, source_policy_id_or_None).
    """
    policies_by_id: dict[str, Policy] = {policy.id: policy for policy in organization.policies}
    for policy_id in (*applicable_policies, *conditional_policies):
        local_name = policy_id.split(".", 1)[-1]
        if "approval" not in local_name:
            continue
        policy = policies_by_id[policy_id]
        if policy.requirements:
            return policy.requirements[0], policy_id
    if decision_rights:
        return decision_rights[0], None
    return None, None


def _run_id(organization: OrganizationModel, request: RequestIR, intent: Intent) -> str:
    digest = hashlib.sha256(
        canonical_json(
            {
                "source_snapshot_id": organization.source_snapshot_id,
                "request_id": request.request_id,
                "intent": intent.value,
            }
        ).encode("utf-8")
    ).hexdigest()
    return f"run.{digest[:16]}"
