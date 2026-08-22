from oic.models import (
    ContextPackageIR,
    DecideContext,
    ExecuteContext,
    ExplainContext,
    Intent,
    canonical_json,
)


def test_intent_payloads_are_discriminated_by_intent():
    execute = ContextPackageIR(
        run_id="run.1",
        source_snapshot_id="snapshot.1",
        request_id="req.1",
        intent=Intent.EXECUTE,
        objective="assess_and_route_change",
        payload=ExecuteContext(required_actions=["route_to_team"]),
    )
    decide = ContextPackageIR(
        run_id="run.2",
        source_snapshot_id="snapshot.1",
        request_id="req.1",
        intent=Intent.DECIDE,
        objective="determine_whether_change_should_proceed",
        payload=DecideContext(business_objective="add data"),
    )
    explain = ContextPackageIR(
        run_id="run.3",
        source_snapshot_id="snapshot.1",
        request_id="req.1",
        intent=Intent.EXPLAIN,
        objective="explain_change_to_stakeholder",
        payload=ExplainContext(
            summary="A change is being evaluated.",
            change_description="Add Salesforce data.",
            status="under_review",
        ),
    )

    assert execute.payload.intent == Intent.EXECUTE
    assert decide.payload.intent == Intent.DECIDE
    assert explain.payload.intent == Intent.EXPLAIN
    assert execute.payload != decide.payload


def test_canonical_json_normalizes_only_unordered_collections():
    left = {
        "capabilities": ["cap.z", "cap.a"],
        "instructions": ["first", "second"],
        "nested": {"y": 2, "x": 1},
    }
    right = {
        "capabilities": ["cap.a", "cap.z"],
        "instructions": ["first", "second"],
        "nested": {"x": 1, "y": 2},
    }
    reordered_ordered_list = {
        **right,
        "instructions": ["second", "first"],
    }

    assert canonical_json(left) == canonical_json(right)
    assert canonical_json(left) != canonical_json(reordered_ordered_list)
