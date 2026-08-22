"""Deterministic traversal of approved organizational relationships.

The Context Compiler must only traverse relationships explicitly present in
the validated OrganizationModel. This module provides small, pure lookup
helpers over that model; it does not interpret policy or intent.
"""

from __future__ import annotations

from .models import OrganizationModel


def targets(organization: OrganizationModel, source_id: str, relationship_type: str) -> list[str]:
    """Return target IDs reachable from source_id via relationship_type, in
    the order the relationships were declared."""
    return [
        relationship.target_id
        for relationship in organization.relationships
        if relationship.source_id == source_id and relationship.type == relationship_type
    ]


def owner_team_of(organization: OrganizationModel, entity_id: str) -> str | None:
    """Resolve the owning team of an entity via the 'owned_by' relationship."""
    owners = targets(organization, entity_id, "owned_by")
    return owners[0] if owners else None


def capabilities_of(organization: OrganizationModel, team_id: str) -> list[str]:
    """Resolve the capabilities of a team via the 'has_capability' relationship."""
    return targets(organization, team_id, "has_capability")
