"""Phase 12 — AppTest coverage for the dedicated end-to-end Pipeline view."""

import inspect
from pathlib import Path

from streamlit.testing.v1 import AppTest

from app import THREE_COMPILER_QUESTIONS

ROOT = Path(__file__).parents[1]
APP_PATH = str(ROOT / "app.py")
DEFAULT_TIMEOUT = 30


def _app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=DEFAULT_TIMEOUT)
    at.run()
    return at


def _go_to_pipeline(at: AppTest) -> AppTest:
    at.sidebar.radio[0].set_value("Pipeline").run()
    return at


def _set_intent(at: AppTest, intent_value: str) -> AppTest:
    intent_radio = next(r for r in at.main.get("radio") if r.label == "Intent")
    intent_radio.set_value(intent_value).run()
    at.main.get("button")[0].click().run()
    return at


def _all_text(at: AppTest) -> str:
    markdown_text = " ".join(m.value for m in at.main.get("markdown"))
    caption_text = " ".join(c.value for c in at.main.get("caption"))
    return f"{markdown_text} {caption_text}"


# ---------------------------------------------------------------------------
# Complete Execute workflow (default view: golden Salesforce request)
# ---------------------------------------------------------------------------


def test_pipeline_page_shows_complete_execute_workflow_by_default():
    at = _go_to_pipeline(_app())

    assert not at.exception
    text = _all_text(at)
    for expected in (
        "1. Source Organizational Intelligence",
        "2. Request + Intent",
        "3. Context Compiler",
        "4. Context Package",
        "5. Execution Compiler",
        "6. Execution Specification",
        "7. Runtime",
        "8. Work Products",
        "9. Presentation Compiler",
        "10. Human Artifacts",
    ):
        assert expected in text, f"missing stage heading: {expected}"

    # All ten stages complete for the golden Execute request.
    assert text.count("✅") >= 10
    assert "assess_and_route_change" in text


def test_pipeline_page_reuses_run_pipeline_not_a_new_orchestration():
    at = _go_to_pipeline(_app())

    payload = at.session_state["run_payload"]
    assert payload["context"].objective == "assess_and_route_change"
    assert payload["assessment"].escalation_status == "information_required"
    assert len(payload["work_products"]) == 5
    assert "traceability" in payload["artifacts"]


# ---------------------------------------------------------------------------
# Per-compiler stage display
# ---------------------------------------------------------------------------


def test_context_compiler_stage_is_displayed_with_its_question():
    at = _go_to_pipeline(_app())

    text = _all_text(at)
    assert "3. Context Compiler" in text
    assert THREE_COMPILER_QUESTIONS["Context Compiler"] in text
    assert "4. Context Package" in text
    assert "Missing information:" in text


def test_execution_compiler_stage_is_displayed_with_its_question():
    at = _go_to_pipeline(_app())

    text = _all_text(at)
    assert "5. Execution Compiler" in text
    assert THREE_COMPILER_QUESTIONS["Execution Compiler"] in text
    assert "6. Execution Specification" in text
    assert "create_assessment" in text  # an actual allowed action, not a placeholder


def test_presentation_compiler_stage_is_displayed_with_its_question():
    at = _go_to_pipeline(_app())

    text = _all_text(at)
    assert "9. Presentation Compiler" in text
    assert THREE_COMPILER_QUESTIONS["Presentation Compiler"] in text
    assert "10. Human Artifacts" in text
    assert "executive_summary" in text


def test_three_compiler_questions_are_visible_in_the_summary_callout():
    at = _go_to_pipeline(_app())

    text = _all_text(at)
    for compiler_name, question in THREE_COMPILER_QUESTIONS.items():
        assert compiler_name in text
        assert question in text


# ---------------------------------------------------------------------------
# Decide / Explain behavior: materially different context, no fabrication
# ---------------------------------------------------------------------------


def test_decide_intent_shows_materially_different_context_and_stops_cleanly():
    at = _set_intent(_go_to_pipeline(_app()), "decide")

    assert not at.exception
    text = _all_text(at)
    assert "determine_whether_change_should_proceed" in text

    # Execution/Runtime/Work Products/Presentation must be visibly skipped,
    # not fabricated.
    assert "ADR-019" in text
    assert "⚪" in text
    payload = at.session_state["run_payload"]
    assert "execution" not in payload
    assert "assessment" not in payload
    assert "work_products" not in payload
    assert "artifacts" not in payload


def test_explain_intent_shows_materially_different_context_and_stops_cleanly():
    at = _set_intent(_go_to_pipeline(_app()), "explain")

    assert not at.exception
    text = _all_text(at)
    assert "explain_change_to_stakeholder" in text
    assert "ADR-019" in text

    payload = at.session_state["run_payload"]
    assert "execution" not in payload


def test_execute_decide_explain_produce_different_context_objectives():
    at = _app()
    objectives = {}
    for intent_value in ("execute", "decide", "explain"):
        at = _go_to_pipeline(at)
        at = _set_intent(at, intent_value)
        objectives[intent_value] = at.session_state["run_payload"]["context"].objective

    assert len(set(objectives.values())) == 3


# ---------------------------------------------------------------------------
# Pipeline status updates
# ---------------------------------------------------------------------------


def test_persistent_pipeline_bar_updates_after_compiling_execute():
    at = _go_to_pipeline(_app())

    nav_markdown = " ".join(m.value for m in at.main.get("markdown") if "Enterprise" in m.value or "✅" in m.value)
    assert "✅" in nav_markdown


def test_persistent_pipeline_bar_reflects_decide_stopping_at_context():
    at = _set_intent(_go_to_pipeline(_app()), "decide")

    top_markdown = [m.value for m in at.main.get("markdown")]
    # The first rendered markdown elements are the persistent nav bar cells.
    nav_cells = top_markdown[:5]
    assert any("Context" in cell for cell in nav_cells)
    assert any("Execution" in cell for cell in nav_cells)


# ---------------------------------------------------------------------------
# No-regression behavior
# ---------------------------------------------------------------------------


def test_all_phase_11_pages_still_render_without_exception():
    at = _app()

    for page in ("Home", "Run", "Context", "Execution", "Results", "Artifacts", "Traceability"):
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception, f"Page '{page}' raised: {at.exception}"


def test_pipeline_added_without_removing_existing_pages():
    import app as app_module

    assert "Pipeline" in app_module.PAGES
    for page in ("Home", "Run", "Context", "Execution", "Results", "Artifacts", "Traceability"):
        assert page in app_module.PAGES


def test_pipeline_page_does_not_define_its_own_compiler_logic():
    import app as app_module

    source = inspect.getsource(app_module.render_pipeline_page) + inspect.getsource(
        app_module._render_pipeline_stages
    )
    assert "def compile_context" not in source
    assert "def compile_execution" not in source
    assert "graph.owner_team_of" not in source
    assert "policy.applies_to" not in source
    assert "cli.run_pipeline" in source
