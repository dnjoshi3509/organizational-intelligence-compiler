from pathlib import Path

from oic.compilers.context import compile_context
from oic.loader import load_organization, load_request
from oic.models import Intent, OrganizationModel, Policy, RequestIR, canonical_json
from oic.request_normalizer import RequestNormalizer

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data"


def _golden_execute_context():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "salesforce_request.yaml")
    request = RequestNormalizer(organization).normalize(human_request, intent=Intent.EXECUTE)
    context = compile_context(organization, request, Intent.EXECUTE)
    return organization, request, context


def test_golden_execute_context_resolves_entities_and_owners():
    _, _, context = _golden_execute_context()

    assert context.resolved_entities["account"] == ["acct.acme"]
    assert context.resolved_entities["systems"] == ["sys.salesforce", "sys.analytics_platform"]
    assert context.resolved_entities["owner_teams"] == ["team.crm_platform", "team.data_engineering"]
    assert set(context.resolved_entities["capabilities"]) == {
        "cap.data_integration",
        "cap.data_engineering",
    }


def test_golden_execute_context_resolves_policies_and_decision_rights():
    _, _, context = _golden_execute_context()

    assert set(context.applicable_policies) == {
        "pol.production_data_change",
        "pol.security_classification",
    }
    assert set(context.decision_rights) == {
        "decision.architecture_review",
        "decision.security_classification",
    }
    assert "decision.executive_approval" not in context.decision_rights


def test_golden_execute_context_treats_approval_threshold_as_conditional():
    _, _, context = _golden_execute_context()

    assert context.conditional_policies == ["pol.approval_threshold"]
    assert "approval_threshold_unresolved" in context.escalations
    assert "pol.approval_threshold" not in context.applicable_policies


def test_golden_execute_context_identifies_dependencies():
    _, _, context = _golden_execute_context()

    assert context.dependencies == [
        "Salesforce access",
        "data mapping",
        "Analytics Platform integration",
    ]


def test_golden_execute_context_detects_missing_information():
    _, _, context = _golden_execute_context()

    assert set(context.missing_information) == {
        "expected_data_volume",
        "refresh_frequency",
        "security_classification",
        "service_level_requirement",
    }


def test_golden_execute_context_has_provenance_for_owner_and_policy():
    _, _, context = _golden_execute_context()

    owner_trace = [t for t in context.trace if t.item == "owner:sys.salesforce"][0]
    assert owner_trace.path == ["sys.salesforce", "owned_by", "team.crm_platform"]

    policy_trace = [
        t for t in context.trace if t.item == "policy:pol.production_data_change"
    ][0]
    assert policy_trace.path == [
        "pol.production_data_change",
        "applies_to",
        "production_data_pipeline",
    ]
    assert policy_trace.reason == "Production data pipeline changes require architecture review."


def test_compilation_is_deterministic():
    organization, request, first = _golden_execute_context()
    second = compile_context(organization, request, Intent.EXECUTE)

    assert canonical_json(first) == canonical_json(second)


def test_unknown_system_escalates_without_inventing_owner():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "unknown_system_request.yaml")
    request = RequestNormalizer(organization).normalize(human_request, intent=Intent.EXECUTE)

    context = compile_context(organization, request, Intent.EXECUTE)

    assert "unknown_system" in context.escalations
    assert context.missing_information == ["system_identity", "system_owner"]
    assert context.resolved_entities["owner_teams"] == []
    assert "team.crm_platform" not in context.resolved_entities["owner_teams"]


def test_conflicting_policies_escalate():
    organization = OrganizationModel(
        enterprise_id="ent.test",
        enterprise_name="Test",
        entities=[],
        relationships=[],
        policies=[
            Policy(
                id="pol.a",
                name="Policy A",
                applies_to={"change_type": "production_data_pipeline"},
                requirements=[],
                rationale="Architecture review required.",
                contradicts=["pol.b"],
            ),
            Policy(
                id="pol.b",
                name="Policy B",
                applies_to={"change_type": "production_data_pipeline"},
                requirements=[],
                rationale="Architecture review not required.",
            ),
        ],
        decision_rights=[],
        source_snapshot_id="snapshot.test",
    )
    request = RequestIR(
        request_id="req.conflict",
        text="Conflicting policy test.",
        account_id="acct.missing",
        system_refs=[],
        change_type="production_data_pipeline",
        requested_outcome="impact_assessment",
    )

    context = compile_context(organization, request, Intent.EXECUTE)

    assert "policy_conflict" in context.escalations
    assert set(context.applicable_policies) == {"pol.a", "pol.b"}


def test_run_id_is_stable_and_intent_specific():
    organization, request, execute_context = _golden_execute_context()
    decide_context = compile_context(organization, request, Intent.DECIDE)

    assert execute_context.run_id != decide_context.run_id
    assert compile_context(organization, request, Intent.EXECUTE).run_id == execute_context.run_id
