"""Organizational Intelligence Compiler — Streamlit UI (Phases 11-13).

This is a visualization/interaction layer over the existing compiler
pipeline. It contains no compiler logic of its own (ADR-028):

- It never resolves entities, implements policy logic, compiles context,
  compiles an execution specification, or generates work products itself.
- Business-logic orchestration is delegated entirely to `oic.cli`
  (`run_pipeline`, `compare_intents`) and `oic.provenance` (`explain`), the
  same functions Phase 10/5 already built and tested.
- The only direct use of `oic.loader.load_organization` is to *display*
  already-loaded, already-structured records (an "Enterprise Explorer"
  summary/list) or to satisfy `oic.provenance.explain`'s snapshot-guard
  parameter -- it never interprets relationships, applies a policy, or
  performs resolution. That is a read/display concern, not compiler logic.

Phase 11 added the application shell, persistent pipeline navigation,
enterprise explorer, and request/intent selection feeding a real (not
mocked) pipeline run.

Phase 12 added a dedicated end-to-end "Pipeline" view (`render_pipeline_page`)
showing all ten stages -- Source Organizational Intelligence, Request +
Intent, Context Compiler, Context Package, Execution Compiler, Execution
Specification, Runtime, Work Products, Presentation Compiler, Human
Artifacts -- with status/inputs/outputs/explanation per stage, and made
the three compiler boundaries explicit in the UI (ADR-030).

Phase 13 added the Intent Comparison Workspace (`render_intent_comparison_page`):
the primary Context Compiler demonstration (`IMPLEMENTATION_PLAN.md` Phase
15 -- see ADR-032 on the developer's session numbering). It compiles
Execute/Decide/Explain from the same source and request via
`oic.cli.compare_intents` (Phase 10, itself built on `oic.context_comparison`
from Phase 4) and renders whatever that function actually returns -- the
UI computes no differences of its own (ADR-033). Provenance for
intent-specific facts is answered via `oic.provenance.explain` (Phase 5),
not a new mechanism.

Phase 16 ("Organizational Change Experiment", developer session label "the
Organizational Change Experiment") adds `render_change_experiment_page`:
the second major demonstration -- compile the pipeline against the
canonical baseline (`data/`) and, independently, against the existing
`examples/changed/` fixture (Phase 10; Salesforce reassigned from
`team.crm_platform` to a new `team.customer_data`), then show the actual
before/after propagation using `oic.cli.run_pipeline` /
`oic.cli.run_experiment` unchanged (ADR-034/ADR-035). No source mutation,
no simulated diff, and no new comparison/compiler logic was added.

Phase 17 ("Policy Change Experiment") adds `render_policy_change_experiment_page`:
the third major demonstration -- compile the pipeline against the
canonical baseline (`data/`) and, independently, against the new
`examples/changed_policy/` fixture (a policy change: the production data
change policy now also requires `decision.security_review`, and a new
`Security Review` decision right is added). It reuses the exact same
stale/recompile/presentation pattern as Phase 16 and shows that the
policy change propagates through Context/Execution/Runtime/Work
Products/Presentation without changing any compiler or agent code
(ADR-036/ADR-037). The comparison logic is generalized to diff entities,
policies, and decision rights by ID, not by hard-coded assumptions
about which record will change.
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from oic import cli, provenance
from oic.loader import load_organization
from oic.models import Entity, ContextPackageIR, Intent, OrganizationModel, canonical_json

DATA_DIR = Path("data")
REQUESTS_DIR = DATA_DIR / "requests"
CHANGED_DIR = Path("examples/changed")
POLICY_CHANGED_DIR = Path("examples/changed_policy")

# Task 11.2 — Persistent Pipeline Navigation: the fixed stage sequence shown
# on every page, matching V1_SPECIFICATION.md's / WINDSURF.md's diagram
# exactly: Enterprise -> Context -> Execution -> Runtime -> Presentation.
PIPELINE_STAGE_LABELS: tuple[str, ...] = (
    "Enterprise",
    "Context",
    "Execution",
    "Runtime",
    "Presentation",
)

# Sidebar navigation. "Pipeline" (Phase 12) is the flagship end-to-end
# demonstration; "Intent Comparison" (Phase 13) is the primary Context
# Compiler proof; "Organizational Change" (Phase 16) is the second major
# proof; "Policy Change" (Phase 17) is the third major proof; the Phase 11
# pages remain for granular per-stage drill-down.
PAGES: tuple[str, ...] = (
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
)

INTENT_DESCRIPTIONS: dict[Intent, str] = {
    Intent.EXECUTE: "What needs to happen to execute this change?",
    Intent.DECIDE: "Should this change be approved?",
    Intent.EXPLAIN: "How should this change be explained to a client or stakeholder?",
}

# Task/Phase 12 — Three-Compiler Emphasis: the question each compiler
# answers, shown verbatim in the UI (both in a summary callout and as the
# explanation for each compiler's own stage on the Pipeline page).
THREE_COMPILER_QUESTIONS: dict[str, str] = {
    "Context Compiler": "What does this intent need to know?",
    "Execution Compiler": "What may the agent do?",
    "Presentation Compiler": "How does a human consume the result?",
}


def _stage_completed(stage: str) -> bool:
    """Whether `stage` has actually run in the current session's pipeline
    result (or is the always-present "Enterprise" stage)."""
    if stage == "Enterprise":
        return True
    payload = st.session_state.get("run_payload")
    if not payload:
        return False
    stage_by_label = {
        "Context": "Context Compiler",
        "Execution": "Execution Compiler",
        "Runtime": "Runtime",
        "Presentation": "Presentation Compiler",
    }
    return stage_by_label[stage] in payload.get("stages_completed", [])


def render_pipeline_nav() -> None:
    """Task 11.2 — persistent, always-visible pipeline status bar."""
    columns = st.columns(len(PIPELINE_STAGE_LABELS))
    for column, stage in zip(columns, PIPELINE_STAGE_LABELS):
        marker = "✅" if _stage_completed(stage) else "⚪"
        column.markdown(f"**{marker} {stage}**")
    st.divider()


def render_home() -> None:
    st.header("Organizational Intelligence Compiler")
    st.markdown(
        "> **Enterprise Intelligence is the source. Context is compiled for "
        "intent. Execution is compiled from context. Agents are runtimes. "
        "Human artifacts are presentation targets.**"
    )
    st.markdown(
        "This is a **compiler workbench**, not a chatbot: organizational "
        "intelligence is compiled -- deterministically, traceably -- into "
        "the context, execution specification, and artifacts a given "
        "intent requires."
    )

    st.subheader("Enterprise Snapshot")
    organization = load_organization(DATA_DIR)
    counts = _entity_type_counts(organization)
    summary_columns = st.columns(len(counts) + 2)
    for column, (entity_type, count) in zip(summary_columns, counts.items()):
        column.metric(entity_type.title(), count)
    summary_columns[-2].metric("Policies", len(organization.policies))
    summary_columns[-1].metric("Decision Rights", len(organization.decision_rights))

    st.caption(
        f"Source snapshot: `{organization.source_snapshot_id}` "
        f"({organization.enterprise_name})"
    )


def _entity_type_counts(organization) -> dict[str, int]:
    counts: dict[str, int] = {}
    for entity in organization.entities:
        counts[entity.type] = counts.get(entity.type, 0) + 1
    return counts


def render_enterprise_explorer() -> None:
    """Task 11.3 — Enterprise Explorer.

    Displays already-loaded organizational records for inspection. This is
    read-only display of structured data already produced by `oic.loader`;
    it performs no relationship traversal, policy evaluation, or entity
    resolution of its own.
    """
    st.subheader("Enterprise Explorer")
    organization = load_organization(DATA_DIR)
    entity_types = sorted({entity.type for entity in organization.entities})
    selected_type = st.selectbox("Entity type", entity_types, key="explorer_entity_type")
    matching = [entity for entity in organization.entities if entity.type == selected_type]
    st.table(
        [
            {"id": entity.id, "name": entity.name, "owner_team": entity.owner_team}
            for entity in matching
        ]
    )


def _available_requests() -> list[Path]:
    if not REQUESTS_DIR.exists():
        return []
    return sorted(REQUESTS_DIR.glob("*.yaml"))


def render_run() -> None:
    st.header("Run")
    st.markdown("Select a request and an intent, then compile the pipeline.")

    render_enterprise_explorer()
    st.divider()

    request_paths = _available_requests()
    if not request_paths:
        st.warning(f"No request fixtures found under `{REQUESTS_DIR}`.")
        return

    request_choice = st.selectbox(
        "Request",
        request_paths,
        format_func=lambda path: path.name,
        key="selected_request",
    )

    intent_choice = st.radio(
        "Intent",
        list(Intent),
        format_func=lambda intent: intent.value,
        key="selected_intent",
    )
    st.caption(INTENT_DESCRIPTIONS[intent_choice])

    if st.button("Compile", type="primary"):
        st.session_state["run_payload"] = cli.run_pipeline(DATA_DIR, request_choice, intent_choice)

    payload = st.session_state.get("run_payload")
    if payload is None:
        st.info("No run yet. Select a request and intent, then click Compile.")
        return

    st.success("Pipeline compiled.")
    for stage in cli.PIPELINE_STAGES:
        marker = "✅" if stage in payload["stages_completed"] else "⚪"
        st.write(f"{marker} {stage}")
    if "note" in payload:
        st.info(payload["note"])


def _stage_status_marker(status: str) -> str:
    return {"complete": "✅", "skipped": "⚪"}[status]


def _render_stage(
    title: str,
    status: str,
    key_inputs: list[str],
    key_outputs: list[str],
    explanation: str,
    detail=None,
) -> None:
    """Render one pipeline stage with the four things Phase 12 requires:
    status, key inputs, key outputs, and a concise explanation."""
    with st.container(border=True):
        st.markdown(f"#### {_stage_status_marker(status)} {title}")
        st.caption(explanation)
        input_col, output_col = st.columns(2)
        input_col.markdown("**Key Inputs**")
        input_col.markdown("\n".join(f"- {item}" for item in key_inputs) or "_None_")
        output_col.markdown("**Key Outputs**")
        output_col.markdown("\n".join(f"- {item}" for item in key_outputs) or "_None_")
        if detail is not None:
            with st.expander("Details", expanded=False):
                detail()


def render_pipeline_page() -> None:
    """Phase 12 — the first complete, end-to-end visual demonstration of
    the compiler pipeline, spanning all ten stages and making the three
    compiler boundaries explicit.

    Reuses `oic.cli.run_pipeline` exactly as `render_run` does (ADR-031);
    this function adds no new compilation, resolution, or policy logic.
    """
    st.header("Compiler Pipeline")
    st.markdown(
        "The complete journey from organizational intelligence to "
        "human-consumable artifacts, through **three distinct compilers**."
    )

    with st.container(border=True):
        st.markdown("**The Three Compilers**")
        for compiler_name, question in THREE_COMPILER_QUESTIONS.items():
            st.markdown(f'- **{compiler_name}** — *"{question}"*')

    request_paths = _available_requests()
    if not request_paths:
        st.warning(f"No request fixtures found under `{REQUESTS_DIR}`.")
        return

    default_index = next(
        (i for i, path in enumerate(request_paths) if path.name == "salesforce_request.yaml"),
        0,
    )
    request_choice = st.selectbox(
        "Request",
        request_paths,
        index=default_index,
        format_func=lambda path: path.name,
        key="pipeline_request",
    )
    intent_choice = st.radio(
        "Intent",
        list(Intent),
        format_func=lambda intent: intent.value,
        key="pipeline_intent",
    )
    st.caption(INTENT_DESCRIPTIONS[intent_choice])

    # For the golden Salesforce request, the pipeline is visible end-to-end
    # by default (Execute is the first Intent member and the default
    # selection) -- no click is required to see the primary demonstration.
    should_compile = st.button("Compile Pipeline", type="primary")
    first_visit = "run_payload" not in st.session_state
    if should_compile or first_visit:
        st.session_state["run_payload"] = cli.run_pipeline(DATA_DIR, request_choice, intent_choice)

    payload = st.session_state.get("run_payload")
    if payload is None:
        return

    st.divider()
    _render_pipeline_stages(payload)


def _render_pipeline_stages(payload: dict) -> None:
    provider = payload.get("runtime_provider", "stub")
    st.caption(f"Runtime provider: **{provider}**")
    context = payload["context"]
    request_ir = payload["request"]
    execution = payload.get("execution")
    assessment = payload.get("assessment")
    work_products = payload.get("work_products")
    artifacts = payload.get("artifacts")

    organization = load_organization(DATA_DIR)
    counts = _entity_type_counts(organization)
    _render_stage(
        "1. Source Organizational Intelligence",
        "complete",
        key_inputs=["data/ontology.yaml", "data/organization.yaml", "data/policies.yaml"],
        key_outputs=[
            *(f"{count} {entity_type}(s)" for entity_type, count in counts.items()),
            f"{len(organization.policies)} polic(y/ies)",
            f"{len(organization.decision_rights)} decision right(s)",
        ],
        explanation="The enterprise's explicit organizational intelligence. Not yet task context.",
    )

    _render_stage(
        "2. Request + Intent",
        "complete",
        key_inputs=[f'Text: "{request_ir.text}"', f"Intent: {context.intent.value}"],
        key_outputs=[
            f"change_type: {request_ir.change_type}",
            f"requested_outcome: {request_ir.requested_outcome}",
        ],
        explanation="What someone wants to accomplish, normalized against the organizational model.",
    )

    _render_stage(
        "3. Context Compiler",
        "complete",
        key_inputs=["OrganizationModel", "RequestIR", "Intent"],
        key_outputs=["ContextPackageIR"],
        explanation=f'"{THREE_COMPILER_QUESTIONS["Context Compiler"]}"',
    )

    _render_stage(
        "4. Context Package",
        "complete",
        key_inputs=["(see stage 3)"],
        key_outputs=[
            f"Objective: {context.objective}",
            f"Applicable policies: {len(context.applicable_policies)}",
            f"Decision rights: {len(context.decision_rights)}",
            f"Missing information: {len(context.missing_information)}",
            f"Escalations: {', '.join(context.escalations) or 'none'}",
        ],
        explanation="An intent-specific, traceable projection of the enterprise -- not the whole knowledge graph.",
        detail=lambda: st.json(context.model_dump(mode="json"), expanded=False),
    )

    if execution is not None:
        _render_stage(
            "5. Execution Compiler",
            "complete",
            key_inputs=["ContextPackageIR", "Static execution-pattern configuration"],
            key_outputs=["ExecutionSpecIR"],
            explanation=f'"{THREE_COMPILER_QUESTIONS["Execution Compiler"]}"',
        )
        _render_stage(
            "6. Execution Specification",
            "complete",
            key_inputs=["(see stage 5)"],
            key_outputs=[
                f"Role: {execution.role}",
                f"Allowed actions: {', '.join(execution.allowed_actions) or 'none'}",
                f"Prohibited actions: {', '.join(execution.prohibited_actions) or 'none'}",
            ],
            explanation="A bounded, explicit contract for what an agent may do with the compiled context.",
            detail=lambda: st.json(execution.model_dump(mode="json"), expanded=False),
        )
    else:
        skip_reason = payload.get(
            "note", "Not compiled for this intent: V1 defines a bounded agent action pattern for Execute only."
        )
        _render_stage(
            "5. Execution Compiler",
            "skipped",
            key_inputs=["ContextPackageIR"],
            key_outputs=[],
            explanation=skip_reason,
        )
        _render_stage(
            "6. Execution Specification",
            "skipped",
            key_inputs=[],
            key_outputs=[],
            explanation="Not compiled for this intent (see stage 5).",
        )

    if assessment is not None:
        _render_stage(
            "7. Runtime",
            "complete",
            key_inputs=["ContextPackageIR", "ExecutionSpecIR"],
            key_outputs=[
                f"Escalation status: {assessment.escalation_status}",
                f"Recommended next action: {assessment.recommended_next_action}",
            ],
            explanation="A bounded agent executes within the compiled specification. It never sees raw organizational intelligence.",
            detail=lambda: st.json(assessment.model_dump(mode="json"), expanded=False),
        )
    else:
        _render_stage(
            "7. Runtime",
            "skipped",
            key_inputs=[],
            key_outputs=[],
            explanation="Not executed for this intent (no Execution Specification was compiled).",
        )

    if work_products is not None:
        _render_stage(
            "8. Work Products",
            "complete",
            key_inputs=["ContextPackageIR", "ExecutionSpecIR", "AssessmentResultIR"],
            key_outputs=[work_product.type for work_product in work_products],
            explanation="Runtime results reshaped into reusable, traceable structured records -- not yet formatted for humans.",
        )
    else:
        _render_stage(
            "8. Work Products",
            "skipped",
            key_inputs=[],
            key_outputs=[],
            explanation="Not generated for this intent (no runtime result was produced).",
        )

    if artifacts is not None:
        _render_stage(
            "9. Presentation Compiler",
            "complete",
            key_inputs=["WorkProductIR (x5)"],
            key_outputs=list(artifacts),
            explanation=f'"{THREE_COMPILER_QUESTIONS["Presentation Compiler"]}"',
        )
        selected_artifact = st.selectbox(
            "Human Artifact to inspect", list(artifacts), key="pipeline_selected_artifact"
        )
        _render_stage(
            "10. Human Artifacts",
            "complete",
            key_inputs=["(see stage 9)"],
            key_outputs=[selected_artifact],
            explanation="Deterministic Markdown compiled from structured work products -- not a new source of truth.",
            detail=lambda: st.markdown(artifacts[selected_artifact].content),
        )
    else:
        _render_stage(
            "9. Presentation Compiler",
            "skipped",
            key_inputs=[],
            key_outputs=[],
            explanation="Not compiled for this intent (no work products were generated).",
        )
        _render_stage(
            "10. Human Artifacts",
            "skipped",
            key_inputs=[],
            key_outputs=[],
            explanation="Not compiled for this intent.",
        )


def render_intent_comparison_page() -> None:
    """Phase 13 — Intent Comparison Workspace: the primary Context Compiler
    demonstration.

    Compiles Execute/Decide/Explain for the same source and request via
    `oic.cli.compare_intents` (which itself delegates to
    `oic.context_comparison.compare_contexts`, Phase 4) and renders exactly
    what that function returns. This function computes no differences
    itself (ADR-033): every "common" / "intent-specific" grouping shown
    below comes directly from the Context Compiler's own output.
    """
    st.header("Intent Comparison")
    st.markdown(
        "The central Context Compiler proof: **same enterprise intelligence "
        "+ same request + different intent -> different context packages.**"
    )
    st.code(
        "Enterprise Intelligence\n"
        "        |\n"
        "        +-- Execute -> Context A\n"
        "        +-- Decide  -> Context B\n"
        "        +-- Explain -> Context C",
        language=None,
    )

    request_paths = _available_requests()
    if not request_paths:
        st.warning(f"No request fixtures found under `{REQUESTS_DIR}`.")
        return

    default_index = next(
        (i for i, path in enumerate(request_paths) if path.name == "salesforce_request.yaml"),
        0,
    )
    request_choice = st.selectbox(
        "Request",
        request_paths,
        index=default_index,
        format_func=lambda path: path.name,
        key="compare_request",
    )

    should_compile = st.button("Compile All Three Intents", type="primary")
    first_visit = "compare_payload" not in st.session_state
    if should_compile or first_visit:
        st.session_state["compare_payload"] = cli.compare_intents(DATA_DIR, request_choice)

    payload = st.session_state.get("compare_payload")
    if payload is None:
        return

    st.divider()
    _render_intent_comparison(payload["contexts"], payload["comparison"])


_INTENT_ORDER: tuple[Intent, ...] = (Intent.EXECUTE, Intent.DECIDE, Intent.EXPLAIN)


def _render_intent_comparison(contexts: dict[Intent, ContextPackageIR], comparison: dict) -> None:
    st.subheader("Side-by-Side")
    columns = st.columns(3)
    for column, intent in zip(columns, _INTENT_ORDER):
        context = contexts[intent]
        with column:
            st.markdown(f"### {intent.value.title()}")
            st.caption(INTENT_DESCRIPTIONS[intent])
            st.markdown(f"**Objective:** `{context.objective}`")
            st.markdown(
                "**Systems:** " + (", ".join(context.resolved_entities.get("systems", [])) or "none")
            )
            st.markdown(
                "**Owners:** " + (", ".join(context.resolved_entities.get("owner_teams", [])) or "none")
            )
            st.markdown("**Policies:** " + (", ".join(context.applicable_policies) or "none"))
            st.markdown("**Decision rights:** " + (", ".join(context.decision_rights) or "none"))
            st.markdown(f"**Dependencies:** {len(context.dependencies)}")
            st.markdown(f"**Missing information:** {len(context.missing_information)}")
            st.markdown("**Escalation status:** " + (", ".join(context.escalations) or "none"))
            st.markdown(f"**Intent-specific payload:** `{type(context.payload).__name__}`")
            st.markdown(f"**Provenance items available:** {len(context.trace)}")
            with st.expander("Intent-specific payload detail"):
                st.json(context.payload.model_dump(mode="json"), expanded=False)

    st.divider()
    st.subheader("Common vs. Intent-Specific Context")
    st.markdown(
        "These groupings are read directly from the Context Compiler's own "
        "comparison output (`oic.context_comparison.compare_contexts`) -- "
        "not computed or hard-coded by the UI."
    )

    st.markdown("**Common context** (identical across Execute, Decide, and Explain):")
    st.write(sorted(comparison["common_fields"]))

    for intent in _INTENT_ORDER:
        st.markdown(f"**{intent.value.title()}-specific context:**")
        st.write(sorted(comparison["intent_specific_fields"][intent.value]))

    with st.expander("Full comparison output"):
        st.json(comparison, expanded=False)

    st.divider()
    _render_intent_comparison_provenance(contexts)


def _render_intent_comparison_provenance(contexts: dict[Intent, ContextPackageIR]) -> None:
    """Answers "why is this information present in this context?" using the
    existing Phase 5 provenance mechanism (`oic.provenance.explain`) -- no
    new provenance mechanism is created.
    """
    st.subheader('Provenance: "Why Is This Information Present?"')

    intent_choice = st.selectbox(
        "Intent",
        list(Intent),
        format_func=lambda intent: intent.value,
        key="comparison_provenance_intent",
    )
    context = contexts[intent_choice]
    trace_items = [trace.item for trace in context.trace]
    if not trace_items:
        st.info("No provenance items are available for this context.")
        return

    selected_item = st.selectbox("Context item", trace_items, key="comparison_provenance_item")
    organization = load_organization(DATA_DIR)
    explanation = provenance.explain(organization, context, selected_item)

    st.markdown(f"**Why is `{selected_item}` present in the {intent_choice.value} context?**")
    for step in explanation.steps:
        st.markdown(f"- `{step.item}` — {step.reason}")
    if explanation.terminal_fact:
        st.markdown(f"**Terminal fact:** `{explanation.terminal_fact}`")


_EXPERIMENT_STAGE_LABELS: tuple[str, ...] = (
    "Context",
    "Execution",
    "Runtime",
    "Work Products",
    "Presentation",
)


def render_change_experiment_page() -> None:
    _render_experiment_page(
        changed_dir=CHANGED_DIR,
        page_title="Organizational Change Experiment",
        page_intro="The second major proof: **change organizational intelligence, "
                   "recompile, and downstream behavior changes -- without changing "
                   "any compiler or agent code.**",
        source_label="organizational intelligence",
        recompile_label="Recompile Against Changed Organization",
        session_prefix="experiment",
    )


def render_policy_change_experiment_page() -> None:
    _render_experiment_page(
        changed_dir=POLICY_CHANGED_DIR,
        page_title="Policy Change Experiment",
        page_intro="The third major proof: **change a policy, recompile, and "
                   "downstream behavior changes -- without changing any compiler "
                   "or agent code.**",
        source_label="policies",
        recompile_label="Recompile With Changed Policy",
        session_prefix="policy_experiment",
    )


def _render_experiment_page(
    changed_dir: Path,
    page_title: str,
    page_intro: str,
    source_label: str,
    recompile_label: str,
    session_prefix: str,
) -> None:
    """Generic stale/recompile/impact-comparison flow for both the
    Organizational Change (Phase 16) and Policy Change (Phase 17)
    demonstrations. Reuses `oic.cli.run_pipeline` / `oic.cli.run_experiment`
    unchanged (ADR-034/ADR-035/ADR-036)."""
    st.header(page_title)
    st.markdown(page_intro)
    st.code(
        "Enterprise Intelligence -- Baseline\n"
        "            |\n"
        "      Compile Pipeline\n"
        "            |\n"
        "         Baseline\n"
        "\n"
        "Enterprise Intelligence -- Changed\n"
        "            |\n"
        "      Recompile Pipeline\n"
        "            |\n"
        "          Changed\n"
        "\n"
        "             |\n"
        "       Impact Comparison",
        language=None,
    )
    st.caption(
        f"Baseline source: `{DATA_DIR}` (canonical, never modified). "
        f"Changed source: `{changed_dir}`."
    )

    request_paths = _available_requests()
    if not request_paths:
        st.warning(f"No request fixtures found under `{REQUESTS_DIR}`.")
        return
    default_index = next(
        (i for i, path in enumerate(request_paths) if path.name == "salesforce_request.yaml"),
        0,
    )
    request_choice = st.selectbox(
        "Request",
        request_paths,
        index=default_index,
        format_func=lambda path: path.name,
        key=f"{session_prefix}_request",
    )
    intent_choice = st.radio(
        "Intent",
        list(Intent),
        format_func=lambda intent: intent.value,
        key=f"{session_prefix}_intent",
    )
    st.caption(
        "Only the Execute intent produces downstream Execution/Runtime/Work "
        "Products/Presentation results to compare (ADR-019); other intents "
        "will show Context-only impact."
    )

    baseline_key = f"{session_prefix}_baseline"
    payload_key = f"{session_prefix}_payload"

    button_columns = st.columns(2)
    if button_columns[0].button("1. Compile Baseline", type="primary", key=f"{session_prefix}_compile_baseline"):
        st.session_state[baseline_key] = cli.run_pipeline(DATA_DIR, request_choice, intent_choice)
        st.session_state.pop(payload_key, None)
    if button_columns[1].button("Reset Demo", key=f"{session_prefix}_reset"):
        st.session_state.pop(baseline_key, None)
        st.session_state.pop(payload_key, None)

    baseline_payload = st.session_state.get(baseline_key)
    if baseline_payload is None:
        st.info("Click **Compile Baseline** to compile the pipeline against the canonical baseline "
                "organizational intelligence.")
        return

    st.success(f"Baseline compiled. Source snapshot: `{baseline_payload['context'].source_snapshot_id}`")

    experiment_payload = st.session_state.get(payload_key)
    if experiment_payload is None:
        # Check the recompile click *before* rendering the stale section, so
        # the same run that triggers recompilation shows only fresh results
        # -- never a leftover "STALE" banner alongside the new comparison.
        if st.button(f"2. {recompile_label}", type="primary", key=f"{session_prefix}_recompile"):
            experiment_payload = cli.run_experiment(DATA_DIR, changed_dir, request_choice, intent_choice)
            st.session_state[payload_key] = experiment_payload
        else:
            st.warning(
                f"The {source_label} has since changed (`{changed_dir}` differs "
                f"from `{DATA_DIR}`). The baseline results above are now **stale** with "
                "respect to the changed source until recompiled."
            )
            for stage in _EXPERIMENT_STAGE_LABELS:
                st.write(f"⚠️ {stage}: STALE (compiled against the previous {source_label})")
            return

    st.success(f"Recompiled against changed {source_label}.")
    _render_experiment_comparison(experiment_payload, DATA_DIR, changed_dir)


def _render_experiment_comparison(payload: dict, baseline_dir: Path, changed_dir: Path) -> None:
    baseline, changed, diff = payload["baseline"], payload["changed"], payload["diff"]

    st.divider()
    st.subheader("1. Organizational Intelligence")
    baseline_org = load_organization(baseline_dir)
    changed_org = load_organization(changed_dir)

    entity_diffs = _diff_records(baseline_org.entities, changed_org.entities)
    _render_record_diffs("Entities", entity_diffs)
    policy_diffs = _diff_records(baseline_org.policies, changed_org.policies)
    _render_record_diffs("Policies", policy_diffs)
    right_diffs = _diff_records(baseline_org.decision_rights, changed_org.decision_rights)
    _render_record_diffs("Decision Rights", right_diffs)

    _render_stage_diff(
        "2. Context Package",
        baseline["context"].source_snapshot_id != changed["context"].source_snapshot_id,
        diff["context"],
        _unchanged_fields(baseline["context"].model_dump(mode="json"), diff["context"]),
    )

    if "execution" in diff:
        _render_stage_diff(
            "3. Execution Specification",
            bool(diff["execution"]),
            diff["execution"],
            _unchanged_fields(baseline["execution"].model_dump(mode="json"), diff["execution"]),
        )
    else:
        st.subheader("3. Execution Specification")
        st.info(baseline.get("note", "Not compiled for this intent."))

    if "assessment" in diff:
        _render_stage_diff(
            "4. Runtime / Assessment Result",
            bool(diff["assessment"]),
            diff["assessment"],
            _unchanged_fields(baseline["assessment"].model_dump(mode="json"), diff["assessment"]),
        )
    else:
        st.subheader("4. Runtime / Assessment Result")
        st.info(baseline.get("note", "Not executed for this intent."))

    if "decision_record" in diff:
        st.subheader("5. Work Products (Decision Record)")
        _render_field_diff_table(diff["decision_record"])
    else:
        st.subheader("5. Work Products")
        st.info(baseline.get("note", "Not generated for this intent."))

    if "presentation_changed" in diff:
        st.subheader("6. Presentation Artifacts")
        for artifact_type, changed_flag in diff["presentation_changed"].items():
            marker = "🔄 changed" if changed_flag else "unchanged"
            st.write(f"- **{artifact_type}**: {marker}")
    else:
        st.subheader("6. Presentation Artifacts")
        st.info(baseline.get("note", "Not compiled for this intent."))


def _render_record_diffs(record_type: str, diffs: list[dict]) -> None:
    if diffs:
        st.markdown(f"**{record_type} that differ between baseline and changed source:**")
        for record_diff in diffs:
            st.json(record_diff, expanded=False)
    else:
        st.info(f"No {record_type.lower()} differences found between the two sources.")


def _diff_records(baseline_records, changed_records) -> list[dict]:
    """Generic, hard-coding-free diff of any list of Pydantic records that
    have an `id` field: any record added, removed, or changed in any field.
    Used for entities, policies, and decision rights (ADR-037)."""
    baseline_by_id = {record.id: record for record in baseline_records}
    changed_by_id = {record.id: record for record in changed_records}

    diffs: list[dict] = []
    for record_id in sorted(set(baseline_by_id) | set(changed_by_id)):
        before = baseline_by_id.get(record_id)
        after = changed_by_id.get(record_id)
        before_dump = before.model_dump(mode="json") if before else None
        after_dump = after.model_dump(mode="json") if after else None
        if canonical_json(before_dump) != canonical_json(after_dump):
            diffs.append({"id": record_id, "before": before_dump, "after": after_dump})
    return diffs


def _unchanged_fields(baseline_dump: dict, field_diff: dict) -> list[str]:
    excluded = {"run_id", "source_snapshot_id", "trace"}
    return sorted(set(baseline_dump) - set(field_diff) - excluded)


def _render_stage_diff(title: str, changed: bool, field_diff: dict, unchanged: list[str]) -> None:
    marker = "🔄 Recompiled with changes" if changed else "✅ Recompiled -- unchanged"
    st.subheader(f"{title} — {marker}")
    if field_diff:
        st.markdown("**What changed:**")
        _render_field_diff_table(field_diff)
    else:
        st.markdown("**What changed:** _Nothing -- this stage was recompiled but produced an equivalent result._")
    st.markdown("**What did not change:** " + (", ".join(unchanged) or "none"))


def _render_field_diff_table(field_diff: dict) -> None:
    if not field_diff:
        st.write("_No differences._")
        return
    for field, values in field_diff.items():
        with st.expander(field, expanded=False):
            st.markdown("**Before:**")
            st.json(values.get("before"), expanded=False)
            st.markdown("**After:**")
            st.json(values.get("after"), expanded=False)


def _require_run_payload() -> dict | None:
    payload = st.session_state.get("run_payload")
    if payload is None:
        st.info("No run yet. Go to the **Run** page, select a request and intent, and click Compile.")
    return payload


def render_context_page() -> None:
    st.header("Context")
    payload = _require_run_payload()
    if payload is None:
        return

    context = payload["context"]
    st.markdown(f"**Intent:** `{context.intent.value}`  **Objective:** `{context.objective}`")
    st.json(context.model_dump(mode="json"), expanded=False)


def render_execution_page() -> None:
    st.header("Execution")
    payload = _require_run_payload()
    if payload is None:
        return

    if "execution" not in payload:
        st.warning(payload.get("note", "Execution Compiler did not run for this intent."))
        return

    execution = payload["execution"]
    st.markdown(f"**Role:** `{execution.role}`  **Objective:** `{execution.objective}`")

    with st.expander("Agent boundary", expanded=True):
        st.markdown(
            "**Agent received:** Context Package, Execution Specification\n\n"
            "**Agent did NOT receive:** Raw Ontology, Complete Knowledge Graph, "
            "Unfiltered Enterprise Data"
        )

    st.json(execution.model_dump(mode="json"), expanded=False)


def render_results_page() -> None:
    st.header("Results")
    payload = _require_run_payload()
    if payload is None:
        return

    if "assessment" not in payload:
        st.warning(payload.get("note", "The runtime did not execute for this intent."))
        return

    assessment = payload["assessment"]
    st.markdown(f"**Escalation status:** `{assessment.escalation_status}`")
    st.markdown(f"**Recommended next action:** `{assessment.recommended_next_action}`")
    st.json(assessment.model_dump(mode="json"), expanded=False)

    with st.expander("Runtime events"):
        for event in payload.get("events", []):
            st.write(f"{event.timestamp} — **{event.stage}**: {event.detail}")


def render_artifacts_page() -> None:
    st.header("Artifacts")
    payload = _require_run_payload()
    if payload is None:
        return

    if "artifacts" not in payload:
        st.warning(payload.get("note", "No artifacts were compiled for this intent."))
        return

    artifacts = payload["artifacts"]
    selected = st.selectbox("Artifact", list(artifacts), key="selected_artifact")
    st.markdown(artifacts[selected].content)


def render_traceability_page() -> None:
    st.header("Traceability")
    payload = _require_run_payload()
    if payload is None:
        return

    if "artifacts" not in payload:
        st.warning(payload.get("note", "No traceability artifact was compiled for this intent."))
        return

    st.markdown(payload["artifacts"]["traceability"].content)


PAGE_RENDERERS = {
    "Home": render_home,
    "Pipeline": render_pipeline_page,
    "Intent Comparison": render_intent_comparison_page,
    "Organizational Change": render_change_experiment_page,
    "Policy Change": render_policy_change_experiment_page,
    "Run": render_run,
    "Context": render_context_page,
    "Execution": render_execution_page,
    "Results": render_results_page,
    "Artifacts": render_artifacts_page,
    "Traceability": render_traceability_page,
}


def main() -> None:
    st.set_page_config(page_title="Organizational Intelligence Compiler", layout="wide")
    st.sidebar.title("Organizational Intelligence Compiler")
    page = st.sidebar.radio("Navigate", PAGES, key="active_page")

    render_pipeline_nav()
    PAGE_RENDERERS[page]()


if __name__ == "__main__":
    main()
