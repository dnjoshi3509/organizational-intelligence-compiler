import inspect
from pathlib import Path

from oic.compilers.context import compile_context
from oic.compilers.execution import compile_execution
from oic.compilers.presentation import (
    ARCHITECTURE,
    DECISION_RECORD,
    EXECUTIVE_SUMMARY,
    REQUIREMENTS,
    TEST_CASES,
    TEST_RESULTS,
    TRACEABILITY,
    compile_presentation,
)
from oic.loader import load_organization, load_request
from oic.models import Intent, canonical_json
from oic.request_normalizer import RequestNormalizer
from oic.runtime.stub import StubRuntime
from oic.work_products import compile_work_products

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data"

ALL_ARTIFACT_TYPES = {
    REQUIREMENTS,
    ARCHITECTURE,
    TEST_CASES,
    TEST_RESULTS,
    DECISION_RECORD,
    EXECUTIVE_SUMMARY,
    TRACEABILITY,
}


def _run(request_filename: str):
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / request_filename)
    request = RequestNormalizer(organization).normalize(human_request, intent=Intent.EXECUTE)
    context = compile_context(organization, request, Intent.EXECUTE)
    execution = compile_execution(context)
    result = StubRuntime().run(context, execution)
    work_products = compile_work_products(context, execution, result.assessment)
    return work_products


def _golden_artifacts():
    return compile_presentation(_run("salesforce_request.yaml"))


def _unknown_system_artifacts():
    return compile_presentation(_run("unknown_system_request.yaml"))


def test_all_required_artifact_types_are_presented():
    artifacts = _golden_artifacts()

    assert set(artifacts) == ALL_ARTIFACT_TYPES
    for artifact_type, artifact in artifacts.items():
        assert artifact.artifact_type == artifact_type
        assert artifact.format == "markdown"
        assert artifact.content.strip()
        assert artifact.upstream_work_product_ids


def test_requirements_artifact_contains_golden_facts():
    artifacts = _golden_artifacts()
    content = artifacts[REQUIREMENTS].content

    assert "sys.salesforce" in content
    assert "sys.analytics_platform" in content
    assert "expected_data_volume" in content
    assert "refresh_frequency" in content
    assert "security_classification" in content
    assert "service_level_requirement" in content
    assert "expected data volume must be known." in content
    assert "pol.production_data_change" in content


def test_architecture_artifact_contains_golden_ownership():
    artifacts = _golden_artifacts()
    content = artifacts[ARCHITECTURE].content

    assert "| sys.salesforce | team.crm_platform |" in content
    assert "| sys.analytics_platform | team.data_engineering |" in content
    assert "| decision.architecture_review | team.enterprise_architecture |" in content
    assert "| decision.security_classification | team.enterprise_architecture |" in content


def test_architecture_artifact_does_not_invent_unresolved_systems():
    artifacts = _golden_artifacts()
    content = artifacts[ARCHITECTURE].content

    assert "sys.data_integration_platform" not in content
    assert "Data Integration Platform" not in content


def test_decision_record_artifact_contains_golden_conditions():
    artifacts = _golden_artifacts()
    content = artifacts[DECISION_RECORD].content

    assert "conditional_approval" in content
    assert "architecture review" in content
    assert "security classification" in content
    assert "missing data characteristics" in content
    assert "information_required" in content


def test_executive_summary_contains_required_elements_and_invents_nothing():
    work_products = _run("salesforce_request.yaml")
    artifacts = compile_presentation(work_products)
    content = artifacts[EXECUTIVE_SUMMARY].content

    # Required elements (Task 9.6).
    assert "assess_and_route_change" in content
    assert "sys.salesforce" in content
    assert "team.crm_platform" in content
    assert "pol.production_data_change" in content
    assert "expected_data_volume" in content
    assert "conditional_approval" in content
    assert "information_required" in content
    assert "request_missing_information_and_begin_architecture_assessment" in content

    # Nothing in the summary should be absent from the underlying work products.
    decision_record = next(wp for wp in work_products if wp.type == DECISION_RECORD)
    assert decision_record.data["decision"] in content
    assert decision_record.data["recommendation"] in content


def test_traceability_artifact_shows_full_chain_to_organizational_fact():
    artifacts = _golden_artifacts()
    content = artifacts[TRACEABILITY].content

    assert "decision_right:decision.architecture_review" in content
    assert "policy:pol.production_data_change" in content
    assert "production_data_pipeline" in content
    assert "owner:sys.salesforce" in content
    assert "team.crm_platform" in content


def test_presentation_consumes_work_products_not_organization_model():
    parameters = inspect.signature(compile_presentation).parameters
    assert list(parameters) == ["work_products"]
    for annotation in (p.annotation for p in parameters.values()):
        assert "OrganizationModel" not in str(annotation)


def test_presentation_functions_do_not_import_organization_model():
    import oic.compilers.presentation as presentation_module

    assert "OrganizationModel" not in dir(presentation_module)


def test_trace_references_in_test_cases_artifact_are_valid():
    work_products = _run("salesforce_request.yaml")
    artifacts = compile_presentation(work_products)
    content = artifacts[TEST_CASES].content

    test_cases_wp = next(wp for wp in work_products if wp.type == TEST_CASES)
    trace_items = {t.item for t in test_cases_wp.provenance}

    for case in test_cases_wp.data["test_cases"]:
        ref = case["trace_ref"]
        if ref is not None:
            assert ref in trace_items
            assert ref in content


def test_presentation_output_is_deterministic():
    work_products = _run("salesforce_request.yaml")

    first = compile_presentation(work_products)
    second = compile_presentation(work_products)

    assert canonical_json({k: v.model_dump() for k, v in first.items()}) == canonical_json(
        {k: v.model_dump() for k, v in second.items()}
    )


def test_escalation_states_are_presented_honestly():
    artifacts = _unknown_system_artifacts()

    assert "escalation_required" in artifacts[EXECUTIVE_SUMMARY].content
    assert "escalation_required" in artifacts[DECISION_RECORD].content

    test_results_content = artifacts[TEST_RESULTS].content
    assert "NOT_RUN" in test_results_content
    assert "PASS" not in test_results_content
    assert "Assessment Performed:** False" in test_results_content


def test_baseline_and_unknown_system_presentations_differ_appropriately():
    golden = _golden_artifacts()
    unknown = _unknown_system_artifacts()

    assert golden[EXECUTIVE_SUMMARY].content != unknown[EXECUTIVE_SUMMARY].content
    assert golden[DECISION_RECORD].content != unknown[DECISION_RECORD].content
    assert golden[TEST_RESULTS].content != unknown[TEST_RESULTS].content

    assert "conditional_approval" in golden[DECISION_RECORD].content
    assert "escalation_required" in unknown[DECISION_RECORD].content
    assert "PASS" in golden[TEST_RESULTS].content
    assert "PASS" not in unknown[TEST_RESULTS].content
