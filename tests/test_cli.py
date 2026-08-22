import inspect
from pathlib import Path

import pytest

from oic import cli
from oic.models import Intent, canonical_json

ROOT = Path(__file__).parents[1]
DATA = ROOT / "data"
CHANGED = ROOT / "examples" / "changed"
GOLDEN_REQUEST = DATA / "requests" / "salesforce_request.yaml"
UNKNOWN_REQUEST = DATA / "requests" / "unknown_system_request.yaml"


# ---------------------------------------------------------------------------
# Successful end-to-end run
# ---------------------------------------------------------------------------


def test_run_pipeline_executes_all_stages_for_execute_intent():
    payload = cli.run_pipeline(DATA, GOLDEN_REQUEST, Intent.EXECUTE)

    assert payload["stages_completed"] == list(cli.PIPELINE_STAGES)
    assert payload["context"].objective == "assess_and_route_change"
    assert payload["assessment"].escalation_status == "information_required"
    assert len(payload["work_products"]) == 5
    assert "executive_summary" in payload["artifacts"]
    assert "traceability" in payload["artifacts"]


def test_run_pipeline_stops_after_context_for_non_execute_intent():
    for intent in (Intent.DECIDE, Intent.EXPLAIN):
        payload = cli.run_pipeline(DATA, GOLDEN_REQUEST, intent)

        assert payload["stages_completed"] == ["RequestIR", "Context Compiler"]
        assert "execution" not in payload
        assert "assessment" not in payload
        assert "work_products" not in payload
        assert "artifacts" not in payload
        assert "note" in payload
        assert intent.value in payload["note"]


def test_cli_run_command_end_to_end(capsys):
    exit_code = cli.main(
        ["run", "--data-dir", str(DATA), "--request", str(GOLDEN_REQUEST), "--intent", "execute"]
    )

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "[x] RequestIR" in captured.out
    assert "[x] Context Compiler" in captured.out
    assert "[x] Execution Compiler" in captured.out
    assert "[x] Runtime" in captured.out
    assert "[x] Work Products" in captured.out
    assert "[x] Presentation Compiler" in captured.out
    assert "Executive Summary" in captured.out
    assert "team.crm_platform" in captured.out


def test_cli_run_command_json_output_is_parseable(capsys):
    exit_code = cli.main(
        [
            "run",
            "--data-dir",
            str(DATA),
            "--request",
            str(GOLDEN_REQUEST),
            "--intent",
            "execute",
            "--json",
        ]
    )

    captured = capsys.readouterr()
    assert exit_code == 0
    json_line = captured.out.strip().splitlines()[-1]
    import json

    payload = json.loads(json_line)
    assert payload["context"]["objective"] == "assess_and_route_change"
    assert payload["assessment"]["escalation_status"] == "information_required"


# ---------------------------------------------------------------------------
# Execute / Decide / Explain comparison
# ---------------------------------------------------------------------------


def test_compare_intents_produces_materially_different_contexts():
    payload = cli.compare_intents(DATA, GOLDEN_REQUEST)

    contexts = payload["contexts"]
    assert set(contexts) == {Intent.EXECUTE, Intent.DECIDE, Intent.EXPLAIN}
    assert contexts[Intent.EXECUTE].objective != contexts[Intent.DECIDE].objective
    assert contexts[Intent.DECIDE].objective != contexts[Intent.EXPLAIN].objective

    comparison = payload["comparison"]
    assert "applicable_policies" in comparison["common_fields"]
    assert "payload" in comparison["intent_specific_fields"]["execute"]


def test_cli_compare_intents_command(capsys):
    exit_code = cli.main(["compare-intents", "--data-dir", str(DATA), "--request", str(GOLDEN_REQUEST)])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "execute: objective=assess_and_route_change" in captured.out
    assert "decide: objective=determine_whether_change_should_proceed" in captured.out
    assert "explain: objective=explain_change_to_stakeholder" in captured.out


# ---------------------------------------------------------------------------
# Baseline / changed scenario
# ---------------------------------------------------------------------------


def test_run_experiment_propagates_ownership_change_through_pipeline():
    payload = cli.run_experiment(DATA, CHANGED, GOLDEN_REQUEST, Intent.EXECUTE)

    baseline_context = payload["baseline"]["context"]
    changed_context = payload["changed"]["context"]
    assert baseline_context.resolved_entities["owner_teams"][0] == "team.crm_platform"
    assert changed_context.resolved_entities["owner_teams"][0] == "team.customer_data"

    diff = payload["diff"]
    assert "resolved_entities" in diff["context"]
    assert diff["assessment"]["assigned_team"] == {
        "before": "team.crm_platform",
        "after": "team.customer_data",
    }
    assert any(diff["presentation_changed"].values())


def test_run_experiment_does_not_mutate_canonical_baseline():
    from oic.loader import load_organization

    before = load_organization(DATA)
    cli.run_experiment(DATA, CHANGED, GOLDEN_REQUEST, Intent.EXECUTE)
    after = load_organization(DATA)

    assert before.source_snapshot_id == after.source_snapshot_id


def test_cli_experiment_command(capsys):
    exit_code = cli.main(
        [
            "experiment",
            "--baseline",
            str(DATA),
            "--changed",
            str(CHANGED),
            "--request",
            str(GOLDEN_REQUEST),
            "--intent",
            "execute",
        ]
    )

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Change Propagation Experiment" in captured.out
    assert "team.crm_platform" in captured.out
    assert "team.customer_data" in captured.out
    assert "assigned_team" in captured.out


def test_cli_experiment_command_json_output(capsys):
    exit_code = cli.main(
        [
            "experiment",
            "--baseline",
            str(DATA),
            "--changed",
            str(CHANGED),
            "--request",
            str(GOLDEN_REQUEST),
            "--json",
        ]
    )

    captured = capsys.readouterr()
    assert exit_code == 0
    import json

    diff = json.loads(captured.out.strip())
    assert diff["assessment"]["assigned_team"]["after"] == "team.customer_data"


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------


def test_cli_reports_missing_request_file_without_traceback(capsys):
    exit_code = cli.main(
        ["run", "--data-dir", str(DATA), "--request", "does/not/exist.yaml", "--intent", "execute"]
    )

    captured = capsys.readouterr()
    assert exit_code == 1
    assert captured.err.startswith("Error:")


def test_cli_reports_missing_data_dir_without_traceback(capsys):
    exit_code = cli.main(
        ["run", "--data-dir", "does/not/exist", "--request", str(GOLDEN_REQUEST), "--intent", "execute"]
    )

    captured = capsys.readouterr()
    assert exit_code == 1
    assert captured.err.startswith("Error:")


def test_cli_rejects_invalid_intent_choice():
    with pytest.raises(SystemExit):
        cli.main(["run", "--data-dir", str(DATA), "--request", str(GOLDEN_REQUEST), "--intent", "not-a-real-intent"])


def test_cli_handles_unknown_system_request_gracefully(capsys):
    exit_code = cli.main(
        ["run", "--data-dir", str(DATA), "--request", str(UNKNOWN_REQUEST), "--intent", "execute"]
    )

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "escalation_required" in captured.out


# ---------------------------------------------------------------------------
# Deterministic output
# ---------------------------------------------------------------------------


def test_run_pipeline_is_deterministic():
    first = cli.run_pipeline(DATA, GOLDEN_REQUEST, Intent.EXECUTE)
    second = cli.run_pipeline(DATA, GOLDEN_REQUEST, Intent.EXECUTE)

    assert canonical_json(first["context"]) == canonical_json(second["context"])
    assert canonical_json(first["assessment"]) == canonical_json(second["assessment"])
    assert first["artifacts"]["executive_summary"].content == second["artifacts"]["executive_summary"].content


def test_run_experiment_diff_is_deterministic():
    first = cli.run_experiment(DATA, CHANGED, GOLDEN_REQUEST, Intent.EXECUTE)
    second = cli.run_experiment(DATA, CHANGED, GOLDEN_REQUEST, Intent.EXECUTE)

    assert canonical_json(first["diff"]) == canonical_json(second["diff"])


# ---------------------------------------------------------------------------
# CLI does not bypass compiler boundaries
# ---------------------------------------------------------------------------


def test_cli_module_does_not_import_forbidden_internals():
    import oic.cli as cli_module

    source = inspect.getsource(cli_module)
    # The CLI must not reach into private compiler internals or duplicate
    # organizational resolution; it may only call the public functions
    # already exercised by earlier phases' own tests.
    assert "graph.owner_team_of" not in source
    assert "_resolve_" not in source
    assert "policy.applies_to" not in source


def test_cli_orchestration_functions_only_accept_paths_and_intent():
    for func in (cli.run_pipeline, cli.compare_intents):
        parameters = inspect.signature(func).parameters
        for annotation in (p.annotation for p in parameters.values()):
            assert "OrganizationModel" not in str(annotation)
