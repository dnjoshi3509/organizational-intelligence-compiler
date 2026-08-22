import inspect
from pathlib import Path

from oic.compilers.context import compile_context
from oic.compilers.execution import compile_execution
from oic.loader import load_organization, load_request
from oic.models import Intent, canonical_json
from oic.request_normalizer import RequestNormalizer
from oic.runtime.stub import StubRuntime
from oic.work_products import (
    ARCHITECTURE,
    DECISION_RECORD,
    REQUIREMENTS,
    TEST_CASES,
    TEST_RESULTS,
    compile_work_products,
)

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data"


def _run_golden():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "salesforce_request.yaml")
    request = RequestNormalizer(organization).normalize(human_request, intent=Intent.EXECUTE)
    context = compile_context(organization, request, Intent.EXECUTE)
    execution = compile_execution(context)
    result = StubRuntime().run(context, execution)
    return context, execution, result.assessment


def _run_unknown_system():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "unknown_system_request.yaml")
    request = RequestNormalizer(organization).normalize(human_request, intent=Intent.EXECUTE)
    context = compile_context(organization, request, Intent.EXECUTE)
    execution = compile_execution(context)
    result = StubRuntime().run(context, execution)
    return context, execution, result.assessment


def _by_type(work_products, work_type):
    return next(wp for wp in work_products if wp.type == work_type)


def test_all_five_work_products_are_generated():
    context, execution, assessment = _run_golden()

    work_products = compile_work_products(context, execution, assessment)

    assert {wp.type for wp in work_products} == {
        REQUIREMENTS,
        ARCHITECTURE,
        TEST_CASES,
        TEST_RESULTS,
        DECISION_RECORD,
    }
    assert len(work_products) == 5


def test_requirements_contains_golden_facts():
    context, execution, assessment = _run_golden()
    requirements = _by_type(compile_work_products(context, execution, assessment), REQUIREMENTS)

    data = requirements.data
    assert data["objective"] == "assess_and_route_change"
    assert set(data["affected_systems"]) == {"sys.salesforce", "sys.analytics_platform"}
    assert set(data["required_information"]) == {
        "expected_data_volume",
        "refresh_frequency",
        "security_classification",
        "service_level_requirement",
    }
    assert "pol.production_data_change" in data["applicable_policies"]
    assert "pol.security_classification" in data["applicable_policies"]
    assert any("data volume must be known" in c for c in data["acceptance_conditions"])
    assert any("refresh frequency must be known" in c for c in data["acceptance_conditions"])
    assert any("security classification must be known" in c for c in data["acceptance_conditions"])
    assert any("service level requirement must be known" in c for c in data["acceptance_conditions"])


def test_architecture_contains_golden_ownership_mapping():
    context, execution, assessment = _run_golden()
    architecture = _by_type(compile_work_products(context, execution, assessment), ARCHITECTURE)

    data = architecture.data
    assert data["ownership"] == {
        "sys.salesforce": "team.crm_platform",
        "sys.analytics_platform": "team.data_engineering",
    }
    assert data["governance_ownership"] == {
        "decision.architecture_review": "team.enterprise_architecture",
        "decision.security_classification": "team.enterprise_architecture",
    }
    assert set(data["capabilities"]) == {"cap.data_integration", "cap.data_engineering"}
    assert data["impact_chain"] == context.dependencies


def test_architecture_does_not_invent_unresolved_systems():
    """The golden narrative mentions a 'Data Integration Platform' hop, but
    that system was never referenced by the request and never resolved into
    ContextPackageIR -- the Architecture work product must not fabricate it.
    """
    context, execution, assessment = _run_golden()
    architecture = _by_type(compile_work_products(context, execution, assessment), ARCHITECTURE)

    assert "sys.data_integration_platform" not in architecture.data["affected_systems"]
    assert "sys.data_integration_platform" not in architecture.data["ownership"]


def test_test_cases_have_required_structure_and_traceability():
    context, execution, assessment = _run_golden()
    test_case_wp = _by_type(compile_work_products(context, execution, assessment), TEST_CASES)

    cases = test_case_wp.data["test_cases"]
    assert len(cases) >= 5  # GOLDEN_DATA.md section 20 states these are minimum examples
    for case in cases:
        assert case["id"].startswith("TEST-")
        assert case["objective"]
        assert "preconditions" in case
        assert "inputs" in case
        assert case["expected_outcome"]
        assert "trace_ref" in case

    connectivity_ids = {c["id"] for c in cases if c["category"] == "connectivity"}
    assert len(connectivity_ids) == 2  # both resolved systems
    missing_info_objectives = {c["objective"] for c in cases if c["category"] == "missing_information"}
    assert any("refresh frequency" in o for o in missing_info_objectives)
    assert any("security classification" in o for o in missing_info_objectives)


def test_test_results_reflect_actual_runtime_execution():
    context, execution, assessment = _run_golden()
    work_products = compile_work_products(context, execution, assessment)
    test_cases = _by_type(work_products, TEST_CASES).data["test_cases"]
    test_results = _by_type(work_products, TEST_RESULTS)

    assert test_results.data["assessment_performed"] is True
    results_by_id = {r["test_id"]: r for r in test_results.data["results"]}
    assert set(results_by_id) == {c["id"] for c in test_cases}

    for case in test_cases:
        result = results_by_id[case["id"]]
        if case["category"] == "missing_information":
            assert result["status"] == "FAIL"
        else:
            assert result["status"] == "PASS"


def test_escalated_run_does_not_manufacture_passing_results():
    context, execution, assessment = _run_unknown_system()
    assert assessment.escalation_status == "escalation_required"
    work_products = compile_work_products(context, execution, assessment)
    test_results = _by_type(work_products, TEST_RESULTS)

    assert test_results.data["assessment_performed"] is False
    for result in test_results.data["results"]:
        assert result["status"] == "NOT_RUN"
        assert result["status"] != "PASS"


def test_decision_record_contains_golden_conditions_and_status():
    context, execution, assessment = _run_golden()
    decision_record = _by_type(compile_work_products(context, execution, assessment), DECISION_RECORD)

    data = decision_record.data
    assert data["decision"] == "conditional_approval"
    assert set(data["conditions"]) == {
        "architecture review",
        "security classification",
        "missing data characteristics",
    }
    assert data["recommendation"] == assessment.recommended_next_action
    assert data["escalation_status"] == "information_required"
    assert data["unresolved_information"] == assessment.missing_information


def test_decision_record_reflects_escalation_required_state():
    context, execution, assessment = _run_unknown_system()
    decision_record = _by_type(compile_work_products(context, execution, assessment), DECISION_RECORD)

    assert decision_record.data["decision"] == "escalation_required"
    assert decision_record.data["recommendation"] == "request_clarification"
    assert decision_record.status == "escalation_required"


def test_work_products_carry_forward_existing_trace_not_a_new_provenance_system():
    context, execution, assessment = _run_golden()
    work_products = compile_work_products(context, execution, assessment)

    for wp in work_products:
        assert wp.provenance  # non-empty: traceability exists
        for trace_item in wp.provenance:
            assert trace_item in context.trace or trace_item in assessment.trace
        assert wp.upstream_ir_ids == [context.run_id]


def test_test_case_trace_ref_points_to_real_context_trace_item():
    context, execution, assessment = _run_golden()
    test_cases = _by_type(
        compile_work_products(context, execution, assessment), TEST_CASES
    ).data["test_cases"]

    trace_items = {t.item for t in context.trace}
    referenced = [c["trace_ref"] for c in test_cases if c["trace_ref"] is not None]
    assert referenced
    for ref in referenced:
        assert ref in trace_items


def test_work_product_generation_is_deterministic():
    context, execution, assessment = _run_golden()

    first = compile_work_products(context, execution, assessment)
    second = compile_work_products(context, execution, assessment)

    assert canonical_json(first) == canonical_json(second)


def test_work_product_generation_does_not_require_organization_model():
    parameters = inspect.signature(compile_work_products).parameters
    assert "organization" not in parameters
    for annotation in (p.annotation for p in parameters.values()):
        assert "OrganizationModel" not in str(annotation)
