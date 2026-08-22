from pathlib import Path

from streamlit.testing.v1 import AppTest

from oic.loader import load_organization
from app import PAGES, PIPELINE_STAGE_LABELS

ROOT = Path(__file__).parents[1]
APP_PATH = str(ROOT / "app.py")
DEFAULT_TIMEOUT = 30


def _app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=DEFAULT_TIMEOUT)
    at.run()
    return at


# ---------------------------------------------------------------------------
# Application startup / import
# ---------------------------------------------------------------------------


def test_app_module_imports_without_error():
    import app as app_module

    assert callable(app_module.main)


def test_app_starts_without_exception():
    at = _app()

    assert not at.exception


def test_app_sets_page_title():
    at = _app()

    assert at.title or at.header  # a title/header element is rendered on Home


# ---------------------------------------------------------------------------
# Navigation structure
# ---------------------------------------------------------------------------


def test_sidebar_navigation_matches_declared_pages():
    at = _app()

    sidebar_radio = at.sidebar.radio[0]
    assert tuple(sidebar_radio.options) == PAGES


def test_persistent_pipeline_navigation_is_shown_on_every_page():
    at = _app()

    for page in PAGES:
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception
        rendered_markdown = " ".join(m.value for m in at.main.get("markdown"))
        for stage in PIPELINE_STAGE_LABELS:
            assert stage in rendered_markdown


def test_all_declared_pages_render_without_exception():
    at = _app()

    for page in PAGES:
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception, f"Page '{page}' raised: {at.exception}"


# ---------------------------------------------------------------------------
# Integration with the existing pipeline (real data, not mocked)
# ---------------------------------------------------------------------------


def test_home_page_enterprise_snapshot_reflects_real_organization():
    at = _app()

    organization = load_organization("data")
    metrics = {m.label: m.value for m in at.main.get("metric")}

    assert metrics["Policies"] == str(len(organization.policies))
    assert metrics["Decision Rights"] == str(len(organization.decision_rights))


def test_run_page_lists_real_request_fixtures_and_intents():
    at = _app()
    at.sidebar.radio[0].set_value("Run").run()

    selectboxes = at.main.get("selectbox")
    request_selectbox = next(sb for sb in selectboxes if sb.label == "Request")
    assert "salesforce_request.yaml" in request_selectbox.options
    assert "unknown_system_request.yaml" in request_selectbox.options

    intent_radio = next(r for r in at.main.get("radio") if r.label == "Intent")
    assert set(intent_radio.options) == {"execute", "decide", "explain"}


def test_compiling_golden_request_runs_the_real_pipeline():
    at = _app()
    at.sidebar.radio[0].set_value("Run").run()
    at.main.get("button")[0].click().run()

    assert not at.exception
    assert any("Pipeline compiled" in s.value for s in at.main.get("success"))

    payload = at.session_state["run_payload"]
    assert payload["context"].objective == "assess_and_route_change"
    assert payload["assessment"].escalation_status == "information_required"


def test_context_execution_results_artifacts_pages_reflect_compiled_run():
    at = _app()
    at.sidebar.radio[0].set_value("Run").run()
    at.main.get("button")[0].click().run()

    at.sidebar.radio[0].set_value("Context").run()
    assert not at.exception
    assert at.main.get("json")

    at.sidebar.radio[0].set_value("Execution").run()
    assert not at.exception
    execution_markdown = " ".join(m.value for m in at.main.get("markdown"))
    assert "Change Assessment Agent" in execution_markdown

    at.sidebar.radio[0].set_value("Results").run()
    assert not at.exception
    results_markdown = " ".join(m.value for m in at.main.get("markdown"))
    assert "information_required" in results_markdown

    at.sidebar.radio[0].set_value("Artifacts").run()
    assert not at.exception
    assert at.main.get("selectbox")

    at.sidebar.radio[0].set_value("Traceability").run()
    assert not at.exception
    traceability_markdown = " ".join(m.value for m in at.main.get("markdown"))
    assert "decision_right:decision.architecture_review" in traceability_markdown


def test_decide_intent_shows_boundary_note_instead_of_fabricated_execution():
    at = _app()
    at.sidebar.radio[0].set_value("Run").run()
    intent_radio = next(r for r in at.main.get("radio") if r.label == "Intent")
    intent_radio.set_value("decide").run()
    at.main.get("button")[0].click().run()

    at.sidebar.radio[0].set_value("Execution").run()
    assert not at.exception
    warnings = [w.value for w in at.main.get("warning")]
    assert any("ADR-019" in w for w in warnings)


def test_pages_before_any_run_prompt_user_rather_than_erroring():
    at = _app()

    for page in ("Context", "Execution", "Results", "Artifacts", "Traceability"):
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception
        infos = [i.value for i in at.main.get("info")]
        assert any("Run" in info for info in infos)


# ---------------------------------------------------------------------------
# No regression to the compiler layer the UI depends on
# ---------------------------------------------------------------------------


def test_app_does_not_define_its_own_compiler_logic():
    import app as app_module
    import inspect

    source = inspect.getsource(app_module)
    assert "def compile_context" not in source
    assert "def compile_execution" not in source
    assert "graph.owner_team_of" not in source
    assert "policy.applies_to" not in source
