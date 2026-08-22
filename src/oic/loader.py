"""YAML loading and Phase 1 organizational validation."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import yaml

from .models import (
    DecisionRight,
    Entity,
    HumanRequest,
    OrganizationModel,
    Policy,
    Relationship,
    canonical_json,
)


class DataValidationError(ValueError):
    """Raised when organizational intelligence references are invalid."""


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle) or {}
    if not isinstance(value, dict):
        raise DataValidationError(f"Expected a mapping in {path}")
    return value


def _snapshot_id(raw: dict[str, Any]) -> str:
    digest = hashlib.sha256(canonical_json(raw).encode("utf-8")).hexdigest()
    return f"snapshot.{digest[:16]}"


def load_organization(data_dir: str | Path) -> OrganizationModel:
    data_path = Path(data_dir)
    ontology = load_yaml(data_path / "ontology.yaml")
    organization = load_yaml(data_path / "organization.yaml")
    policies_data = load_yaml(data_path / "policies.yaml")

    enterprise = organization.get("enterprise", {})
    entities = [Entity.model_validate(item) for item in organization.get("entities", [])]
    relationships = [Relationship.model_validate(item) for item in organization.get("relationships", [])]
    policies = [Policy.model_validate(item) for item in policies_data.get("policies", [])]
    decision_rights = [
        DecisionRight.model_validate(item) for item in policies_data.get("decision_rights", [])
    ]

    raw = {
        "ontology": ontology,
        "organization": organization,
        "policies": policies_data,
    }
    model = OrganizationModel(
        enterprise_id=enterprise["id"],
        enterprise_name=enterprise["name"],
        entities=entities,
        relationships=relationships,
        policies=policies,
        decision_rights=decision_rights,
        source_snapshot_id=_snapshot_id(raw),
    )
    validate_organization(model, ontology)
    return model


def validate_organization(
    organization: OrganizationModel,
    ontology: dict[str, Any] | None = None,
) -> None:
    """Validate IDs and references required by the golden organization."""
    entity_ids = [entity.id for entity in organization.entities]
    all_ids = entity_ids + [policy.id for policy in organization.policies]
    all_ids += [right.id for right in organization.decision_rights]
    if len(all_ids) != len(set(all_ids)):
        raise DataValidationError("Entity, policy, and decision-right IDs must be unique")

    entities = {entity.id: entity for entity in organization.entities}
    known_ids = set(all_ids)
    entity_types = set((ontology or {}).get("entity_types", []))
    if entity_types:
        invalid_types = {entity.type for entity in organization.entities} - entity_types
        if invalid_types:
            raise DataValidationError(f"Unknown entity types: {sorted(invalid_types)}")

    for relationship in organization.relationships:
        if relationship.source_id not in known_ids or relationship.target_id not in known_ids:
            raise DataValidationError(
                f"Relationship target does not resolve: {relationship.source_id} -> {relationship.target_id}"
            )

    for entity in organization.entities:
        if entity.owner_team and entity.owner_team not in entities:
            raise DataValidationError(f"Unknown owner team: {entity.owner_team}")
        for capability_id in entity.capabilities:
            if capability_id not in entities:
                raise DataValidationError(f"Unknown capability: {capability_id}")
        for reference in (entity.team_id, entity.role_id):
            if reference and reference not in entities:
                raise DataValidationError(f"Unknown entity reference: {reference}")

    policy_ids = {policy.id for policy in organization.policies}
    for policy in organization.policies:
        for requirement in policy.requirements:
            if requirement.startswith("decision.") and requirement not in known_ids:
                raise DataValidationError(f"Unknown policy requirement: {requirement}")
        for contradicted_id in policy.contradicts:
            if contradicted_id not in policy_ids:
                raise DataValidationError(f"Unknown contradicted policy: {contradicted_id}")

    for decision_right in organization.decision_rights:
        if decision_right.holder_role not in entities:
            raise DataValidationError(f"Unknown decision-right role: {decision_right.holder_role}")
        if decision_right.holder_team not in entities:
            raise DataValidationError(f"Unknown decision-right team: {decision_right.holder_team}")


def load_request(path: str | Path) -> HumanRequest:
    """Load the human request document before normalization."""
    raw = load_yaml(Path(path)).get("request", {})
    system_terms: list[str] = []
    for reference in raw.get("system_refs", []):
        if isinstance(reference, dict) and "unresolved" in reference:
            system_terms.append(str(reference["unresolved"]))
        else:
            system_terms.append(str(reference))
    return HumanRequest(
        request_id=raw["id"],
        text=raw["text"],
        account_id=raw["account_id"],
        system_terms=system_terms,
        change_type=raw["change_type"],
        requested_outcome=raw["requested_outcome"],
        supplied_facts=raw.get("supplied_facts", {}),
    )
