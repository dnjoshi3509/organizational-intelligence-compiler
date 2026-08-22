"""Structured Work Products — Phase 8.

Pipeline:

    ContextPackageIR + ExecutionSpecIR + AssessmentResultIR
            -> deterministic assembly
            -> WorkProductIR (Requirements, Architecture, Test Cases,
                               Test Results, Decision Record)

This module is deliberately *not* placed under `oic.compilers`: it is not a
fourth compiler (ADR-023). It performs no organizational-intelligence
interpretation of its own -- every field is assembled from data already
produced by the Context Compiler (Phase 3/4), Execution Compiler (Phase 6),
and Stub Runtime (Phase 7). It:

- Never imports or accepts `OrganizationModel`, and never reads YAML.
- Never calls an LLM or an external system.
- Reuses the existing `Trace` provenance model (via `context.trace` /
  `assessment.trace`, which already carries `context.trace` forward per
  Phase 7) rather than inventing a second provenance mechanism.
- Never reports a test as passing, or a fact as resolved, when the
  compiled artifacts show it was missing, blocked, or escalated.
"""

from __future__ import annotations

from .models import AssessmentResultIR, ContextPackageIR, ExecutionSpecIR, Trace, WorkProductIR

REQUIREMENTS = "requirements"
ARCHITECTURE = "architecture"
TEST_CASES = "test_cases"
TEST_RESULTS = "test_results"
DECISION_RECORD = "decision_record"


def compile_work_products(
    context: ContextPackageIR,
    execution: ExecutionSpecIR,
    assessment: AssessmentResultIR,
) -> list[WorkProductIR]:
    """Assemble the five Phase 8 work products from already-compiled
    artifacts. Deterministic: the same three inputs always produce
    semantically equivalent output (see tests and ADR-024).
    """
    test_cases = _build_test_cases(context)
    return [
        _build_requirements(context, assessment),
        _build_architecture(context, assessment),
        _build_test_case_work_product(context, assessment, test_cases),
        _build_test_results(context, assessment, test_cases),
        _build_decision_record(context, assessment),
    ]


def _local_name(identifier: str) -> str:
    return identifier.split(".", 1)[-1].replace("_", " ")


def _wrap(
    work_type: str,
    context: ContextPackageIR,
    assessment: AssessmentResultIR,
    data: dict[str, object],
    provenance: list[Trace],
) -> WorkProductIR:
    # Reuse the runtime's own escalation-status vocabulary (Phase 7) rather
    # than inventing a second, work-product-specific status vocabulary.
    return WorkProductIR(
        type=work_type,
        id=f"wp.{work_type}.{context.run_id}",
        status=assessment.escalation_status,
        data=data,
        provenance=provenance,
        upstream_ir_ids=[context.run_id],
    )


def _build_requirements(context: ContextPackageIR, assessment: AssessmentResultIR) -> WorkProductIR:
    acceptance_conditions = [
        f"{field.replace('_', ' ')} must be known." for field in context.missing_information
    ]
    if context.decision_rights:
        acceptance_conditions.append("Required governance approvals must be obtained.")

    data = {
        "objective": context.objective,
        "change_summary": (
            "; ".join(context.dependencies) if context.dependencies else context.objective
        ),
        "affected_systems": list(context.resolved_entities.get("systems", [])),
        "required_information": list(context.missing_information),
        "constraints": list(context.constraints),
        "applicable_policies": list(context.applicable_policies),
        "conditional_policies": list(context.conditional_policies),
        "acceptance_conditions": acceptance_conditions,
    }
    return _wrap(REQUIREMENTS, context, assessment, data, list(context.trace))


def _build_architecture(context: ContextPackageIR, assessment: AssessmentResultIR) -> WorkProductIR:
    ownership = {
        trace.source_id: trace.path[-1]
        for trace in context.trace
        if trace.item.startswith("owner:") and len(trace.path) >= 3
    }
    governance_ownership = {
        trace.path[1]: trace.path[-1]
        for trace in context.trace
        if trace.item.startswith("handoff:") and len(trace.path) >= 3
    }

    data = {
        "affected_systems": list(context.resolved_entities.get("systems", [])),
        "owner_teams": list(context.resolved_entities.get("owner_teams", [])),
        "ownership": ownership,
        "capabilities": list(context.resolved_entities.get("capabilities", [])),
        "impact_chain": list(context.dependencies),
        "applicable_policies": list(context.applicable_policies),
        "governance_ownership": governance_ownership,
        "architectural_constraints": [
            f"{_local_name(right)} required before proceeding." for right in context.decision_rights
        ],
    }
    return _wrap(ARCHITECTURE, context, assessment, data, list(context.trace))


def _build_test_cases(context: ContextPackageIR) -> list[dict[str, object]]:
    """Derive structured test cases from requirements, policies, missing
    information, and dependencies already present on `context` (Task 8.3).
    Each case records its own `category` so `_build_test_results` can
    honestly determine pass/fail/not-run from the actual runtime outcome
    rather than fabricating a result.
    """
    cases: list[dict[str, object]] = []
    counter = 1

    def add(
        *,
        category: str,
        objective: str,
        preconditions: list[str],
        inputs: list[str],
        expected_outcome: str,
        trace_ref: str | None,
    ) -> None:
        nonlocal counter
        cases.append(
            {
                "id": f"TEST-{counter:03d}",
                "category": category,
                "objective": objective,
                "preconditions": preconditions,
                "inputs": inputs,
                "expected_outcome": expected_outcome,
                "trace_ref": trace_ref,
            }
        )
        counter += 1

    systems = list(context.resolved_entities.get("systems", []))
    for system_id in systems:
        add(
            category="connectivity",
            objective=f"Validate {system_id} connectivity.",
            preconditions=[f"{system_id} reference resolved"],
            inputs=[system_id],
            expected_outcome="Connection established.",
            trace_ref=f"owner:{system_id}",
        )

    if context.dependencies:
        add(
            category="completeness",
            objective="Validate data completeness across the integration.",
            preconditions=list(context.dependencies),
            inputs=systems,
            expected_outcome="All required data fields are present.",
            trace_ref=None,
        )

    for field in context.missing_information:
        add(
            category="missing_information",
            objective=f"Validate {field.replace('_', ' ')} against requirement.",
            preconditions=[f"{field} supplied"],
            inputs=[field],
            expected_outcome=f"{field.replace('_', ' ')} is known and within policy.",
            trace_ref=None,
        )

    if systems and context.dependencies:
        add(
            category="availability",
            objective="Validate availability of integrated data to consuming systems.",
            preconditions=list(context.dependencies),
            inputs=systems,
            expected_outcome="Data is available to all consuming systems.",
            trace_ref=None,
        )

    return cases


def _build_test_case_work_product(
    context: ContextPackageIR,
    assessment: AssessmentResultIR,
    test_cases: list[dict[str, object]],
) -> WorkProductIR:
    return _wrap(TEST_CASES, context, assessment, {"test_cases": test_cases}, list(context.trace))


def _build_test_results(
    context: ContextPackageIR,
    assessment: AssessmentResultIR,
    test_cases: list[dict[str, object]],
) -> WorkProductIR:
    """Derive results from the *actual* runtime action log (Phase 7), never
    fabricating success for a blocked/escalated run (Task 8.4).
    """
    create_assessment_performed = any(
        entry.get("action") == "create_assessment" and entry.get("status") == "performed"
        for entry in assessment.action_log
    )

    results = []
    for case in test_cases:
        if not create_assessment_performed:
            status, evidence = (
                "NOT_RUN",
                "Assessment could not be performed; the run was escalated before execution.",
            )
        elif case["category"] == "missing_information":
            field = case["inputs"][0]
            status, evidence = "FAIL", f"'{field}' is present in missing_information."
        else:
            status, evidence = "PASS", "No blocking issue identified for this check."
        results.append({"test_id": case["id"], "category": case["category"], "status": status, "evidence": evidence})

    data = {
        "results": results,
        "escalation_status": assessment.escalation_status,
        "assessment_performed": create_assessment_performed,
    }
    return _wrap(TEST_RESULTS, context, assessment, data, list(assessment.trace))


def _build_decision_record(context: ContextPackageIR, assessment: AssessmentResultIR) -> WorkProductIR:
    decision_by_status = {
        "ready": "approved",
        "information_required": "conditional_approval",
        "escalation_required": "escalation_required",
    }
    decision = decision_by_status.get(assessment.escalation_status, "conditional_approval")

    conditions = [_local_name(right) for right in context.decision_rights]
    if context.missing_information:
        conditions.append("missing data characteristics")

    data = {
        "question": f"Should '{context.objective}' proceed for run '{context.run_id}'?",
        "decision": decision,
        "decision_authority": list(context.decision_rights),
        "recommendation": assessment.recommended_next_action,
        "supporting_context": {
            "applicable_policies": list(context.applicable_policies),
            "conditional_policies": list(context.conditional_policies),
            "dependencies": list(context.dependencies),
        },
        "conditions": conditions,
        "unresolved_information": list(assessment.missing_information),
        "escalation_status": assessment.escalation_status,
        "uncertainty": list(assessment.uncertainty),
    }
    return _wrap(DECISION_RECORD, context, assessment, data, list(assessment.trace))
