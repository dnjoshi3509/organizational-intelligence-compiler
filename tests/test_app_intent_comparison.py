"""Phase 13 — AppTest coverage for the Intent Comparison Workspace."""

import inspect
from pathlib import Path

from streamlit.testing.v1 import AppTest

from oic import cli
from oic.models import Intent

ROOT = Path(__file__).parents[1]
APP_PATH = str(ROOT / "app.py")
DATA_DIR = ROOT / "data"
GOLDEN_REQUEST = DATA_DIR / "requests" / "salesforce_request.yaml"
DEFAULT_TIMEOUT = 30


def _app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=DEFAULT_TIMEOUT)
    at.run()
    return at


def _go_to_comparison(at: AppTest) -> AppTest:
    at.sidebar.radio[0].set_value("Intent Comparison").run()
    return at


def _all_text(at: AppTest) -> str:
    # st.write(list_of_str) is rendered by Streamlit as a Json element (its
    # `.value` is the JSON-encoded string), not Markdown -- include it so
    # field names shown via st.write are found.
    markdown_text = " ".join(m.value for m in at.main.get("markdown"))
    caption_text = " ".join(c.value for c in at.main.get("caption"))
    header_text = " ".join(h.value for h in at.main.get("header"))
    subheader_text = " ".join(h.value for h in at.main.get("subheader"))
    json_text = " ".join(str(j.value) for j in at.main.get("json"))
    return f"{markdown_text} {caption_text} {header_text} {subheader_text} {json_text}"


# ---------------------------------------------------------------------------
# All three intents compile from the same source/request
# ---------------------------------------------------------------------------


def test_all_three_intents_compile_from_the_same_source_and_request():
    at = _go_to_comparison(_app())

    assert not at.exception
    payload = at.session_state["compare_payload"]
    contexts = payload["contexts"]

    assert set(contexts) == {Intent.EXECUTE, Intent.DECIDE, Intent.EXPLAIN}
    snapshot_ids = {context.source_snapshot_id for context in contexts.values()}
    request_ids = {context.request_id for context in contexts.values()}
    assert len(snapshot_ids) == 1  # same enterprise intelligence
    assert len(request_ids) == 1  # same request


def test_intent_comparison_page_uses_cli_compare_intents():
    reference_payload = cli.compare_intents(DATA_DIR, GOLDEN_REQUEST)

    at = _go_to_comparison(_app())
    ui_payload = at.session_state["compare_payload"]

    assert ui_payload["comparison"]["common_fields"].keys() == reference_payload["comparison"]["common_fields"].keys()
    for intent in Intent:
        assert (
            ui_payload["contexts"][intent].objective
            == reference_payload["contexts"][intent].objective
        )


# ---------------------------------------------------------------------------
# Context objectives and intent-specific payloads differ
# ---------------------------------------------------------------------------


def test_context_objectives_differ_across_intents():
    at = _go_to_comparison(_app())

    contexts = at.session_state["compare_payload"]["contexts"]
    objectives = {intent: context.objective for intent, context in contexts.items()}

    assert len(set(objectives.values())) == 3
    assert objectives[Intent.EXECUTE] == "assess_and_route_change"
    assert objectives[Intent.DECIDE] == "determine_whether_change_should_proceed"
    assert objectives[Intent.EXPLAIN] == "explain_change_to_stakeholder"


def test_intent_specific_payloads_differ_and_are_shown():
    at = _go_to_comparison(_app())

    contexts = at.session_state["compare_payload"]["contexts"]
    payload_types = {intent: type(context.payload).__name__ for intent, context in contexts.items()}
    assert len(set(payload_types.values())) == 3

    text = _all_text(at)
    assert "ExecuteContext" in text
    assert "DecideContext" in text
    assert "ExplainContext" in text


# ---------------------------------------------------------------------------
# Common / intent-specific field identification (from the actual compiler
# output, not hard-coded)
# ---------------------------------------------------------------------------


def test_common_fields_are_correctly_identified_from_actual_comparison():
    at = _go_to_comparison(_app())

    comparison = at.session_state["compare_payload"]["comparison"]
    text = _all_text(at)

    for field in comparison["common_fields"]:
        assert field in text


def test_intent_specific_fields_are_correctly_identified_from_actual_comparison():
    at = _go_to_comparison(_app())

    comparison = at.session_state["compare_payload"]["comparison"]
    text = _all_text(at)

    for intent_value, fields in comparison["intent_specific_fields"].items():
        for field in fields:
            assert field in text, f"expected intent-specific field '{field}' ({intent_value}) to be rendered"


def test_no_differences_are_hard_coded_in_the_ui():
    """The rendered common/intent-specific *groupings* must come from
    `comparison`, not from a literal field-classification list in app.py.

    (Displaying an individual context field like `applicable_policies` in
    the side-by-side summary is fine -- that is reading real data, not
    classifying it as common/intent-specific. The grouping itself must come
    from `comparison["common_fields"]` / `comparison["intent_specific_fields"]`.)
    """
    import app as app_module

    source = inspect.getsource(app_module._render_intent_comparison)
    assert 'comparison["common_fields"]' in source
    assert 'comparison["intent_specific_fields"]' in source
    # No hard-coded classification lists such as a literal grouping of
    # field names into "common" vs "intent-specific" buckets.
    assert "COMMON_FIELDS" not in source
    assert "INTENT_SPECIFIC_FIELDS" not in source
    assert '"common_fields": [' not in source
    assert '"common_fields": {' not in source


# ---------------------------------------------------------------------------
# Provenance remains accessible via the existing mechanism
# ---------------------------------------------------------------------------


def test_provenance_section_is_present_and_lists_real_trace_items():
    at = _go_to_comparison(_app())

    text = _all_text(at)
    assert "Why Is This Information Present" in text

    item_selectbox = next(sb for sb in at.main.get("selectbox") if sb.label == "Context item")
    assert "owner:sys.salesforce" in item_selectbox.options


def test_provenance_explanation_reuses_existing_provenance_mechanism():
    at = _go_to_comparison(_app())

    item_selectbox = next(sb for sb in at.main.get("selectbox") if sb.label == "Context item")
    item_selectbox.set_value("owner:sys.salesforce").run()

    assert not at.exception
    text = _all_text(at)
    assert "team.crm_platform" in text
    assert "owned_by" not in text or "Salesforce is owned by" in text  # real reason text, not a placeholder


def test_intent_comparison_provenance_function_calls_oic_provenance():
    import app as app_module

    source = inspect.getsource(app_module._render_intent_comparison_provenance)
    assert "provenance.explain(" in source


# ---------------------------------------------------------------------------
# No regression
# ---------------------------------------------------------------------------


def test_intent_comparison_added_without_removing_existing_pages():
    import app as app_module

    assert "Intent Comparison" in app_module.PAGES
    for page in ("Home", "Pipeline", "Run", "Context", "Execution", "Results", "Artifacts", "Traceability"):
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


def test_intent_comparison_does_not_define_its_own_compiler_logic():
    import app as app_module

    source = (
        inspect.getsource(app_module.render_intent_comparison_page)
        + inspect.getsource(app_module._render_intent_comparison)
        + inspect.getsource(app_module._render_intent_comparison_provenance)
    )
    assert "def compile_context" not in source
    assert "compile_context(" not in source
    assert "compare_contexts(" not in source
    assert "graph.owner_team_of" not in source
    assert "cli.compare_intents" in source
    assert "provenance.explain" in source
