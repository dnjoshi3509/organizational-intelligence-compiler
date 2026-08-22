from pathlib import Path

import pytest

from oic.compilers.context import compile_context
from oic.loader import load_organization, load_request
from oic.models import Intent, canonical_json
from oic.provenance import explain, explain_decision_right
from oic.request_normalizer import RequestNormalizer

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data"


def _compile(intent: Intent):
    organization = load_organization(DATA)
    human_request = load_request(DATA / "requests" / "salesforce_request.yaml")
    request = RequestNormalizer(organization).normalize(human_request, intent=intent)
    return organization, compile_context(organization, request, intent)


def test_owner_derived_traceability_matches_golden_provenance_example():
    """GOLDEN_DATA.md section 21: Salesforce Owner = CRM Platform Team ->
    Source: sys.salesforce -> Relationship: owned_by -> Target: team.crm_platform.
    """
    organization, context = _compile(Intent.EXECUTE)

    explanation = explain(organization, context, "owner:sys.salesforce")

    assert len(explanation.steps) == 1
    step = explanation.steps[0]
    assert step.source_type == "relationship"
    assert step.source_id == "sys.salesforce"
    assert step.path == ["sys.salesforce", "owned_by", "team.crm_platform"]
    assert explanation.terminal_fact == "team.crm_platform"


def test_source_to_context_traceability_for_second_owner():
    organization, context = _compile(Intent.EXECUTE)

    explanation = explain(organization, context, "owner:sys.analytics_platform")

    assert explanation.terminal_fact == "team.data_engineering"
    assert explanation.steps[0].path == [
        "sys.analytics_platform",
        "owned_by",
        "team.data_engineering",
    ]


def test_policy_derived_traceability_answers_why_is_architecture_review_required():
    """GOLDEN_DATA.md section 21 / IMPLEMENTATION_PLAN.md Task 5.2:

        Architecture Review Required
                ↓
        pol.production_data_change
                ↓
        applies_to
                ↓
        production_data_pipeline
    """
    organization, context = _compile(Intent.EXECUTE)

    explanation = explain_decision_right(organization, context, "Architecture Review")

    assert explanation.context_item == "decision_right:decision.architecture_review"
    assert [step.item for step in explanation.steps] == [
        "decision_right:decision.architecture_review",
        "policy:pol.production_data_change",
    ]
    assert explanation.steps[0].source_id == "pol.production_data_change"
    assert explanation.steps[1].path == [
        "pol.production_data_change",
        "applies_to",
        "production_data_pipeline",
    ]
    assert explanation.terminal_fact == "production_data_pipeline"
    assert explanation.reasons == ["Production data pipeline changes require architecture review."]


def test_policy_derived_traceability_by_local_id_matches_by_display_name():
    organization, context = _compile(Intent.EXECUTE)

    by_name = explain_decision_right(organization, context, "Architecture Review")
    by_local_id = explain_decision_right(organization, context, "architecture_review")

    assert canonical_json(by_name) == canonical_json(by_local_id)


def test_security_classification_decision_right_also_traces_to_policy():
    organization, context = _compile(Intent.EXECUTE)

    explanation = explain_decision_right(organization, context, "Security Classification")

    assert [step.item for step in explanation.steps] == [
        "decision_right:decision.security_classification",
        "policy:pol.security_classification",
    ]
    assert explanation.terminal_fact == "production_data_pipeline"


def test_intent_specific_traceability_for_decide_decision_owner():
    organization, context = _compile(Intent.DECIDE)

    explanation = explain(organization, context, "decision_owner")

    assert [step.item for step in explanation.steps] == [
        "decision_owner",
        "conditional_policy:pol.approval_threshold",
    ]
    assert explanation.terminal_fact == "estimated_effort_hours"


def test_intent_specific_traceability_for_decide_risk_classification():
    organization, context = _compile(Intent.DECIDE)

    explanation = explain(organization, context, "risk_classification")

    assert explanation.steps[0].source_type == "derived"
    assert "medium" in explanation.steps[0].reason


def test_intent_specific_traceability_for_explain_benefit_chains_to_ownership():
    organization, context = _compile(Intent.EXPLAIN)

    explanation = explain(organization, context, "benefit:sys.analytics_platform")

    assert [step.item for step in explanation.steps] == [
        "benefit:sys.analytics_platform",
        "owner:sys.analytics_platform",
    ]
    assert explanation.terminal_fact == "team.data_engineering"


def test_intent_specific_traceability_for_execute_handoff():
    organization, context = _compile(Intent.EXECUTE)

    handoff_item = next(
        trace.item for trace in context.trace if trace.item.startswith("handoff:")
    )
    explanation = explain(organization, context, handoff_item)

    assert explanation.steps[0].source_type == "decision_right"


def test_end_to_end_trace_from_derived_item_to_source_organizational_fact():
    """Human Request -> RequestIR -> ContextPackageIR -> intent-specific
    derived item -> source organizational fact/policy/relationship."""
    organization, context = _compile(Intent.EXECUTE)

    # RequestIR -> ContextPackageIR linkage is by construction (request_id
    # is carried through both IRs; see test_request_normalizer.py and
    # test_context_compiler.py for that portion of the chain).
    assert context.request_id == "req.salesforce.analytics_change"

    explanation = explain_decision_right(organization, context, "Architecture Review")

    # The chain terminates at a concrete organizational fact (the change
    # type the policy applies to), not at another compiled artifact.
    assert explanation.terminal_fact == "production_data_pipeline"
    assert explanation.steps[-1].source_type == "policy"


def test_explanation_is_deterministic():
    organization, context = _compile(Intent.EXECUTE)

    first = explain_decision_right(organization, context, "Architecture Review")
    second = explain_decision_right(organization, context, "Architecture Review")

    assert canonical_json(first) == canonical_json(second)


def test_explanation_raises_for_unknown_item():
    organization, context = _compile(Intent.EXECUTE)

    with pytest.raises(LookupError):
        explain(organization, context, "no_such_item")

    with pytest.raises(LookupError):
        explain_decision_right(organization, context, "Not A Real Decision Right")


def test_explain_rejects_mismatched_snapshot():
    organization, context = _compile(Intent.EXECUTE)
    mismatched = context.model_copy(update={"source_snapshot_id": "snapshot.other"})

    with pytest.raises(ValueError):
        explain(organization, mismatched, "owner:sys.salesforce")
