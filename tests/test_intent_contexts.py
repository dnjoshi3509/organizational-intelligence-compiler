from pathlib import Path

from oic.compilers.context import compile_context
from oic.context_comparison import compare_contexts
from oic.loader import load_organization, load_request
from oic.models import Intent, canonical_json
from oic.request_normalizer import RequestNormalizer

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data"


def _compile_all_intents():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "salesforce_request.yaml")
    normalizer = RequestNormalizer(organization)
    contexts = {
        intent: compile_context(organization, normalizer.normalize(human_request, intent=intent), intent)
        for intent in (Intent.EXECUTE, Intent.DECIDE, Intent.EXPLAIN)
    }
    return organization, contexts


def test_execute_context_is_execution_oriented():
    _, contexts = _compile_all_intents()
    payload = contexts[Intent.EXECUTE].payload

    assert payload.intent == Intent.EXECUTE
    assert payload.accountable_owners == ["team.crm_platform", "team.data_engineering"]
    assert "route_to_team" in payload.required_actions
    assert "request_missing_information" in payload.required_actions
    assert payload.dependencies == [
        "Salesforce access",
        "data mapping",
        "Analytics Platform integration",
    ]
    assert payload.required_information == [
        "expected_data_volume",
        "refresh_frequency",
        "security_classification",
        "service_level_requirement",
    ]
    assert "approval_threshold_unresolved" in payload.escalations
    assert any("architecture_review" in handoff for handoff in payload.handoffs)


def test_decide_context_is_decision_oriented():
    _, contexts = _compile_all_intents()
    payload = contexts[Intent.DECIDE].payload

    assert payload.intent == Intent.DECIDE
    assert payload.business_objective
    assert payload.risk == "medium"
    assert payload.decision_owner == "decision.executive_approval"
    assert set(payload.approval_conditions) == {"architecture_review", "security_classification"}
    assert payload.recommendation == "conditional_approval_pending_information_and_reviews"
    assert payload.missing_information == [
        "expected_data_volume",
        "refresh_frequency",
        "security_classification",
        "service_level_requirement",
    ]


def test_decide_context_omits_delivery_level_detail():
    _, contexts = _compile_all_intents()
    payload = contexts[Intent.DECIDE].payload

    # DecideContext's schema itself has no delivery-level fields (handoffs,
    # allowed/prohibited actions, required_actions); this is what "must not
    # be polluted with unnecessary delivery-level detail" means structurally.
    decide_fields = set(payload.model_dump(mode="json").keys())
    assert "handoffs" not in decide_fields
    assert "allowed_actions" not in decide_fields
    assert "required_actions" not in decide_fields


def test_explain_context_is_communication_oriented():
    _, contexts = _compile_all_intents()
    payload = contexts[Intent.EXPLAIN].payload

    assert payload.intent == Intent.EXPLAIN
    assert set(payload.audience) == {"client", "account_team"}
    assert payload.change_description == "Add Salesforce data to Analytics Platform."
    assert payload.affected_systems == ["sys.salesforce", "sys.analytics_platform"]
    assert "expanded analytics coverage" in payload.expected_benefits
    assert "improved availability of Salesforce information" in payload.expected_benefits
    assert set(payload.risks) == {
        "security classification",
        "integration complexity",
        "architecture review requirement",
    }
    assert "Salesforce access can be provided" in payload.assumptions
    assert payload.next_steps == [
        "collect missing information",
        "complete impact assessment",
        "perform architecture review",
        "confirm estimate",
    ]
    assert payload.status


def test_three_intent_payloads_are_materially_different():
    _, contexts = _compile_all_intents()
    execute = contexts[Intent.EXECUTE].payload
    decide = contexts[Intent.DECIDE].payload
    explain = contexts[Intent.EXPLAIN].payload

    # Not the same object with a different label: different schema types...
    assert type(execute) is not type(decide)
    assert type(decide) is not type(explain)

    # ...and different field sets (structurally different payloads).
    execute_fields = set(execute.model_dump(mode="json").keys())
    decide_fields = set(decide.model_dump(mode="json").keys())
    explain_fields = set(explain.model_dump(mode="json").keys())
    assert execute_fields != decide_fields
    assert decide_fields != explain_fields
    assert execute_fields != explain_fields

    # ...and different serialized content.
    assert canonical_json(execute) != canonical_json(decide)
    assert canonical_json(decide) != canonical_json(explain)
    assert canonical_json(execute) != canonical_json(explain)


def test_common_facts_are_shared_across_intents():
    _, contexts = _compile_all_intents()

    for field in (
        "source_snapshot_id",
        "request_id",
        "resolved_entities",
        "applicable_policies",
        "conditional_policies",
        "decision_rights",
        "dependencies",
        "missing_information",
        "escalations",
    ):
        values = {
            canonical_json(getattr(context, field)) for context in contexts.values()
        }
        assert len(values) == 1, f"expected '{field}' to be common across intents, got {values}"


def test_compilation_is_deterministic_per_intent():
    organization, contexts = _compile_all_intents()
    human_request = load_request(DATA / "requests" / "salesforce_request.yaml")
    normalizer = RequestNormalizer(organization)

    for intent, first in contexts.items():
        request = normalizer.normalize(human_request, intent=intent)
        second = compile_context(organization, request, intent)
        assert canonical_json(first) == canonical_json(second)


def test_run_id_differs_by_intent_but_source_snapshot_id_does_not():
    _, contexts = _compile_all_intents()

    run_ids = {intent: context.run_id for intent, context in contexts.items()}
    assert len(set(run_ids.values())) == 3

    snapshot_ids = {context.source_snapshot_id for context in contexts.values()}
    assert len(snapshot_ids) == 1


def test_provenance_exists_for_intent_specific_derived_items():
    _, contexts = _compile_all_intents()

    decide_trace_items = {t.item for t in contexts[Intent.DECIDE].trace}
    assert "decision_owner" in decide_trace_items
    assert "risk_classification" in decide_trace_items

    explain_trace_items = {t.item for t in contexts[Intent.EXPLAIN].trace}
    assert "audience" in explain_trace_items
    assert any(item.startswith("benefit:") for item in explain_trace_items)

    execute_trace_items = {t.item for t in contexts[Intent.EXECUTE].trace}
    assert any(item.startswith("handoff:") for item in execute_trace_items)


def test_missing_information_and_escalation_are_consistent_across_intents():
    _, contexts = _compile_all_intents()

    for context in contexts.values():
        assert set(context.missing_information) == {
            "expected_data_volume",
            "refresh_frequency",
            "security_classification",
            "service_level_requirement",
        }
        assert "approval_threshold_unresolved" in context.escalations


def test_unknown_system_escalation_is_reflected_in_each_intent_payload():
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "unknown_system_request.yaml")
    normalizer = RequestNormalizer(organization)

    for intent in (Intent.EXECUTE, Intent.DECIDE, Intent.EXPLAIN):
        request = normalizer.normalize(human_request, intent=intent)
        context = compile_context(organization, request, intent)
        assert "unknown_system" in context.escalations
        assert context.missing_information == ["system_identity", "system_owner"]
        if intent is Intent.EXPLAIN:
            assert context.payload.status == "escalated"


def test_compare_contexts_excludes_run_id_from_semantic_differences():
    _, contexts = _compile_all_intents()
    comparison = compare_contexts(contexts)

    assert "run_id" not in comparison["common_fields"]
    assert "run_id" not in comparison["intent_specific_fields"]["execute"]
    assert set(comparison["run_ids"]) == {"execute", "decide", "explain"}
    assert len(set(comparison["run_ids"].values())) == 3


def test_compare_contexts_identifies_common_and_intent_specific_fields():
    _, contexts = _compile_all_intents()
    comparison = compare_contexts(contexts)

    assert comparison["identity"]["request_id"] == "req.salesforce.analytics_change"
    assert "applicable_policies" in comparison["common_fields"]
    assert "decision_rights" in comparison["common_fields"]

    assert "payload" in comparison["intent_specific_fields"]["execute"]
    assert "payload" in comparison["intent_specific_fields"]["decide"]
    assert "payload" in comparison["intent_specific_fields"]["explain"]
    assert "objective" in comparison["intent_specific_fields"]["execute"]

    assert comparison["payload_field_status"]["decide"]["expected_value"] == "empty"
    assert comparison["payload_field_status"]["execute"]["required_actions"] == "populated"


def test_comparison_is_deterministic():
    _, contexts = _compile_all_intents()
    first = compare_contexts(contexts)
    second = compare_contexts(contexts)

    assert canonical_json(first) == canonical_json(second)
