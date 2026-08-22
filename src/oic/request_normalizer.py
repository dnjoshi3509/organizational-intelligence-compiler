"""Deterministic conversion from human requests to RequestIR."""

from __future__ import annotations

from .models import HumanRequest, Intent, OrganizationModel, RequestIR


_CHANGE_TYPE_ALIASES = {
    "production data pipeline": "production_data_pipeline",
    "production data pipeline change": "production_data_pipeline",
    "production_data_pipeline": "production_data_pipeline",
}

_REQUESTED_OUTCOME_ALIASES = {
    "impact assessment and estimate": "impact_assessment_and_estimate",
    "impact_assessment_and_estimate": "impact_assessment_and_estimate",
    "impact assessment": "impact_assessment",
    "impact_assessment": "impact_assessment",
}


class RequestNormalizer:
    """Resolve only facts supported by the validated organization model."""

    def __init__(self, organization: OrganizationModel):
        self.organization = organization
        self._entities_by_id = {entity.id: entity for entity in organization.entities}
        self._names_to_ids = {
            entity.name.casefold(): entity.id for entity in organization.entities
        }

    def normalize(
        self,
        request: HumanRequest,
        *,
        intent: Intent | None = None,
    ) -> RequestIR:
        resolved_systems: list[str] = []
        unresolved_entities: list[str] = []
        for term in request.system_terms:
            resolved_id = self._resolve_system(term)
            if resolved_id is None:
                unresolved_entities.append(term)
            else:
                resolved_systems.append(resolved_id)

        return RequestIR(
            request_id=request.request_id,
            text=request.text,
            account_id=request.account_id,
            system_refs=_unique_in_order(resolved_systems),
            change_type=_canonical_change_type(request.change_type),
            requested_outcome=_canonical_requested_outcome(request.requested_outcome),
            supplied_facts=dict(request.supplied_facts),
            intent=intent,
            unresolved_entities=_unique_in_order(unresolved_entities),
        )

    def _resolve_system(self, term: str) -> str | None:
        if term in self._entities_by_id:
            entity = self._entities_by_id[term]
            if entity.type in {"system", "platform"}:
                return entity.id
            return None
        entity_id = self._names_to_ids.get(term.casefold())
        if entity_id is None:
            return None
        entity = self._entities_by_id[entity_id]
        return entity.id if entity.type in {"system", "platform"} else None


def _canonical_change_type(value: str) -> str:
    return _CHANGE_TYPE_ALIASES.get(value.casefold(), value)


def _canonical_requested_outcome(value: str) -> str:
    return _REQUESTED_OUTCOME_ALIASES.get(value.casefold(), value)


def _unique_in_order(values: list[str]) -> list[str]:
    return list(dict.fromkeys(values))
