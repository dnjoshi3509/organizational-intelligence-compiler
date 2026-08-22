"""Validated domain and intermediate representations for OIC V1."""

from __future__ import annotations

import json
from enum import StrEnum
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class OICModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Intent(StrEnum):
    EXECUTE = "execute"
    DECIDE = "decide"
    EXPLAIN = "explain"


class Entity(OICModel):
    id: str
    type: str
    name: str
    description: str | None = None
    owner_team: str | None = None
    capabilities: list[str] = Field(default_factory=list)
    team_id: str | None = None
    role_id: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class Relationship(OICModel):
    source_id: str
    type: str
    target_id: str


class Policy(OICModel):
    id: str
    name: str
    applies_to: dict[str, str]
    requirements: list[str] = Field(default_factory=list)
    threshold: dict[str, Any] | None = None
    rationale: str
    contradicts: list[str] = Field(default_factory=list)


class DecisionRight(OICModel):
    id: str
    name: str
    holder_role: str
    holder_team: str


class OrganizationModel(OICModel):
    schema_version: str = "1.0"
    enterprise_id: str
    enterprise_name: str
    entities: list[Entity]
    relationships: list[Relationship]
    policies: list[Policy]
    decision_rights: list[DecisionRight]
    source_snapshot_id: str


class HumanRequest(OICModel):
    """Uncompiled request input received from a user or request fixture."""

    request_id: str
    text: str
    account_id: str
    system_terms: list[str]
    change_type: str
    requested_outcome: str
    supplied_facts: dict[str, Any] = Field(default_factory=dict)


class RequestIR(OICModel):
    schema_version: str = "1.0"
    request_id: str
    text: str
    account_id: str
    system_refs: list[str]
    change_type: str
    requested_outcome: str
    supplied_facts: dict[str, Any] = Field(default_factory=dict)
    intent: Intent | None = None
    unresolved_entities: list[str] = Field(default_factory=list)


class Trace(OICModel):
    item: str
    source_type: str
    source_id: str
    path: list[str] = Field(default_factory=list)
    reason: str
    intent: Intent | None = None


class Explanation(OICModel):
    """A deterministic, queryable answer to "why is this context item here?".

    This is provenance metadata *about* an already-compiled ContextPackageIR
    (see `oic.provenance`); it is not itself a compilation stage and never
    resolves new facts. `steps` is the chain of Trace entries from the
    context item back to the underlying organizational fact/policy/
    relationship, ordered nearest-to-source-first.
    """

    context_item: str
    run_id: str
    source_snapshot_id: str
    intent: Intent
    steps: list[Trace]
    reasons: list[str] = Field(default_factory=list)
    terminal_fact: str | None = None


class ExecuteContext(OICModel):
    intent: Literal[Intent.EXECUTE] = Intent.EXECUTE
    required_actions: list[str] = Field(default_factory=list)
    accountable_owners: list[str] = Field(default_factory=list)
    handoffs: list[str] = Field(default_factory=list)
    prerequisites: list[str] = Field(default_factory=list)
    allowed_actions: list[str] = Field(default_factory=list)
    prohibited_actions: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    required_information: list[str] = Field(default_factory=list)
    escalations: list[str] = Field(default_factory=list)


class DecideContext(OICModel):
    intent: Literal[Intent.DECIDE] = Intent.DECIDE
    business_objective: str
    expected_value: list[str] = Field(default_factory=list)
    risk: str | None = None
    estimated_effort: Any | None = None
    estimated_cost: Any | None = None
    decision_owner: str | None = None
    approval_conditions: list[str] = Field(default_factory=list)
    commercial_implications: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    recommendation: str | None = None


class ExplainContext(OICModel):
    intent: Literal[Intent.EXPLAIN] = Intent.EXPLAIN
    audience: list[str] = Field(default_factory=list)
    summary: str
    change_description: str
    affected_systems: list[str] = Field(default_factory=list)
    expected_benefits: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    next_steps: list[str] = Field(default_factory=list)
    status: str


ContextPayload = Annotated[
    ExecuteContext | DecideContext | ExplainContext,
    Field(discriminator="intent"),
]


class ContextPackageIR(OICModel):
    schema_version: str = "1.0"
    run_id: str
    source_snapshot_id: str
    request_id: str
    intent: Intent
    objective: str
    # Carried forward from RequestIR.change_type so the runtime (Phase 7),
    # which must not access RequestIR/OrganizationModel directly, can still
    # classify the request using only compiled-artifact data (ADR-021).
    change_type: str | None = None
    resolved_entities: dict[str, list[str]] = Field(default_factory=dict)
    applicable_policies: list[str] = Field(default_factory=list)
    conditional_policies: list[str] = Field(default_factory=list)
    decision_rights: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    escalations: list[str] = Field(default_factory=list)
    payload: ContextPayload
    trace: list[Trace] = Field(default_factory=list)


class ExecutionSpecIR(OICModel):
    schema_version: str = "1.0"
    run_id: str
    source_snapshot_id: str
    target: str = "single_agent"
    role: str
    objective: str
    instructions: list[str] = Field(default_factory=list)
    input_requirements: list[str] = Field(default_factory=list)
    allowed_actions: list[str] = Field(default_factory=list)
    prohibited_actions: list[str] = Field(default_factory=list)
    escalation_rules: list[str] = Field(default_factory=list)
    success_criteria: list[str] = Field(default_factory=list)
    output_schema: dict[str, Any] = Field(default_factory=dict)
    trace: list[Trace] = Field(default_factory=list)


class AssessmentResultIR(OICModel):
    schema_version: str = "1.0"
    run_id: str
    classification: dict[str, str] = Field(default_factory=dict)
    assigned_team: str | None = None
    assigned_owner: str | None = None
    required_approvals: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    recommended_next_action: str | None = None
    confidence: float | None = None
    uncertainty: list[str] = Field(default_factory=list)
    escalation_status: str
    action_log: list[dict[str, Any]] = Field(default_factory=list)
    trace: list[Trace] = Field(default_factory=list)


class RuntimeEvent(OICModel):
    """A single deterministic, machine-readable runtime execution event.

    `sequence` is the authoritative ordering; `timestamp` is a synthetic
    "T+<sequence>" marker rather than a wall-clock time, so stub-mode
    events remain fully deterministic (V1_SPECIFICATION.md section 19.1:
    "Stub mode must return deterministic results").
    """

    sequence: int
    timestamp: str
    stage: str
    detail: str
    data: dict[str, Any] = Field(default_factory=dict)


class RuntimeResult(OICModel):
    """The complete output of a runtime execution: the structured
    AssessmentResultIR plus the deterministic event log that produced it.
    """

    assessment: AssessmentResultIR
    events: list[RuntimeEvent] = Field(default_factory=list)


class WorkProductIR(OICModel):
    schema_version: str = "1.0"
    type: str
    id: str
    status: str
    data: dict[str, Any] = Field(default_factory=dict)
    provenance: list[Trace] = Field(default_factory=list)
    upstream_ir_ids: list[str] = Field(default_factory=list)


class Artifact(OICModel):
    """A human-consumable output of the Presentation Compiler (Phase 9).

    `content` is deterministic, structured text (Markdown for V1); it is
    the presentation *target*, never a new source of truth (V1_SPECIFICATION.md
    section 24). `upstream_work_product_ids` lets an artifact be traced back
    to the `WorkProductIR`(s) it was compiled from.
    """

    artifact_type: str
    format: str = "markdown"
    content: str
    upstream_work_product_ids: list[str] = Field(default_factory=list)


UNORDERED_COLLECTION_FIELDS = frozenset(
    {
        "entities",
        "relationships",
        "policies",
        "decision_rights",
        "capabilities",
        "requirements",
        "system_refs",
        "unresolved_entities",
        "conditional_policies",
        "contradicts",
        "applicable_policies",
    }
)


def canonical_data(
    value: Any,
    *,
    field_name: str | None = None,
    unordered_fields: frozenset[str] = UNORDERED_COLLECTION_FIELDS,
) -> Any:
    """Return canonical data while preserving semantically ordered lists."""
    if isinstance(value, BaseModel):
        return canonical_data(
            value.model_dump(mode="json", exclude_none=True),
            field_name=field_name,
            unordered_fields=unordered_fields,
        )
    if isinstance(value, dict):
        return {
            key: canonical_data(
                value[key], field_name=key, unordered_fields=unordered_fields
            )
            for key in sorted(value)
        }
    if isinstance(value, list):
        normalized = [
            canonical_data(item, unordered_fields=unordered_fields) for item in value
        ]
        if field_name in unordered_fields:
            return sorted(
                normalized,
                key=lambda item: json.dumps(
                    item, sort_keys=True, separators=(",", ":")
                ),
            )
        return normalized
    return value


def canonical_json(value: Any) -> str:
    """Serialize an IR or data structure deterministically."""
    return json.dumps(canonical_data(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
