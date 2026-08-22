"""Phase 17 — AppTest coverage for the Policy Change Experiment."""

import inspect
from pathlib import Path

from streamlit.testing.v1 import AppTest

from oic.loader import load_organization

ROOT = Path(__file__).parents[1]
APP_PATH = str(ROOT / "app.py")
DATA_DIR = ROOT / "data"
POLICY_CHANGED_DIR = ROOT / "examples" / "changed_policy"
DEFAULT_TIMEOUT = 30


def _app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=DEFAULT_TIMEOUT)
    at.run()
    return at


def _go_to_policy_change(at: AppTest) -> AppTest:
    at.sidebar.radio[0].set_value("Policy Change").run()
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
    json_text = " ".join(str(j.value) for j in at.main.get("json"))
    button_text = " ".join(b.label for b in at.main.get("button"))
    return f"{markdown_text} {caption_text} {subheader_text} {json_text} {button_text}"


def _full_experiment(at: AppTest) -> AppTest:
    return _recompile_changed(_compile_baseline(_go_to_policy_change(at)))


# ---------------------------------------------------------------------------
# Baseline vs changed source snapshots and no mutation
# ---------------------------------------------------------------------------


def test_baseline_and_changed_policy_runs_use_different_source_snapshots():
    at = _full_experiment(_app())

    payload = at.session_state["policy_experiment_payload"]
    baseline_snapshot = payload["baseline"]["context"].source_snapshot_id
    changed_snapshot = payload["changed"]["context"].source_snapshot_id

    assert baseline_snapshot != changed_snapshot


def test_baseline_source_is_not_mutated():
    before = load_organization(DATA_DIR)

    _full_experiment(_app())

    after = load_organization(DATA_DIR)
    assert before.source_snapshot_id == after.source_snapshot_id


# ---------------------------------------------------------------------------
# Policy change is present in the changed organizational intelligence
# ---------------------------------------------------------------------------


def test_production_data_change_policy_requires_security_review():
    at = _full_experiment(_app())

    payload = at.session_state["policy_experiment_payload"]
    baseline = payload["baseline"]["context"]
    changed = payload["changed"]["context"]

    assert "decision.security_review" not in baseline.decision_rights
    assert "decision.security_review" in changed.decision_rights

    # The policy change should also show in the applicable policies / requirements.
    baseline_policies = {p.id: p for p in load_organization(DATA_DIR).policies}
    changed_policies = {p.id: p for p in load_organization(POLICY_CHANGED_DIR).policies}
    assert "decision.security_review" not in baseline_policies["pol.production_data_change"].requirements
    assert "decision.security_review" in changed_policies["pol.production_data_change"].requirements


# ---------------------------------------------------------------------------
# Policy change propagates through Context/Execution/Runtime/Work Products
# ---------------------------------------------------------------------------


def test_context_reflects_policy_change():
    at = _full_experiment(_app())

    payload = at.session_state["policy_experiment_payload"]
    assert "decision_rights" in payload["diff"]["context"]
    after_rights = payload["diff"]["context"]["decision_rights"]["after"]
    assert "decision.security_review" in after_rights
    assert "decision.security_review" not in payload["diff"]["context"]["decision_rights"]["before"]


def test_execution_specification_is_legitimately_unchanged():
    at = _full_experiment(_app())

    payload = at.session_state["policy_experiment_payload"]
    # The execution contract uses generic action names and success criteria
    # (e.g. "request_classified", "approval_path_identified") that are not
    # tied to a specific decision-right ID. The policy change therefore does
    # not alter the Execution Specification, but it does alter the Runtime
    # assessment because that is where the concrete approval path is resolved.
    assert payload["diff"]["execution"] == {}
    text = _all_text(at)
    assert "unchanged" in text.lower()


def test_runtime_assessment_reflects_policy_change():
    at = _full_experiment(_app())

    payload = at.session_state["policy_experiment_payload"]
    required_approvals = payload["diff"]["assessment"]["required_approvals"]
    assert "decision.security_review" in required_approvals["after"]
    assert "decision.security_review" not in required_approvals["before"]


def test_work_products_and_presentation_reflect_policy_change():
    at = _full_experiment(_app())

    payload = at.session_state["policy_experiment_payload"]
    assert payload["diff"]["decision_record"]
    # Most presentation artifacts change because they include the new
    # decision right. Executive Summary may remain unchanged because it
    # deliberately summarizes only high-level outcome/recommendation/escalation
    # and does not enumerate every required approval.
    assert payload["diff"]["presentation_changed"]["decision_record"] is True
    assert payload["diff"]["presentation_changed"]["requirements"] is True
    assert payload["diff"]["presentation_changed"]["architecture"] is True
    assert payload["diff"]["presentation_changed"]["traceability"] is True
    changed_count = sum(payload["diff"]["presentation_changed"].values())
    total = len(payload["diff"]["presentation_changed"])
    assert changed_count >= total - 1


# ---------------------------------------------------------------------------
# Stale -> recompile -> downstream impact
# ---------------------------------------------------------------------------


def test_stale_state_is_shown_before_recompiling():
    at = _compile_baseline(_go_to_policy_change(_app()))

    assert "policy_experiment_payload" not in at.session_state
    text = _all_text(at)
    assert "STALE" in text
    assert "Recompile" in text


def test_recompiling_replaces_stale_state_with_policy_results():
    at = _full_experiment(_app())

    text = _all_text(at)
    assert "STALE" not in text
    assert "Recompiled" in text


def test_reset_demo_clears_policy_experiment_state():
    at = _full_experiment(_app())
    assert "policy_experiment_baseline" in at.session_state
    assert "policy_experiment_payload" in at.session_state

    next(b for b in at.main.get("button") if b.label == "Reset Demo").click().run()

    assert "policy_experiment_baseline" not in at.session_state
    assert "policy_experiment_payload" not in at.session_state


# ---------------------------------------------------------------------------
# No hard-coded expected differences
# ---------------------------------------------------------------------------


def test_no_hard_coded_expected_differences_in_policy_ui():
    import app as app_module

    source = (
        inspect.getsource(app_module._render_experiment_page)
        + inspect.getsource(app_module._render_experiment_comparison)
        + inspect.getsource(app_module._diff_records)
    )
    # The UI must not assert a specific expected before/after value.
    assert "decision.security_review" not in source
    assert "pol.production_data_change" not in source
    # It must read the diff from the actual pipeline/CLI outputs.
    assert 'payload["diff"]' in source
    assert "cli.run_experiment(" in source
    assert "cli.run_pipeline(" in source


def test_policy_and_decision_right_diffs_are_computed_generically():
    import app as app_module

    baseline_org = load_organization(DATA_DIR)
    changed_org = load_organization(POLICY_CHANGED_DIR)

    policy_diffs = app_module._diff_records(baseline_org.policies, changed_org.policies)
    policy_ids = {entry["id"] for entry in policy_diffs}
    assert "pol.production_data_change" in policy_ids
    assert "pol.security_classification" not in policy_ids

    right_diffs = app_module._diff_records(baseline_org.decision_rights, changed_org.decision_rights)
    right_ids = {entry["id"] for entry in right_diffs}
    assert "decision.security_review" in right_ids
    assert "decision.architecture_review" not in right_ids


def test_ui_differences_derive_from_actual_pipeline_outputs():
    at = _full_experiment(_app())

    ui_payload = at.session_state["policy_experiment_payload"]
    import app as app_module

    baseline = app_module.cli.run_experiment(DATA_DIR, POLICY_CHANGED_DIR, DATA_DIR / "requests" / "salesforce_request.yaml", app_module.Intent.EXECUTE)
    assert (
        ui_payload["diff"]["assessment"]["required_approvals"]
        == baseline["diff"]["assessment"]["required_approvals"]
    )


# ---------------------------------------------------------------------------
# No regression
# ---------------------------------------------------------------------------


def test_policy_change_page_added_without_removing_existing_pages():
    import app as app_module

    assert "Policy Change" in app_module.PAGES
    for page in (
        "Home",
        "Pipeline",
        "Intent Comparison",
        "Organizational Change",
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


def test_policy_change_experiment_does_not_define_its_own_compiler_logic():
    import app as app_module

    source = inspect.getsource(app_module._render_experiment_page) + inspect.getsource(
        app_module._render_experiment_comparison
    )
    assert "def compile_context" not in source
    assert "compile_context(" not in source
    assert "graph.owner_team_of" not in source
    assert "policy.applies_to" not in source
