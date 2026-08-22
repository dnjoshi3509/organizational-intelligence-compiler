"""Provenance and traceability queries over a compiled ContextPackageIR.

Phase 5 makes the Context Compiler's existing `Trace` metadata explicitly
queryable: given a compiled `ContextPackageIR` (and the `OrganizationModel`
it was compiled from), answer "why is this context item here?" by walking
the chain of `Trace` entries back to the underlying organizational fact,
policy, or relationship:

    Intent-specific derived item
            |
            v
    (context-to-derived-item trace)
            |
            v
    Applicable / conditional policy
            |
            v
    (source-to-context trace)
            |
            v
    Source organizational fact / relationship / change type

This module is provenance *metadata about compilation*, not a separate
compilation stage (ADR-018): it performs no new entity/policy/relationship
resolution, invents no facts, and never mutates the `ContextPackageIR` or
`OrganizationModel` it reads. It is pure and deterministic, like the
Context Compiler itself.
"""

from __future__ import annotations

from .models import ContextPackageIR, Explanation, OrganizationModel, Trace

# Prefixes checked, in priority order, when looking for the trace entry that
# explains *why* a given trace's source applies. A "decision_right:*" or
# "decision_owner" trace's source_id is a policy id; if that policy is
# unconditionally applicable there is a matching "policy:<id>" trace, and if
# it is conditional there is a matching "conditional_policy:<id>" trace
# instead. "owner:<id>" lets an entity-sourced trace (e.g. a Explain benefit
# derived from a system) chain to that system's ownership relationship.
_UPSTREAM_ITEM_PREFIXES = ("policy:", "conditional_policy:", "owner:")


def explain(
    organization: OrganizationModel,
    context: ContextPackageIR,
    item: str,
) -> Explanation:
    """Explain why `item` (a `Trace.item` key) is present in `context`.

    Walks the trace chain from `item` back to the terminal organizational
    fact it ultimately depends on.

    Raises:
        ValueError: if `context` was not compiled from `organization`
            (source_snapshot_id mismatch) -- explanations must not be
            constructed against the wrong source.
        LookupError: if no trace entry exists for `item`.
    """
    if context.source_snapshot_id != organization.source_snapshot_id:
        raise ValueError(
            "Context was not compiled from the given organization snapshot: "
            f"context.source_snapshot_id={context.source_snapshot_id!r} != "
            f"organization.source_snapshot_id={organization.source_snapshot_id!r}"
        )

    steps = trace_chain(context.trace, item)
    if not steps:
        raise LookupError(f"No trace entry found for context item '{item}'")

    reasons = _dedupe_consecutive(step.reason for step in steps)
    terminal_fact = steps[-1].path[-1] if steps[-1].path else None

    return Explanation(
        context_item=item,
        run_id=context.run_id,
        source_snapshot_id=context.source_snapshot_id,
        intent=context.intent,
        steps=steps,
        reasons=reasons,
        terminal_fact=terminal_fact,
    )


def explain_decision_right(
    organization: OrganizationModel,
    context: ContextPackageIR,
    name: str,
) -> Explanation:
    """Convenience lookup for questions like "Why is Architecture Review
    Required?": explain a decision right by its display name (e.g.
    "Architecture Review") or local id (e.g. "architecture_review") without
    the caller needing to know the internal `Trace.item` key format.
    """
    right_id = _resolve_decision_right_id(organization, name)
    if right_id is None:
        raise LookupError(f"No decision right matches '{name}'")
    return explain(organization, context, f"decision_right:{right_id}")


def _resolve_decision_right_id(organization: OrganizationModel, name: str) -> str | None:
    normalized = name.strip().lower().replace(" ", "_")
    for right in organization.decision_rights:
        local_id = right.id.split(".", 1)[-1]
        display = right.name.strip().lower().replace(" ", "_")
        if normalized in (local_id, display, right.id.lower()):
            return right.id
    return None


def trace_chain(traces: list[Trace], item: str) -> list[Trace]:
    """Walk a flat list of `Trace` entries from `item` back to the trace it
    ultimately depends on, nearest-to-source-first.

    This is the public, organization-independent half of `explain()`'s
    chain-walking logic (`explain()` adds only the snapshot-consistency
    guard and `Explanation` packaging on top of this). It operates on any
    flat `Trace` list -- including a `WorkProductIR.provenance` list, which
    already carries the relevant `ContextPackageIR`/`AssessmentResultIR`
    trace entries forward (Phase 7/8) -- so Phase 9's Presentation Compiler
    can reuse this exact algorithm without needing an `OrganizationModel`
    or `ContextPackageIR` at all (see IMPLEMENTATION_PLAN.md ADR-026).
    """
    traces_by_item = {trace.item: trace for trace in traces}
    chain: list[Trace] = []
    visited: set[str] = set()
    current: str | None = item

    while current is not None and current not in visited:
        visited.add(current)
        trace = traces_by_item.get(current)
        if trace is None:
            break
        chain.append(trace)
        current = _upstream_item(trace, traces_by_item)

    return chain


def _upstream_item(trace: Trace, traces_by_item: dict[str, Trace]) -> str | None:
    for prefix in _UPSTREAM_ITEM_PREFIXES:
        candidate = f"{prefix}{trace.source_id}"
        if candidate != trace.item and candidate in traces_by_item:
            return candidate
    return None


def _dedupe_consecutive(values) -> list[str]:
    result: list[str] = []
    for value in values:
        if not result or result[-1] != value:
            result.append(value)
    return result
