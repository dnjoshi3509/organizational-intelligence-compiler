"""Command-line orchestration for the Organizational Intelligence Compiler.

Pipeline made usable without a UI (Phase 10):

    Request -> RequestIR -> Context Compiler -> ContextPackageIR
             -> Execution Compiler -> ExecutionSpecIR
             -> Stub Runtime -> AssessmentResultIR
             -> Work Products -> WorkProductIR
             -> Presentation Compiler -> Human Artifacts

This module is an orchestration layer only (ADR-027). It:
- Contains no compiler logic of its own.
- Resolves no organizational fact itself (every fact comes from calling
  `oic.loader`, `oic.request_normalizer`, `oic.compilers.context`,
  `oic.compilers.execution`, `oic.runtime.stub`, `oic.work_products`, and
  `oic.compilers.presentation` -- unmodified from earlier phases).
- Duplicates no policy logic.
- Never bypasses an IR boundary: each stage receives exactly the IR(s) its
  own module already declares as its contract.
- Introduces no new compiler. The only new logic here is argument parsing,
  console/JSON formatting, and a plain before/after dict diff for the
  `experiment` command (comparing two already-compiled outputs, not
  deriving new ones).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from .compilers.context import compile_context
from .compilers.execution import compile_execution
from .compilers.presentation import compile_presentation
from .context_comparison import compare_contexts
from .loader import DataValidationError, load_organization, load_request
from .models import ContextPackageIR, Intent, WorkProductIR, canonical_json
from .request_normalizer import RequestNormalizer
from .runtime.base import Runtime
from .runtime.factory import runtime_from_env
from .runtime.llm import LLMRuntime
from .runtime.stub import StubRuntime
from .work_products import DECISION_RECORD, compile_work_products


def _runtime_provider_name(runtime: Runtime) -> str:
    if isinstance(runtime, StubRuntime):
        return "stub"
    if isinstance(runtime, LLMRuntime):
        return "llm"
    return runtime.__class__.__name__

PIPELINE_STAGES: tuple[str, ...] = (
    "RequestIR",
    "Context Compiler",
    "Execution Compiler",
    "Runtime",
    "Work Products",
    "Presentation Compiler",
)

_NON_EXECUTE_NOTE = (
    "Execution Compiler, Runtime, Work Products, and Presentation Compiler were "
    "skipped: V1 defines a bounded agent action pattern for the Execute intent "
    "only (intent='{intent}'). See IMPLEMENTATION_PLAN.md ADR-019."
)


# ---------------------------------------------------------------------------
# Orchestration functions (no argparse/printing) -- these call only the
# existing compiler/runtime/work-product/presentation modules.
# ---------------------------------------------------------------------------


def run_pipeline(
    data_dir: str | Path,
    request_path: str | Path,
    intent: Intent,
    runtime: Runtime | None = None,
) -> dict[str, Any]:
    """Execute the complete pipeline for one (organization, request, intent).

    Returns a dict of stage results (model instances, not yet serialized)
    plus `stages_completed`, so callers (CLI printing, tests, the future
    Streamlit UI) can inspect exactly what ran without re-deriving it.

    `runtime` is an optional `Runtime` implementation. If not supplied,
    `runtime_from_env()` is used, defaulting to `StubRuntime` when no
    OpenAI/LLM configuration is present (Phase 18, ADR-038). The compiler
    stages themselves are completely provider-unaware.
    """
    if runtime is None:
        runtime = runtime_from_env()

    organization = load_organization(data_dir)
    human_request = load_request(request_path)
    request = RequestNormalizer(organization).normalize(human_request, intent=intent)
    context = compile_context(organization, request, intent)

    stages_completed = ["RequestIR", "Context Compiler"]
    payload: dict[str, Any] = {
        "request": request,
        "context": context,
        "stages_completed": stages_completed,
        "runtime_provider": _runtime_provider_name(runtime),
    }

    if intent is Intent.EXECUTE:
        execution = compile_execution(context)
        stages_completed.append("Execution Compiler")

        runtime_result = runtime.run(context, execution)
        stages_completed.append("Runtime")

        work_products = compile_work_products(context, execution, runtime_result.assessment)
        stages_completed.append("Work Products")

        artifacts = compile_presentation(work_products)
        stages_completed.append("Presentation Compiler")

        payload.update(
            execution=execution,
            assessment=runtime_result.assessment,
            events=runtime_result.events,
            work_products=work_products,
            artifacts=artifacts,
        )
    else:
        payload["note"] = _NON_EXECUTE_NOTE.format(intent=intent.value)

    return payload


def compare_intents(data_dir: str | Path, request_path: str | Path) -> dict[str, Any]:
    """Compile Execute/Decide/Explain contexts for the same request and
    compare them via `oic.context_comparison.compare_contexts` (Phase 4).
    """
    organization = load_organization(data_dir)
    human_request = load_request(request_path)
    normalizer = RequestNormalizer(organization)
    contexts: dict[Intent, ContextPackageIR] = {
        intent: compile_context(organization, normalizer.normalize(human_request, intent=intent), intent)
        for intent in (Intent.EXECUTE, Intent.DECIDE, Intent.EXPLAIN)
    }
    return {"contexts": contexts, "comparison": compare_contexts(contexts)}


def run_experiment(
    baseline_dir: str | Path,
    changed_dir: str | Path,
    request_path: str | Path,
    intent: Intent,
) -> dict[str, Any]:
    """Run the identical pipeline against baseline and changed organizational
    intelligence and diff the results, demonstrating actual pipeline
    recompilation rather than a fabricated comparison (WINDSURF.md section
    20; GOLDEN_DATA.md sections 24-25).
    """
    baseline = run_pipeline(baseline_dir, request_path, intent)
    changed = run_pipeline(changed_dir, request_path, intent)
    return {"baseline": baseline, "changed": changed, "diff": _diff_pipeline(baseline, changed)}


def _diff_pipeline(baseline: dict[str, Any], changed: dict[str, Any]) -> dict[str, Any]:
    diff: dict[str, Any] = {
        "context": _diff_model(
            baseline["context"], changed["context"], exclude={"run_id", "source_snapshot_id", "trace"}
        )
    }

    if "execution" in baseline and "execution" in changed:
        diff["execution"] = _diff_model(
            baseline["execution"], changed["execution"], exclude={"run_id", "source_snapshot_id", "trace"}
        )
    if "assessment" in baseline and "assessment" in changed:
        diff["assessment"] = _diff_model(
            baseline["assessment"], changed["assessment"], exclude={"run_id", "trace"}
        )
    if "work_products" in baseline and "work_products" in changed:
        baseline_dr = _work_product_by_type(baseline["work_products"], DECISION_RECORD)
        changed_dr = _work_product_by_type(changed["work_products"], DECISION_RECORD)
        diff["decision_record"] = _diff_dict(baseline_dr.data, changed_dr.data)
    if "artifacts" in baseline and "artifacts" in changed:
        diff["presentation_changed"] = {
            name: baseline["artifacts"][name].content != changed["artifacts"][name].content
            for name in baseline["artifacts"]
        }

    return diff


def _work_product_by_type(work_products: list[WorkProductIR], work_type: str) -> WorkProductIR:
    return next(wp for wp in work_products if wp.type == work_type)


def _diff_model(before: Any, after: Any, exclude: frozenset[str]) -> dict[str, Any]:
    return _diff_dict(before.model_dump(mode="json"), after.model_dump(mode="json"), exclude)


def _diff_dict(before: dict[str, Any], after: dict[str, Any], exclude: frozenset[str] = frozenset()) -> dict[str, Any]:
    keys = sorted(set(before) | set(after))
    differences: dict[str, Any] = {}
    for key in keys:
        if key in exclude:
            continue
        before_value, after_value = before.get(key), after.get(key)
        if canonical_json(before_value) != canonical_json(after_value):
            differences[key] = {"before": before_value, "after": after_value}
    return differences


# ---------------------------------------------------------------------------
# CLI wiring (argument parsing, console/JSON output).
# ---------------------------------------------------------------------------


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m oic.cli", description="Organizational Intelligence Compiler CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run the complete pipeline for one request and intent.")
    run_parser.add_argument("--data-dir", default="data")
    run_parser.add_argument("--request", required=True)
    run_parser.add_argument("--intent", required=True, choices=[intent.value for intent in Intent])
    run_parser.add_argument("--json", action="store_true", help="Emit canonical JSON instead of a console summary.")

    compare_parser = subparsers.add_parser(
        "compare-intents", help="Compile Execute/Decide/Explain for one request and compare them."
    )
    compare_parser.add_argument("--data-dir", default="data")
    compare_parser.add_argument("--request", required=True)
    compare_parser.add_argument("--json", action="store_true")

    experiment_parser = subparsers.add_parser(
        "experiment", help="Recompile the same request/intent against baseline and changed organizational intelligence."
    )
    experiment_parser.add_argument("--baseline", default="data")
    experiment_parser.add_argument("--changed", default="examples/changed")
    experiment_parser.add_argument("--request", default="data/requests/salesforce_request.yaml")
    experiment_parser.add_argument("--intent", default=Intent.EXECUTE.value, choices=[intent.value for intent in Intent])
    experiment_parser.add_argument("--json", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "run":
            return _handle_run(args)
        if args.command == "compare-intents":
            return _handle_compare_intents(args)
        if args.command == "experiment":
            return _handle_experiment(args)
    except (OSError, DataValidationError, LookupError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    parser.error(f"Unknown command: {args.command!r}")
    return 2  # pragma: no cover - argparse.error exits before this


def _print_stage_checklist(stages_completed: list[str]) -> None:
    print("Request")
    for stage in PIPELINE_STAGES:
        marker = "[x]" if stage in stages_completed else "[ ]"
        print(f"{marker} {stage}")


def _handle_run(args: argparse.Namespace) -> int:
    intent = Intent(args.intent)
    payload = run_pipeline(args.data_dir, args.request, intent)

    _print_stage_checklist(payload["stages_completed"])
    print()

    if args.json:
        print(canonical_json(_run_payload_for_serialization(payload)))
        return 0

    context = payload["context"]
    print(f"Intent: {intent.value}")
    print(f"Objective: {context.objective}")
    print(f"Escalations: {', '.join(context.escalations) or 'none'}")
    print(f"Missing information: {', '.join(context.missing_information) or 'none'}")

    if "assessment" in payload:
        assessment = payload["assessment"]
        print(f"Escalation status: {assessment.escalation_status}")
        print(f"Recommended next action: {assessment.recommended_next_action}")
        print()
        print(payload["artifacts"]["executive_summary"].content)

    if "note" in payload:
        print()
        print(payload["note"])

    return 0


def _run_payload_for_serialization(payload: dict[str, Any]) -> dict[str, Any]:
    serializable = {"stages_completed": payload["stages_completed"], "context": payload["context"]}
    for key in ("execution", "assessment", "events", "work_products", "artifacts", "note"):
        if key in payload:
            serializable[key] = payload[key]
    return serializable


def _handle_compare_intents(args: argparse.Namespace) -> int:
    payload = compare_intents(args.data_dir, args.request)

    if args.json:
        print(canonical_json(payload["comparison"]))
        return 0

    comparison = payload["comparison"]
    contexts = payload["contexts"]
    print("Intent Comparison")
    print(f"Common fields: {sorted(comparison['common_fields'])}")
    for intent in (Intent.EXECUTE, Intent.DECIDE, Intent.EXPLAIN):
        print(f"- {intent.value}: objective={contexts[intent].objective}")
    print(f"Omitted/deprioritized: {sorted(comparison['omitted_or_deprioritized'])}")
    return 0


def _handle_experiment(args: argparse.Namespace) -> int:
    intent = Intent(args.intent)
    payload = run_experiment(args.baseline, args.changed, args.request, intent)

    if args.json:
        print(canonical_json(payload["diff"]))
        return 0

    print("Change Propagation Experiment")
    print(f"Baseline: {args.baseline}")
    print(f"Changed:  {args.changed}")

    for stage, differences in payload["diff"].items():
        print()
        print(f"{stage} differences:")
        if not differences:
            print("  (none)")
            continue
        for key, value in differences.items():
            if isinstance(value, dict) and {"before", "after"} <= set(value):
                print(f"  {key}: {value['before']!r} -> {value['after']!r}")
            else:
                print(f"  {key}: {value}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
