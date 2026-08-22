"""Phase 16 — AppTest coverage for the Organizational Change Experiment."""

import inspect
from pathlib import Path

from streamlit.testing.v1 import AppTest

from oic.loader import load_organization

ROOT = Path(__file__).parents[1]
APP_PATH = str(ROOT / "app.py")
DATA_DIR = ROOT / "data"
CHANGED_DIR = ROOT / "examples" / "changed"
DEFAULT_TIMEOUT = 30


def _app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=DEFAULT_TIMEOUT)
    at.run()
    return at


def _go_to_experiment(at: AppTest) -> AppTest:
    at.sidebar.radio[0].set_value("Organizational Change").run()
    return at


def _compile_baseline(at: AppTest) -> AppTest:
    next(b for b in at.main.get("button") if b.label == "1. Compile Baseline").click().run()
    return at


def _recompile_changed(at: AppTest) -> AppTest:
    next(b for b in at.main.get("button") if "Recompile" in b.label).click().run()
    return at


def _all_text(at: AppTest) -> str:
    markdown_text = " ".join(m.value for m in at.main.get("markdown"))
    caption_text = " ".join(c.value for c in at.main.get("caption"))
    subheader_text = " ".join(h.value for h in at.main.get("subheader"))
    write_text = " ".join(str(w.value) for w in at.main.get("json"))
    button_text = " ".join(b.label for b in at.main.get("button"))
    return f"{markdown_text} {caption_text} {subheader_text} {write_text} {button_text}"


def _full_experiment(at: AppTest) -> AppTest:
    return _recompile_changed(_compile_baseline(_go_to_experiment(at)))


# ---------------------------------------------------------------------------
# Two independently compiled pipeline runs / different source snapshots
# ---------------------------------------------------------------------------


def test_baseline_and_changed_runs_use_different_source_snapshots():
    at = _full_experiment(_app())

    payload = at.session_state["experiment_payload"]
    baseline_snapshot = payload["baseline"]["context"].source_snapshot_id
    changed_snapshot = payload["changed"]["context"].source_snapshot_id

    assert baseline_snapshot != changed_snapshot


def test_baseline_source_is_not_mutated():
    before = load_organization(DATA_DIR)

    _full_experiment(_app())

    after = load_organization(DATA_DIR)
    assert before.source_snapshot_id == after.source_snapshot_id


# ---------------------------------------------------------------------------
# Salesforce ownership change is reflected end-to-end
# ---------------------------------------------------------------------------


def test_salesforce_ownership_changes_in_the_changed_run():
    at = _full_experiment(_app())

    payload = at.session_state["experiment_payload"]
    baseline_owners = payload["baseline"]["context"].resolved_entities["owner_teams"]
    changed_owners = payload["changed"]["context"].resolved_entities["owner_teams"]

    assert baseline_owners[0] == "team.crm_platform"
    assert changed_owners[0] == "team.customer_data"


def test_context_reflects_the_organizational_change():
    at = _full_experiment(_app())

    payload = at.session_state["experiment_payload"]
    assert "resolved_entities" in payload["diff"]["context"]


def test_runtime_reflects_the_organizational_change():
    at = _full_experiment(_app())

    payload = at.session_state["experiment_payload"]
    assert payload["diff"]["assessment"]["assigned_team"] == {
        "before": "team.crm_platform",
        "after": "team.customer_data",
    }


def test_presentation_artifacts_reflect_the_organizational_change():
    at = _full_experiment(_app())

    payload = at.session_state["experiment_payload"]
    assert all(payload["diff"]["presentation_changed"].values())


# ---------------------------------------------------------------------------
# Unchanged outputs remain unchanged where appropriate
# ---------------------------------------------------------------------------


def test_execution_specification_is_unaffected_by_ownership_change():
    at = _full_experiment(_app())

    payload = at.session_state["experiment_payload"]
    assert payload["diff"]["execution"] == {}

    text = _all_text(at)
    assert "unchanged" in text.lower()


# ---------------------------------------------------------------------------
# Staleness / recompilation narrative
# ---------------------------------------------------------------------------


def test_stale_state_is_shown_before_recompiling():
    at = _compile_baseline(_go_to_experiment(_app()))

    assert "experiment_payload" not in at.session_state
    text = _all_text(at)
    assert "STALE" in text
    assert "Recompile" in text


def test_recompiling_replaces_stale_state_with_real_results():
    at = _full_experiment(_app())

    text = _all_text(at)
    assert "STALE" not in text
    assert "Recompiled" in text


def test_reset_demo_clears_experiment_state():
    at = _full_experiment(_app())
    assert "experiment_baseline" in at.session_state
    assert "experiment_payload" in at.session_state

    next(b for b in at.main.get("button") if b.label == "Reset Demo").click().run()

    assert "experiment_baseline" not in at.session_state
    assert "experiment_payload" not in at.session_state


# ---------------------------------------------------------------------------
# UI differences are derived from actual pipeline outputs / not hard-coded
# ---------------------------------------------------------------------------


def test_no_hard_coded_expected_differences_in_the_ui():
    import app as app_module

    source = (
        inspect.getsource(app_module._render_experiment_page)
        + inspect.getsource(app_module._render_experiment_comparison)
        + inspect.getsource(app_module._diff_records)
    )
    # The UI must not assert a specific expected before/after value.
    assert "team.customer_data" not in source
    assert "team.crm_platform" not in source
    assert "sys.salesforce" not in source
    # It must read the diff from the actual pipeline/CLI outputs.
    assert 'payload["diff"]' in source
    assert "cli.run_experiment(" in source
    assert "cli.run_pipeline(" in source


def test_entity_diff_is_computed_generically_not_hard_coded():
    at = _full_experiment(_app())

    # The generic entity diff should surface exactly the entities that
    # actually differ for this fixture, discovered by comparing all
    # entities -- not by looking up "sys.salesforce" by name.
    payload = at.session_state["experiment_payload"]
    baseline_org = load_organization(DATA_DIR)
    changed_org = load_organization(CHANGED_DIR)

    import app as app_module

    diffs = app_module._diff_records(baseline_org.entities, changed_org.entities)
    diff_ids = {entry["id"] for entry in diffs}
    assert "sys.salesforce" in diff_ids
    assert "team.customer_data" in diff_ids
    # Entities untouched by the demonstration fixture must not appear.
    assert "sys.analytics_platform" not in diff_ids
    assert "team.data_engineering" not in diff_ids


# ---------------------------------------------------------------------------
# No regression
# ---------------------------------------------------------------------------


def test_organizational_change_page_added_without_removing_existing_pages():
    import app as app_module

    assert "Organizational Change" in app_module.PAGES
    for page in (
        "Home",
        "Pipeline",
        "Intent Comparison",
        "Policy Change",
        "Run",
        "Context",
        "Execution",
        "Results",
        "Artifacts",
        "Traceability",
    ):
        assert page in app_module.PAGES


def test_all_pages_still_render_without_exception():
    at = _app()

    for page in (
        "Home",
        "Pipeline",
        "Intent Comparison",
        "Organizational Change",
        "Policy Change",
        "Run",
        "Context",
        "Execution",
        "Results",
        "Artifacts",
        "Traceability",
    ):
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception, f"Page '{page}' raised: {at.exception}"


def test_change_experiment_does_not_define_its_own_compiler_logic():
    import app as app_module

    source = inspect.getsource(app_module._render_experiment_page) + inspect.getsource(
        app_module._render_experiment_comparison
    )
    assert "def compile_context" not in source
    assert "compile_context(" not in source
    assert "graph.owner_team_of" not in source
    assert "policy.applies_to" not in source
