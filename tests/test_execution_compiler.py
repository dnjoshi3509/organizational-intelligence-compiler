import inspect
from pathlib import Path

import pytest

from oic.compilers.context import compile_context
from oic.compilers.execution import (
    DEFAULT_EXECUTION_PATTERN_CONFIG,
    ESCALATION_RULES,
    REQUIRED_INPUTS,
    compile_execution,
)
from oic.loader import load_organization, load_request
from oic.models import (
    AssessmentResultIR,
    ContextPackageIR,
    Intent,
    OrganizationModel,
    Policy,
    RequestIR,
    canonical_json,
)
from oic.request_normalizer import RequestNormalizer

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data"


def _golden_execute_context() -> ContextPackageIR:
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "salesforce_request.yaml")
    request = RequestNormalizer(organization).normalize(human_request, intent=Intent.EXECUTE)
    return compile_context(organization, request, Intent.EXECUTE)


def _unknown_system_execute_context() -> ContextPackageIR:
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "unknown_system_request.yaml")
    request = RequestNormalizer(organization).normalize(human_request, intent=Intent.EXECUTE)
    return compile_context(organization, request, Intent.EXECUTE)


def _conflicting_policy_execute_context() -> ContextPackageIR:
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
        intent=Intent.EXECUTE,
    )
    return compile_context(organization, request, Intent.EXECUTE)


def test_execution_spec_is_generated_from_context_package():
    context = _golden_execute_context()

    spec = compile_execution(context)

    assert isinstance(spec, type(spec))
    assert spec.run_id == context.run_id
    assert spec.source_snapshot_id == context.source_snapshot_id


def test_role_and_objective_are_explicit():
    context = _golden_execute_context()

    spec = compile_execution(context)

    assert spec.role == "Change Assessment Agent"
    assert spec.objective == "assess_and_route_change"
    assert spec.objective == context.objective


def test_required_inputs_are_explicit():
    context = _golden_execute_context()

    spec = compile_execution(context)

    assert spec.input_requirements == list(REQUIRED_INPUTS)
    assert spec.input_requirements == [
        "request",
        "owner",
        "applicable_policies",
        "decision_rights",
        "required_information",
    ]


def test_allowed_actions_are_explicit_for_golden_request():
    context = _golden_execute_context()

    spec = compile_execution(context)

    assert spec.allowed_actions == ["create_assessment", "route_to_team", "request_information"]


def test_prohibited_actions_are_explicit():
    context = _golden_execute_context()

    spec = compile_execution(context)

    assert spec.prohibited_actions == ["approve_production_change"]
    assert "approve_production_change" not in spec.allowed_actions


def test_escalation_rules_are_explicit():
    context = _golden_execute_context()

    spec = compile_execution(context)

    assert spec.escalation_rules == list(ESCALATION_RULES)
    assert "if_policy_conflict" in spec.escalation_rules
    assert "if_prohibited_action_requested" in spec.escalation_rules


def test_success_criteria_are_explicit_and_machine_readable():
    context = _golden_execute_context()

    spec = compile_execution(context)

    assert spec.success_criteria == [
        "request_classified",
        "applicable_policies_identified",
        "missing_information_identified",
        "owner_identified",
        "approval_path_identified",
        "escalation_documented",
    ]
    for criterion in spec.success_criteria:
        assert " " not in criterion  # machine-readable tokens, not prose


def test_output_schema_is_explicit_and_matches_assessment_result_ir():
    context = _golden_execute_context()

    spec = compile_execution(context)

    assert spec.output_schema
    assert spec.output_schema["title"] == "AssessmentResultIR"
    assert spec.output_schema == AssessmentResultIR.model_json_schema()


def test_execution_compiler_does_not_require_organization_model():
    parameters = inspect.signature(compile_execution).parameters
    assert "organization" not in parameters

    for annotation in (p.annotation for p in parameters.values()):
        assert "OrganizationModel" not in str(annotation)

    # And functionally: no organization object is passed at all.
    context = _golden_execute_context()
    spec = compile_execution(context, DEFAULT_EXECUTION_PATTERN_CONFIG)
    assert spec is not None


def test_execution_spec_is_deterministic():
    context = _golden_execute_context()

    first = compile_execution(context)
    second = compile_execution(context)

    assert canonical_json(first) == canonical_json(second)


def test_unknown_system_context_restricts_allowed_actions_and_success_criteria():
    context = _unknown_system_execute_context()
    assert "unknown_system" in context.escalations

    spec = compile_execution(context)

    assert "create_assessment" not in spec.allowed_actions
    assert spec.allowed_actions == ["route_to_team", "request_information"]
    assert "owner_identified" not in spec.success_criteria
    assert "escalation_documented" in spec.success_criteria
    assert any(t.item == "allowed_actions_restricted" for t in spec.trace)
    assert any(t.item == "success_criteria_owner_identified_omitted" for t in spec.trace)


def test_policy_conflict_context_restricts_allowed_actions_and_approval_path():
    context = _conflicting_policy_execute_context()
    assert "policy_conflict" in context.escalations

    spec = compile_execution(context)

    assert "create_assessment" not in spec.allowed_actions
    assert "approval_path_identified" not in spec.success_criteria
    assert "escalation_documented" in spec.success_criteria
    assert any(t.item == "success_criteria_approval_path_identified_omitted" for t in spec.trace)


def test_missing_information_alone_does_not_block_assessment():
    # The golden request has missing_information but no unknown_system or
    # policy_conflict escalation, so create_assessment must remain allowed.
    context = _golden_execute_context()
    assert context.missing_information
    assert "unknown_system" not in context.escalations
    assert "policy_conflict" not in context.escalations

    spec = compile_execution(context)

    assert "create_assessment" in spec.allowed_actions


def test_non_execute_intent_is_rejected_rather_than_fabricated():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "salesforce_request.yaml")
    normalizer = RequestNormalizer(organization)

    for intent in (Intent.DECIDE, Intent.EXPLAIN):
        request = normalizer.normalize(human_request, intent=intent)
        context = compile_context(organization, request, intent)
        with pytest.raises(ValueError):
            compile_execution(context)
