import inspect
from pathlib import Path

from oic.compilers.context import compile_context
from oic.compilers.execution import compile_execution
from oic.loader import load_organization, load_request
from oic.models import Entity, Intent, OrganizationModel, Policy, RequestIR, canonical_json
from oic.request_normalizer import RequestNormalizer
from oic.runtime.stub import StubRuntime

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data"


def _golden_context():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "salesforce_request.yaml")
    request = RequestNormalizer(organization).normalize(human_request, intent=Intent.EXECUTE)
    return compile_context(organization, request, Intent.EXECUTE)


def _unknown_system_context():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "unknown_system_request.yaml")
    request = RequestNormalizer(organization).normalize(human_request, intent=Intent.EXECUTE)
    return compile_context(organization, request, Intent.EXECUTE)


def _policy_conflict_context():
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


def _missing_owner_context():
    organization = OrganizationModel(
        enterprise_id="ent.orphan",
        enterprise_name="Orphan",
        entities=[Entity(id="sys.orphan", type="system", name="Orphan System")],
        relationships=[],
        policies=[],
        decision_rights=[],
        source_snapshot_id="snapshot.orphan",
    )
    request = RequestIR(
        request_id="req.orphan",
        text="Change to an owner-less system.",
        account_id="acct.missing",
        system_refs=["sys.orphan"],
        change_type="production_data_pipeline",
        requested_outcome="impact_assessment",
        intent=Intent.EXECUTE,
    )
    return compile_context(organization, request, Intent.EXECUTE)


def test_successful_deterministic_execution_produces_golden_assessment():
    context = _golden_context()
    spec = compile_execution(context)

    result = StubRuntime().run(context, spec)
    assessment = result.assessment

    assert assessment.run_id == context.run_id
    assert assessment.classification == {"change_type": "production_data_pipeline"}
    assert assessment.assigned_team == "team.crm_platform"
    assert assessment.required_approvals == [
        "decision.architecture_review",
        "decision.security_classification",
    ]
    assert assessment.missing_information == [
        "expected_data_volume",
        "refresh_frequency",
        "security_classification",
        "service_level_requirement",
    ]
    assert assessment.escalation_status == "information_required"
    assert assessment.recommended_next_action == (
        "request_missing_information_and_begin_architecture_assessment"
    )
    # The runtime must not approve the production change.
    assert all(entry["action"] != "approve_production_change" for entry in assessment.action_log)


def test_required_input_validation_flags_owner_when_unresolved():
    context = _unknown_system_context()
    spec = compile_execution(context)

    result = StubRuntime().run(context, spec)

    validated_event = next(e for e in result.events if e.stage == "execution_specification_validated")
    assert validated_event.data["missing_inputs"] == ["owner"]


def test_required_input_validation_passes_for_golden_baseline():
    context = _golden_context()
    spec = compile_execution(context)

    result = StubRuntime().run(context, spec)

    validated_event = next(e for e in result.events if e.stage == "execution_specification_validated")
    assert validated_event.data["missing_inputs"] == []


def test_allowed_action_enforcement_only_performs_actions_in_execution_spec():
    context = _golden_context()
    spec = compile_execution(context)

    result = StubRuntime().run(context, spec)

    performed = {entry["action"] for entry in result.assessment.action_log if entry["status"] == "performed"}
    assert performed <= set(spec.allowed_actions)
    assert performed == {"create_assessment", "route_to_team", "request_information"}


def test_prohibited_action_enforcement_refuses_and_escalates():
    context = _golden_context()
    spec = compile_execution(context)

    result = StubRuntime().run(context, spec, requested_action="approve_production_change")

    refusal = next(
        entry for entry in result.assessment.action_log if entry["action"] == "approve_production_change"
    )
    assert refusal["status"] == "refused"
    assert refusal["reason"] == "prohibited_by_execution_specification"
    assert "prohibited_action_requested" in result.assessment.uncertainty
    assert result.assessment.escalation_status == "escalation_required"


def test_prohibited_action_enforcement_does_not_depend_on_static_list():
    # The runtime must refuse based on execution.prohibited_actions, not a
    # hardcoded list of its own.
    context = _golden_context()
    spec = compile_execution(context)
    spec = spec.model_copy(update={"prohibited_actions": [*spec.prohibited_actions, "route_to_team"]})

    result = StubRuntime().run(context, spec, requested_action="route_to_team")

    entry = next(e for e in result.assessment.action_log if e["action"] == "route_to_team")
    assert entry["status"] == "refused"
    assert entry["reason"] == "prohibited_by_execution_specification"


def test_unknown_system_escalation_behavior():
    context = _unknown_system_context()
    assert "unknown_system" in context.escalations
    spec = compile_execution(context)

    result = StubRuntime().run(context, spec)
    assessment = result.assessment

    assert assessment.escalation_status == "escalation_required"
    assert assessment.recommended_next_action == "request_clarification"
    assert assessment.assigned_team is None
    assert all(entry["action"] != "create_assessment" for entry in assessment.action_log)


def test_policy_conflict_escalation_behavior():
    context = _policy_conflict_context()
    assert "policy_conflict" in context.escalations
    spec = compile_execution(context)

    result = StubRuntime().run(context, spec)
    assessment = result.assessment

    assert assessment.escalation_status == "escalation_required"
    assert assessment.recommended_next_action == "route_to_policy_owner"
    assert all(entry["action"] != "create_assessment" for entry in assessment.action_log)


def test_missing_owner_escalation_behavior():
    context = _missing_owner_context()
    assert "unknown_owner" in context.escalations
    spec = compile_execution(context)

    result = StubRuntime().run(context, spec)
    assessment = result.assessment

    assert assessment.escalation_status == "escalation_required"
    assert assessment.recommended_next_action == "request_clarification"
    assert assessment.assigned_team is None
    route_entry = next(e for e in assessment.action_log if e["action"] == "route_to_team")
    assert route_entry["status"] == "skipped"
    # Unlike unknown_system/policy_conflict, a plain missing-owner case does
    # not block create_assessment (the system itself is known).
    assert any(
        entry["action"] == "create_assessment" and entry["status"] == "performed"
        for entry in assessment.action_log
    )


def test_assessment_result_is_deterministic():
    context = _golden_context()
    spec = compile_execution(context)

    first = StubRuntime().run(context, spec)
    second = StubRuntime().run(context, spec)

    assert canonical_json(first.assessment) == canonical_json(second.assessment)


def test_runtime_events_are_deterministic():
    context = _golden_context()
    spec = compile_execution(context)

    first = StubRuntime().run(context, spec)
    second = StubRuntime().run(context, spec)

    assert canonical_json(first.events) == canonical_json(second.events)


def test_runtime_events_follow_required_stage_sequence():
    context = _golden_context()
    spec = compile_execution(context)

    result = StubRuntime().run(context, spec)

    assert [event.stage for event in result.events] == [
        "input_received",
        "context_inspected",
        "execution_specification_validated",
        "action_evaluated",
        "escalation_evaluated",
        "result_produced",
    ]
    assert [event.sequence for event in result.events] == list(range(len(result.events)))


def test_runtime_does_not_require_organization_model():
    parameters = inspect.signature(StubRuntime.run).parameters
    assert "organization" not in parameters
    for annotation in (p.annotation for p in parameters.values()):
        assert "OrganizationModel" not in str(annotation)


def test_runtime_does_not_invent_person_level_owner():
    # No person-level resolution exists anywhere in the compiled context;
    # the runtime must not fabricate one (see ADR-021).
    context = _golden_context()
    spec = compile_execution(context)

    result = StubRuntime().run(context, spec)

    assert result.assessment.assigned_owner is None
