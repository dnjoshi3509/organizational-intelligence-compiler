from pathlib import Path

from oic.loader import load_organization, load_request
from oic.models import HumanRequest, Intent
from oic.request_normalizer import RequestNormalizer


ROOT = Path(__file__).parents[1]
DATA = ROOT / "data"


def test_golden_salesforce_request_compiles_to_request_ir():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "salesforce_request.yaml")
    request_ir = RequestNormalizer(organization).normalize(
        human_request,
        intent=Intent.EXECUTE,
    )

    assert request_ir.request_id == "req.salesforce.analytics_change"
    assert request_ir.system_refs == ["sys.salesforce", "sys.analytics_platform"]
    assert request_ir.change_type == "production_data_pipeline"
    assert request_ir.requested_outcome == "impact_assessment_and_estimate"
    assert request_ir.supplied_facts == {}
    assert request_ir.intent == Intent.EXECUTE
    assert request_ir.unresolved_entities == []


def test_human_system_names_resolve_to_canonical_ids():
    organization = load_organization(DATA)
    human_request = HumanRequest(
        request_id="req.names",
        text="Add Salesforce data to Analytics Platform.",
        account_id="acct.acme",
        system_terms=["Salesforce", "Analytics Platform"],
        change_type="production data pipeline",
        requested_outcome="impact assessment",
        supplied_facts={"refresh_frequency": "daily"},
    )

    request_ir = RequestNormalizer(organization).normalize(human_request)

    assert request_ir.system_refs == ["sys.salesforce", "sys.analytics_platform"]
    assert request_ir.change_type == "production_data_pipeline"
    assert request_ir.requested_outcome == "impact_assessment"
    assert request_ir.supplied_facts == {"refresh_frequency": "daily"}


def test_unknown_system_remains_unresolved_without_invention():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "unknown_system_request.yaml")
    request_ir = RequestNormalizer(organization).normalize(
        human_request,
        intent=Intent.EXECUTE,
    )

    assert request_ir.system_refs == []
    assert request_ir.unresolved_entities == ["XYZ Data Source"]
    assert request_ir.intent == Intent.EXECUTE


def test_normalization_is_deterministic():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "salesforce_request.yaml")
    normalizer = RequestNormalizer(organization)

    first = normalizer.normalize(human_request, intent=Intent.EXPLAIN)
    second = normalizer.normalize(human_request, intent=Intent.EXPLAIN)

    assert first == second
