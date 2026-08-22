from pathlib import Path

import pytest

from oic.loader import DataValidationError, load_organization, load_request


ROOT = Path(__file__).parents[1]
DATA = ROOT / "data"


def test_acme_loads_with_golden_entities_and_relationships():
    organization = load_organization(DATA)
    entity_ids = {entity.id for entity in organization.entities}

    assert organization.enterprise_id == "ent.acme"
    assert organization.enterprise_name == "ACME"
    assert len(organization.entities) == 24
    assert len(organization.relationships) == 14
    assert {"sys.salesforce", "sys.analytics_platform"} <= entity_ids
    assert {"team.crm_platform", "team.data_engineering"} <= entity_ids
    assert organization.source_snapshot_id.startswith("snapshot.")


def test_all_golden_policy_and_decision_right_references_resolve():
    organization = load_organization(DATA)
    ids = {entity.id for entity in organization.entities}
    ids |= {right.id for right in organization.decision_rights}

    assert {policy.id for policy in organization.policies} == {
        "pol.production_data_change",
        "pol.security_classification",
        "pol.approval_threshold",
    }
    for policy in organization.policies:
        for requirement in policy.requirements:
            assert requirement in ids
    for right in organization.decision_rights:
        assert right.holder_role in ids
        assert right.holder_team in ids


def test_golden_request_document_loads_before_normalization():
    request = load_request(DATA / "requests" / "salesforce_request.yaml")

    assert request.request_id == "req.salesforce.analytics_change"
    assert request.system_terms == ["sys.salesforce", "sys.analytics_platform"]
    assert request.supplied_facts == {}


def test_unknown_system_is_preserved_in_human_request():
    request = load_request(DATA / "requests" / "unknown_system_request.yaml")

    assert request.system_terms == ["XYZ Data Source"]


def test_invalid_relationship_reference_is_rejected(tmp_path):
    for filename in ("ontology.yaml", "organization.yaml", "policies.yaml"):
        source = DATA / filename
        (tmp_path / filename).write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    organization_path = tmp_path / "organization.yaml"
    content = organization_path.read_text(encoding="utf-8")
    organization_path.write_text(
        content.replace("target_id: team.crm_platform\n", "target_id: team.missing\n", 1),
        encoding="utf-8",
    )

    with pytest.raises(DataValidationError, match="does not resolve"):
        load_organization(tmp_path)
