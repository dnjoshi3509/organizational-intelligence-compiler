"""Deterministic Presentation Compiler — Phase 9.

Pipeline:

    list[WorkProductIR] -> Presentation Compiler -> Artifact (Markdown)

This is the third compiler (V1_SPECIFICATION.md section 23). It transforms
structure, organizes information into headings/tables/sections, and writes
human-readable summaries -- it does not discover new enterprise facts or
make new organizational decisions (V1_SPECIFICATION.md section 24; ADR-026).

Boundary:
- Consumes only `WorkProductIR` (per ADR-009: standard artifacts derive
  from `WorkProductIR`; this phase does not need the "approved upstream
  IRs for comparison/traceability" carve-out, because `WorkProductIR.data`
  and `.provenance` already carry forward everything needed -- see
  ADR-026).
- Never accepts or imports `OrganizationModel`.
- Never reads YAML, ontology, or raw policy files.
- Never calls an LLM.
- Every rendered fact is read directly from `WorkProductIR.data`/
  `.provenance`; nothing is computed by re-deriving organizational logic.
"""

from __future__ import annotations

from ..models import Artifact, Trace, WorkProductIR
from ..provenance import trace_chain
from ..work_products import (
    ARCHITECTURE,
    DECISION_RECORD,
    REQUIREMENTS,
    TEST_CASES,
    TEST_RESULTS,
)

EXECUTIVE_SUMMARY = "executive_summary"
TRACEABILITY = "traceability"


def compile_presentation(work_products: list[WorkProductIR]) -> dict[str, Artifact]:
    """Compile all seven Phase 9 artifacts from a set of `WorkProductIR`.

    Returns a dict keyed by artifact type so callers (tests, a future CLI/
    UI) can look up a specific artifact without re-deriving anything.
    """
    return {
        REQUIREMENTS: present_requirements(work_products),
        ARCHITECTURE: present_architecture(work_products),
        TEST_CASES: present_test_cases(work_products),
        TEST_RESULTS: present_test_results(work_products),
        DECISION_RECORD: present_decision_record(work_products),
        EXECUTIVE_SUMMARY: present_executive_summary(work_products),
        TRACEABILITY: present_traceability(work_products),
    }


def _by_type(work_products: list[WorkProductIR], work_type: str) -> WorkProductIR:
    for work_product in work_products:
        if work_product.type == work_type:
            return work_product
    raise LookupError(f"No work product of type '{work_type}' was supplied")


def _find_by_type(work_products: list[WorkProductIR], work_type: str) -> WorkProductIR | None:
    for work_product in work_products:
        if work_product.type == work_type:
            return work_product
    return None


def _heading(text: str, level: int = 1) -> str:
    return f"{'#' * level} {text}"


def _bullet_list(items: list[str]) -> str:
    if not items:
        return "_None._"
    return "\n".join(f"- {item}" for item in items)


def _kv_table(rows: dict[str, str], headers: tuple[str, str]) -> str:
    if not rows:
        return "_None._"
    lines = [f"| {headers[0]} | {headers[1]} |", "|---|---|"]
    lines.extend(f"| {key} | {value} |" for key, value in rows.items())
    return "\n".join(lines)


def _provenance_section(work_product: WorkProductIR) -> str:
    if not work_product.provenance:
        return _heading("Provenance", 2) + "\n\n_No provenance recorded._"
    lines = [f"- `{trace.item}` — {trace.reason}" for trace in work_product.provenance]
    return _heading("Provenance", 2) + "\n\n" + "\n".join(lines)


def present_requirements(work_products: list[WorkProductIR]) -> Artifact:
    work_product = _by_type(work_products, REQUIREMENTS)
    data = work_product.data

    sections = [
        _heading("Requirements"),
        f"**Objective:** {data.get('objective', '')}",
        f"**Change Summary:** {data.get('change_summary', '')}",
        _heading("Affected Systems", 2),
        _bullet_list(data.get("affected_systems", [])),
        _heading("Required Information", 2),
        _bullet_list(data.get("required_information", [])),
        _heading("Constraints", 2),
        _bullet_list(data.get("constraints", [])),
        _heading("Applicable Policies", 2),
        _bullet_list(data.get("applicable_policies", [])),
        _heading("Conditional Policies", 2),
        _bullet_list(data.get("conditional_policies", [])),
        _heading("Acceptance Conditions", 2),
        _bullet_list(data.get("acceptance_conditions", [])),
        _provenance_section(work_product),
    ]
    return Artifact(
        artifact_type=REQUIREMENTS,
        content="\n\n".join(sections),
        upstream_work_product_ids=[work_product.id],
    )


def present_architecture(work_products: list[WorkProductIR]) -> Artifact:
    work_product = _by_type(work_products, ARCHITECTURE)
    data = work_product.data

    impact_chain = data.get("impact_chain", [])
    impact_chain_text = (
        "\n".join(f"{index}. {step}" for index, step in enumerate(impact_chain, start=1))
        if impact_chain
        else "_None._"
    )

    sections = [
        _heading("Architecture / Impact Assessment"),
        _heading("Affected Systems", 2),
        _bullet_list(data.get("affected_systems", [])),
        _heading("Ownership", 2),
        _kv_table(data.get("ownership", {}), ("System", "Owner Team")),
        _heading("Governance Ownership", 2),
        _kv_table(data.get("governance_ownership", {}), ("Decision Right", "Holder Team")),
        _heading("Capabilities", 2),
        _bullet_list(data.get("capabilities", [])),
        _heading("Impact Chain", 2),
        impact_chain_text,
        _heading("Applicable Policies", 2),
        _bullet_list(data.get("applicable_policies", [])),
        _heading("Architectural Constraints", 2),
        _bullet_list(data.get("architectural_constraints", [])),
        _provenance_section(work_product),
    ]
    return Artifact(
        artifact_type=ARCHITECTURE,
        content="\n\n".join(sections),
        upstream_work_product_ids=[work_product.id],
    )


def present_test_cases(work_products: list[WorkProductIR]) -> Artifact:
    work_product = _by_type(work_products, TEST_CASES)
    cases = work_product.data.get("test_cases", [])

    lines = ["| ID | Category | Objective | Expected Outcome | Trace Ref |", "|---|---|---|---|---|"]
    for case in cases:
        trace_ref = case.get("trace_ref") or "_none_"
        lines.append(
            f"| {case['id']} | {case['category']} | {case['objective']} | "
            f"{case['expected_outcome']} | `{trace_ref}` |"
        )
    table = "\n".join(lines) if cases else "_No test cases._"

    detail_sections = []
    for case in cases:
        detail_sections.append(
            "\n".join(
                [
                    _heading(f"{case['id']}: {case['objective']}", 3),
                    f"**Preconditions:** {', '.join(case.get('preconditions', [])) or 'None'}",
                    f"**Inputs:** {', '.join(case.get('inputs', [])) or 'None'}",
                    f"**Expected Outcome:** {case['expected_outcome']}",
                    f"**Trace Ref:** `{case.get('trace_ref') or 'none'}`",
                ]
            )
        )

    sections = [
        _heading("Test Cases"),
        table,
        _heading("Test Case Detail", 2),
        "\n\n".join(detail_sections) if detail_sections else "_None._",
        _provenance_section(work_product),
    ]
    return Artifact(
        artifact_type=TEST_CASES,
        content="\n\n".join(sections),
        upstream_work_product_ids=[work_product.id],
    )


def present_test_results(work_products: list[WorkProductIR]) -> Artifact:
    work_product = _by_type(work_products, TEST_RESULTS)
    data = work_product.data
    results = data.get("results", [])

    lines = ["| Test ID | Category | Status | Evidence |", "|---|---|---|---|"]
    for result in results:
        lines.append(
            f"| {result['test_id']} | {result['category']} | {result['status']} | {result['evidence']} |"
        )
    table = "\n".join(lines) if results else "_No test results._"

    sections = [
        _heading("Test Results"),
        f"**Escalation Status:** {data.get('escalation_status', '')}",
        f"**Assessment Performed:** {data.get('assessment_performed', False)}",
        table,
        _provenance_section(work_product),
    ]
    return Artifact(
        artifact_type=TEST_RESULTS,
        content="\n\n".join(sections),
        upstream_work_product_ids=[work_product.id],
    )


def present_decision_record(work_products: list[WorkProductIR]) -> Artifact:
    work_product = _by_type(work_products, DECISION_RECORD)
    data = work_product.data

    sections = [
        _heading("Decision Record"),
        f"**Question:** {data.get('question', '')}",
        f"**Decision:** {data.get('decision', '')}",
        _heading("Decision Authority", 2),
        _bullet_list(data.get("decision_authority", [])),
        f"**Recommendation:** {data.get('recommendation', '')}",
        _heading("Conditions", 2),
        _bullet_list(data.get("conditions", [])),
        _heading("Unresolved Information", 2),
        _bullet_list(data.get("unresolved_information", [])),
        f"**Escalation Status:** {data.get('escalation_status', '')}",
        _heading("Uncertainty", 2),
        _bullet_list(data.get("uncertainty", [])),
        _provenance_section(work_product),
    ]
    return Artifact(
        artifact_type=DECISION_RECORD,
        content="\n\n".join(sections),
        upstream_work_product_ids=[work_product.id],
    )


def present_executive_summary(work_products: list[WorkProductIR]) -> Artifact:
    """Summarize requested change, affected systems, ownership, key
    policies, missing information, assessment outcome, escalation status,
    and recommended next action -- reading only already-compiled
    `WorkProductIR.data` (Task 9.6). Invents nothing beyond what those work
    products already contain.
    """
    requirements = _find_by_type(work_products, REQUIREMENTS)
    architecture = _find_by_type(work_products, ARCHITECTURE)
    decision_record = _find_by_type(work_products, DECISION_RECORD)
    test_results = _find_by_type(work_products, TEST_RESULTS)

    requested_change = requirements.data.get("objective", "") if requirements else ""
    affected_systems = requirements.data.get("affected_systems", []) if requirements else []
    ownership = architecture.data.get("ownership", {}) if architecture else {}
    key_policies = requirements.data.get("applicable_policies", []) if requirements else []
    missing_information = (
        requirements.data.get("required_information", []) if requirements else []
    )
    decision = decision_record.data.get("decision", "") if decision_record else ""
    escalation_status = (
        decision_record.data.get("escalation_status", "")
        if decision_record
        else (test_results.data.get("escalation_status", "") if test_results else "")
    )
    recommendation = decision_record.data.get("recommendation", "") if decision_record else ""

    sections = [
        _heading("Executive Summary"),
        f"**Requested Change:** {requested_change}",
        _heading("Affected Systems", 2),
        _bullet_list(affected_systems),
        _heading("Ownership", 2),
        _kv_table(ownership, ("System", "Owner Team")),
        _heading("Key Policies", 2),
        _bullet_list(key_policies),
        _heading("Missing Information", 2),
        _bullet_list(missing_information),
        f"**Assessment Outcome:** {decision}",
        f"**Escalation Status:** {escalation_status}",
        f"**Recommended Next Action:** {recommendation}",
    ]

    upstream = [wp.id for wp in (requirements, architecture, decision_record, test_results) if wp]
    return Artifact(
        artifact_type=EXECUTIVE_SUMMARY,
        content="\n\n".join(sections),
        upstream_work_product_ids=upstream,
    )


def present_traceability(work_products: list[WorkProductIR]) -> Artifact:
    """Render a human-readable chain:

        Work Product -> Assessment/Context Trace -> Policy/Organizational Fact

    Reuses `oic.provenance.trace_chain` (the same chain-walking algorithm
    Phase 5 uses for "why is this here?") over each work product's own
    `provenance` list -- no `OrganizationModel`, no new provenance
    mechanism (ADR-026).
    """
    decision_record = _find_by_type(work_products, DECISION_RECORD)
    test_cases_wp = _find_by_type(work_products, TEST_CASES)

    items_to_trace: list[tuple[str, WorkProductIR]] = []
    if decision_record is not None:
        for right_id in decision_record.data.get("decision_authority", []):
            items_to_trace.append((f"decision_right:{right_id}", decision_record))
    if test_cases_wp is not None:
        for case in test_cases_wp.data.get("test_cases", []):
            trace_ref = case.get("trace_ref")
            if trace_ref:
                items_to_trace.append((trace_ref, test_cases_wp))

    sections = [_heading("Traceability")]
    if not items_to_trace:
        sections.append("_No traceable items were available._")
    for item, work_product in items_to_trace:
        chain = trace_chain(work_product.provenance, item)
        sections.append(_render_trace_chain_section(item, work_product, chain))

    upstream_ids: list[str] = []
    for wp in (decision_record, test_cases_wp):
        if wp is not None and wp.id not in upstream_ids:
            upstream_ids.append(wp.id)

    return Artifact(
        artifact_type=TRACEABILITY,
        content="\n\n".join(sections),
        upstream_work_product_ids=upstream_ids,
    )


def _render_trace_chain_section(
    item: str,
    work_product: WorkProductIR,
    chain: list[Trace],
) -> str:
    lines = [
        _heading(item, 2),
        f"Work Product: `{work_product.id}` ({work_product.type})",
    ]
    if not chain:
        lines.append("_No trace chain available for this item._")
        return "\n\n".join(lines)

    for step in chain:
        lines.append(f"  ↓\n`{step.item}` — {step.reason} (path: {' → '.join(step.path)})")
    terminal_fact = chain[-1].path[-1] if chain[-1].path else None
    if terminal_fact:
        lines.append(f"  ↓\n**Terminal fact:** `{terminal_fact}`")

    return "\n\n".join(lines)
