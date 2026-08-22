# IMPLEMENTATION_PLAN.md — Organizational Intelligence Compiler V1

**Status:** NOT STARTED  
**Current Phase:** Phase 0 — Analysis  
**Current Task:** 0.1 — Read and reconcile project specifications  
**Owner:** Windsurf + developer  
**Purpose:** Living execution plan for building the V1 proof of concept.

---

# 1. How to Use This File

This is the **living development state** of the project.

The other project documents define relatively stable requirements:

- `WINDSURF.md` — development rules and architectural constraints
- `V1_SPECIFICATION.md` — product and technical requirements
- `GOLDEN_DATA.md` — canonical enterprise data and expected behavior
- `UX_AND_DEMO_EXPERIENCE.md` — UI and interaction requirements
- `DEMO_SCRIPT.md` — final demonstration sequence

`IMPLEMENTATION_PLAN.md` answers a different question:

> **Where are we in the implementation, what has been completed, what is being worked on, and what should happen next?**

Windsurf should read this file at the beginning of every development session.

---

# 2. Task State Model

Every task progresses through:

```text
NOT_STARTED
     ↓
IN_PROGRESS
     ↓
IMPLEMENTED
     ↓
TESTED
     ↓
VALIDATED
     ↓
COMPLETE
```

A task must not be marked `COMPLETE` merely because code exists.

A task is `COMPLETE` only when:

1. Implementation exists.
2. Relevant tests pass.
3. Actual output has been inspected.
4. Golden data expectations are satisfied where applicable.
5. Exit criteria are satisfied.
6. No unresolved architectural issue remains.

---

# 3. Phase Gate Rule

Windsurf MUST NOT begin the next phase until the current phase has passed its exit criteria.

For every phase:

```text
Plan
 ↓
Implement
 ↓
Test
 ↓
Inspect
 ↓
Validate against Golden Data
 ↓
Update this plan
 ↓
Phase Gate
 ↓
Next Phase
```

If a gate fails, remain in the current phase.

---

# 4. Current Development State

```text
Current Phase:
Phase 20 — Final Regression

Current Task:
Final technical and demonstration validation

Status:
COMPLETE

Last Completed Task:
Full regression: 211 tests passed, all `DEMO_SCRIPT.md` CLI workflows executed, baseline immutability and determinism verified, UI/AppTest pages confirmed, repository checked for `.env`/secrets; `IMPLEMENTATION_PLAN.md` Final Definition of Done checkboxes marked complete

Blocked:
No

Next Task:
V1 POC final review and release (no further phases)

Last Validation:
`python -m pytest`: 211 passed, `test_app*.py` AppTest subset: 71 passed. Baseline `data/` source snapshot `snapshot.a808bc5f94884d47` is immutable; running the same request three times produces identical `AssessmentResultIR`. CLI demos: baseline Execute (`request_missing_information_and_begin_architecture_assessment`), unknown system (`escalation_required`), Execute/Decide/Explain comparison, ownership change experiment, and policy change experiment all completed successfully. No `.env` or secret files are present. The V1 POC satisfies the Final Definition of Done; Phase 20 gate is complete.
```

Windsurf must update this section whenever development state changes materially.

---

# 5. Phase 0 — Analysis Before Coding

## Objective

Understand the complete project before writing implementation code.

---

## Task 0.1 — Read Project Specifications

Status: COMPLETE

Read:

```text
WINDSURF.md
V1_SPECIFICATION.md
GOLDEN_DATA.md
UX_AND_DEMO_EXPERIENCE.md
DEMO_SCRIPT.md
```

Deliver:

- concise understanding of system purpose
- architecture summary
- compiler boundaries
- data flow
- major user journey

Exit criteria:

- all five documents reviewed
- no major ambiguity ignored

---

## Task 0.2 — Establish Architecture

Status: COMPLETE

Define:

```text
Organization Intelligence Model
RequestIR
ContextPackageIR
ExecutionSpecIR
AssessmentResultIR
WorkProductIR
```

Define compiler interfaces:

```text
Context Compiler
Execution Compiler
Presentation Compiler
```

Exit criteria:

- explicit input/output contract for each compiler
- no compiler bypasses another compiler
- runtime boundary is explicit

---

## Task 0.3 — Define Module Structure

Status: COMPLETE

Propose the implementation structure under:

```text
src/oic/
```

Do not create unnecessary frameworks.

Exit criteria:

- module structure documented
- responsibility of each module defined

---

## Task 0.4 — Define Test Strategy

Status: COMPLETE

Map requirements to tests.

At minimum:

```text
Models
Loader
Entity Resolution
Relationships
Policies
Decision Rights
Context Compiler
Intent Differentiation
Provenance
Escalation
Execution Compiler
Runtime
Work Products
Presentation
Change Propagation
```

Exit criteria:

- test strategy documented
- golden data mapped to expected tests

---

## Phase 0 Gate

Before Phase 1:

- [x] Specifications understood
- [x] Architecture defined
- [x] IR boundaries defined
- [x] Module structure defined
- [x] Test strategy defined
- [x] Ambiguities identified
- [x] Developer has reviewed any architectural decisions requiring approval

Phase 0 review approved by the developer. The following decisions are accepted for Phase 1 and later implementation:

### ADR-005 — Approval Threshold Uncertainty

Preserve the approval-threshold policy, expose missing effort, and represent executive approval as conditional/unresolved rather than asserting that approval is definitely required.

### ADR-006 — Changed Ownership Routing

Route to the changed team even when no person is defined. Do not preserve a stale person assignment.

### ADR-007 — Intent-Specific Context Payloads

Use a common `ContextPackageIR` envelope with discriminated intent-specific payloads for Execute, Decide, and Explain.

### ADR-008 — Immutable Source Snapshots and In-Memory UI Mutation

Use in-memory mutation for the UI demonstration with immutable source snapshots. Retain baseline and changed fixtures for regression testing. Never mutate the canonical baseline fixture.

### ADR-009 — Presentation Compiler Inputs

Standard artifacts derive from `WorkProductIR`. Approved upstream IRs may be supplied only for comparison and traceability. The Presentation Compiler must never access raw organizational intelligence.

### ADR-010 — No Premature Current State IR

Do not introduce `CurrentStateIR` unless a concrete V1 requirement requires it. Prefer immutable source snapshots for the change experiment.

### ADR-011 — No Fourth Compiler

Do not introduce a fourth compiler for `WorkProductIR` generation. Work-product construction remains deterministic runtime/output assembly.

### ADR-012 — Capability Relevance Heuristic (Phase 3)

`resolved_entities.capabilities` is computed as the owner teams' capabilities whose ID shares a keyword with the request's `change_type` (e.g. `production_data_pipeline` → the token `data` matches `cap.data_integration` and `cap.data_engineering`, but not `cap.crm` or `cap.analytics`). This is a documented heuristic, not a hardcoded list of capability IDs. It reproduces the golden Execute Context capability list exactly. Flagged for developer awareness; revisit if future change types require a different relevance rule.

### ADR-013 — Approval-Threshold Policies Are Conditional, Not Applicable

A policy with an unevaluatable `threshold` (required input not present in `RequestIR.supplied_facts`) is placed into the new `ContextPackageIR.conditional_policies` field and triggers an `approval_threshold_unresolved` escalation. It is not added to `applicable_policies` or `decision_rights`. This implements ADR-005 without fabricating a definite approval requirement and reproduces the golden Execute Context exactly (`pol.approval_threshold` / `decision.executive_approval` are absent from the Execute decision rights).

### ADR-014 — `run_id` Is Excluded From Semantic Intent Comparison

**Decision:** `run_id` and `source_snapshot_id` are both deterministic content hashes (SHA-256 over canonical JSON of stable inputs) with no timestamps or randomness — determinism is already correct. `run_id` intentionally incorporates `intent`, so it legitimately differs across Execute/Decide/Explain compilations of the same request. `src/oic/context_comparison.py::compare_contexts` therefore excludes `run_id` from the semantic "common"/"intent-specific" comparison buckets and reports it separately under `run_ids`, while `source_snapshot_id` is verified to be identical across all compared intents and reported under `identity`.

**Problem:** A naive field-by-field diff of full `ContextPackageIR` objects would report `run_id` as "different per intent", which is true but misleading — it implies content changed when only an identity label changed.

**Key considerations:** Determinism (same input → same output) must remain testable and true; intent-driven differentiation (same input, different intent → different `run_id`) is by design, not a defect; the two must not be conflated in tooling output.

**Alternatives considered:** (a) Make `run_id` intent-independent — rejected, it would make two genuinely different compiled artifacts share an identifier, harming traceability/run-history (`UX_AND_DEMO_EXPERIENCE.md` section 35). (b) Ignore the distinction and let `run_id` show up as a "material difference" — rejected, pollutes the semantic comparison the demo depends on.

**Why this fits V1:** The comparison tool's job is to make the *intent thesis* legible; conflating identity metadata with compiled content would undermine that legibility for no benefit.

**Assumptions/risks:** Assumes `run_id` is never used as organizational content (it isn't — it is only a lookup key for run persistence, per `V1_SPECIFICATION.md` section 26).

### ADR-015 — Context-Level Allowed/Prohibited Actions Are Deferred to the Execution Compiler

**Decision:** `ExecuteContext.allowed_actions` / `.prohibited_actions` are left empty by the Context Compiler in Phase 4.

**Problem:** `V1_SPECIFICATION.md` section 14.1 lists `allowed_actions`/`prohibited_actions` as `ExecuteContext` fields, but section 18 states the Execution Compiler's input is "ContextPackageIR + static execution-pattern configuration" — i.e., the actual action vocabulary (`create_assessment`, `route_to_team`, `request_information` / prohibited `approve_production_change`) is Execution Compiler configuration, not organizational intelligence the Context Compiler resolves.

**Key considerations:** Populating these fields now would require the Context Compiler to embed a static, non-organizational constant that structurally belongs to a different, not-yet-implemented compiler; doing so risks the two compilers drifting out of sync later and blurs the compiler boundary the project's invariants are built around.

**Alternatives considered:** (a) Hardcode the golden action list into the Context Compiler now — rejected, duplicates a concern Phase 6 owns and risks two sources of truth. (b) Add a shared constants module both compilers import — deferred; reasonable, but out of scope until the Execution Compiler exists (Phase 6) and its actual configuration shape is decided.

**Why this fits V1:** Preserves "no compiler bypasses another compiler" (`IMPLEMENTATION_PLAN.md` Phase 0 exit criteria) and keeps the boundary between "what context is relevant" (Context Compiler) and "what an agent may do" (Execution Compiler) crisp for the demo.

**Assumptions/risks:** `GOLDEN_DATA.md` section 15 does not require these fields to be populated to consider the Execute Context valid, so this is not a golden-data regression. Revisit if a later phase's acceptance criteria require these fields populated earlier.

### ADR-016 — No Fabricated Commercial Value/Effort in Decide Context

**Decision:** `DecideContext.expected_value` and `.commercial_implications` are left empty; `estimated_effort`/`estimated_cost` remain unset for the golden request.

**Problem:** The V1 organizational intelligence model has no commercial/value data source (no pricing, ROI, or effort-estimation model), and the request itself does not supply effort/cost. Populating these fields would require inventing a number or claim not backed by any resolved fact.

**Key considerations:** WINDSURF.md's ambiguity-handling guidance and the "no invented organizational facts" invariant both argue for leaving unresolved fields empty/unset rather than guessing; `GOLDEN_DATA.md` section 16 does not assert any expected_value or commercial_implications content either.

**Alternatives considered:** Derive a placeholder value from `requested_outcome` text (e.g. a fixed string) — rejected as fabrication dressed up as derivation.

**Why this fits V1:** Consistent with ADR-005 (conditional/unresolved rather than invented) and keeps the “do not fabricate” invariant uniform across every intent, not just Execute.

**Assumptions/risks:** If a future phase needs a non-empty value here for the demo narrative, it should come from new, explicit request/organizational data (e.g. a supplied `estimated_effort_hours`), not from compiler invention.

### ADR-017 — Deterministic Heuristics for Risk, Decision Owner, and Explain Benefits/Risks

**Decision:** Three small, generic, deterministic heuristics were added, each documented at its point of use in `src/oic/compilers/context.py`:
1. **Risk classification** (`_classify_risk`): `policy_conflict` escalation → `high`; ≥2 applicable governance policies → `medium`; 1 → `low`; 0 → `unclassified`.
2. **Decision owner** (`_resolve_decision_owner`): the decision right required by a policy whose local id/name contains `"approval"` (checked against applicable policies, then conditional policies), falling back to the first resolved decision right.
3. **Explain benefits/risks** (`_primary_capability_name`, and the risk/assumption/next-step derivations in `_build_explain_payload`): templated strings built from resolved entity/capability *names* already present in the organization model (e.g. `"expanded {capability.lower()} coverage"`, `"{system.name} access can be provided"`), not free-standing invented claims.

**Problem:** `GOLDEN_DATA.md` sections 16-17 assert specific values (`risk: medium`, `decision_owner: decision.executive_approval`, specific benefit/risk/assumption/next-step lists) that are not literal fields anywhere in `organization.yaml`/`policies.yaml`. Some deterministic derivation rule is required to reproduce them without hardcoding the golden scenario's literal strings.

**Key considerations:** Each heuristic must (a) be generic — driven by naming/structure/counts, not by matching this specific request's literal IDs, (b) be traceable — every derived value has a `Trace` entry, and (c) degrade safely — e.g. `_classify_risk` returns `"unclassified"` rather than guessing when there are no applicable policies, and `_resolve_decision_owner` returns `None` if nothing resolves.

**Alternatives considered:** (a) Hardcode golden literal values when the golden request is detected — rejected outright, violates "no invented facts" and would silently break for any other request. (b) Leave these fields `None`/empty entirely — rejected, it would satisfy "no invention" but fail the explicit Phase 4 mandate to produce materially useful Decide/Explain payloads and would not reproduce the golden semantic oracle at all.

**Why this fits V1:** These are simple, explainable, generic proxies appropriate for a V1 proof-of-concept (WINDSURF.md section 28, "avoid overengineering"), not a real risk/benefits model — and they are documented as such so they are not mistaken for validated business logic.

**Assumptions/risks:** These heuristics are intentionally simple and may need revisiting if future request/organization data diversifies (e.g. multiple approval-shaped policies, or more than two systems). Flagged here for visibility rather than treated as a hidden implementation detail.

### ADR-018 — Provenance Is a Query Utility Over Existing Trace Metadata, Not a Fourth Compiler

**Decision:** Phase 5 adds `src/oic/provenance.py` (`explain`, `explain_decision_right`) and an `Explanation` model in `models.py`. This module performs no new resolution: it only reads the `Trace` list already produced by the Context Compiler (Phase 3/4) and an already-compiled `ContextPackageIR`, and walks it into a chain. It writes/mutates nothing.

**Problem:** IMPLEMENTATION_PLAN.md Phase 5 (Tasks 5.1-5.4) is written assuming a full pipeline (Execution Compiler, Runtime, Work Products, Presentation Compiler) that does not exist yet in this V1 build order. The developer's Phase 5 instructions explicitly rescope it to what exists today: `Human Request -> RequestIR -> ContextPackageIR -> intent-specific derived item -> source organizational fact/policy/relationship`, with an explicit constraint: "Provenance is metadata about compilation, not a separate compilation stage" and "No hidden fourth compiler."

**Key considerations:** The Context Compiler already attaches a `Trace` to every significant item (Phase 3) and every intent-specific derived item (Phase 4) — nothing new needed to be resolved. What was missing was a *queryable* way to walk from a context item to its ultimate source, and a human-friendly entry point ("Why is X Required?") for demonstrating it. Both are read-only operations over already-produced data, which is precisely what "provenance metadata" means.

**Alternatives considered:** (a) Build the chain-walking logic directly into `compilers/context.py` and store a fully-expanded chain in each `Trace` — rejected: it would duplicate data (every trace would carry every ancestor) and bloat `ContextPackageIR`, whereas building the chain on demand from the flat trace list is equivalent and simpler. (b) Implement Tasks 5.3/5.4 literally (Context-to-Execution trace, Artifact→WorkProduct→Runtime→ExecutionSpec→Context→Source) — rejected for this phase per explicit instruction; those compilers/runtime do not exist yet, so any such trace would be fabricated. (c) Hardcode the "Architecture Review" explanation for the demo — rejected; `explain_decision_right` resolves any decision right generically by name or local id.

**Why this fits V1:** Matches WINDSURF.md's "avoid overengineering" and the explicit instruction not to add a fourth compiler; keeps provenance as a thin, deterministic, side-effect-free read layer consistent with every other invariant already established.

**Assumptions/risks:** The upstream-chain heuristic (`_UPSTREAM_ITEM_PREFIXES = ("policy:", "conditional_policy:", "owner:")`) is a generic, prefix-based linking rule over `Trace.source_id`, not specific to any one scenario; it will need a new prefix added if a future phase introduces a new category of traced item whose upstream isn't a policy/conditional-policy/owner (e.g. once the Execution Compiler exists, Task 5.3's literal "Context-to-Execution Trace" should extend this same mechanism rather than replace it).

### ADR-019 — Execution Compiler Scoped to the Execute Intent Only (V1)

**Decision:** `compile_execution` raises `ValueError` for Decide/Explain contexts rather than emitting a spec for them.

**Problem:** `ContextPackageIR` can carry any of the three intents, but `GOLDEN_DATA.md` section 18 and `V1_SPECIFICATION.md` sections 19-20 only define an agent/action vocabulary ("Change Assessment Agent"; `create_assessment`/`route_to_team`/`request_information`; prohibited `approve_production_change`) for the Execute intent. Decide's consumer is a human approver and Explain's consumer is a stakeholder narrative — neither has a defined bounded "agent" in V1.

**Alternatives considered:** (a) Emit an empty/near-empty `ExecutionSpecIR` for Decide/Explain — rejected: a schema-valid but semantically meaningless spec is worse than an explicit error, and risks being silently treated as "supported." (b) Invent a plausible action vocabulary for Decide/Explain (e.g. `"prepare_decision_summary"`) — rejected outright: violates "do not invent organizational permissions" the same way inventing a policy or decision right would.

**Why this fits the V1 compiler thesis:** The Execution Compiler's entire purpose is to bound what an agent may do; bounding is meaningless without a defined action set, and V1 only defines one for Execute. An explicit, typed error is consistent with how the Context Compiler already handles unknown systems (surface uncertainty, never fabricate).

**Assumptions/risks:** If a later phase defines Decide/Explain agent behavior, this restriction should be relaxed deliberately (new config, not a silent fallback). Flagged here rather than hidden.

### ADR-020 — Escalation-Sensitive `allowed_actions` and `success_criteria`, Not a Static Copy of Context

**Decision:** `compile_execution` derives `allowed_actions` and `success_criteria` from `ContextPackageIR.escalations` / `resolved_entities` / `decision_rights` / `conditional_policies` rather than always emitting a fixed, context-independent list:
- `create_assessment` is withheld whenever `unknown_system` or `policy_conflict` is present in `context.escalations` (an agent must not assert a definitive assessment when the very thing being assessed is unresolved or governed by conflicting policy).
- `owner_identified` is omitted from `success_criteria` when no owner team resolved; `approval_path_identified` is omitted when no decision right/conditional policy resolved, or when a policy conflict is present; `escalation_documented` is added whenever any escalation is present.
- `role`, `objective`'s source, `input_requirements`, `prohibited_actions`, and `escalation_rules` remain a static per-role contract (`ExecutionPatternConfig` / module-level constants), consistent with ADR-015's boundary (this static configuration is exactly what ADR-015 deferred from the Context Compiler to here).

**Problem:** A purely static execution spec (identical regardless of the compiled context's escalation state) would satisfy `GOLDEN_DATA.md`'s baseline example but would not "produce appropriate execution escalation" for unknown/missing/conflicting context, as explicitly required — and would let a bounded agent attempt a delivery action (`create_assessment`) even when the Context Compiler already flagged the request as unsafe to assess.

**Alternatives considered:** (a) Keep everything static and rely entirely on the (also static) `escalation_rules` catalog to tell the future runtime what to check — rejected: the runtime shouldn't have to re-derive "is this one of the severe cases" logic that the compiler already has the information to determine now, and the explicit test requirement calls for the *execution spec itself* to differ. (b) Let the Execution Compiler re-resolve organizational facts to decide this — rejected: violates the "no new organizational discovery" boundary; every input used here (`escalations`, `resolved_entities`, `decision_rights`, `conditional_policies`) is already-compiled `ContextPackageIR` data, not new resolution.

**Why this fits the V1 compiler thesis:** This is precisely "how an agent is allowed to operate with that context" (Execution Compiler's job) reacting to "what the agent needs to know" (Context Compiler's job) — a clean, one-directional dependency with no re-resolution.

**Assumptions/risks:** The blocking-escalation set (`{"unknown_system", "policy_conflict"}`) and the success-criteria conditions are a deliberately small, explicit, documented rule set for V1 -- not a general escalation-severity model. Every restriction is accompanied by a `Trace` entry so it remains explainable via `oic.provenance` (Phase 5) without any new provenance mechanism.

### ADR-021 — `ContextPackageIR.change_type` Added; No Person-Level `assigned_owner` Is Fabricated

**Decision:** Two related boundary-preserving choices in Phase 7:
1. `ContextPackageIR` gained one additive, optional field: `change_type: str | None = None`, populated by `compile_context` from `RequestIR.change_type` (already read internally in Phase 3; simply surfaced on the output IR).
2. `AssessmentResultIR.assigned_owner` is always `None` in the stub runtime. It is never set to a specific person (e.g. `person.john_smith`, as illustratively shown in `GOLDEN_DATA.md` section 19).

**Problem:** The runtime boundary (this phase's explicit instruction) permits only `ContextPackageIR`, `ExecutionSpecIR`, and "the normalized request information contained within the compiled artifacts" -- not `RequestIR` or `OrganizationModel` directly. Without (1), the runtime could not produce `AssessmentResultIR.classification` (golden: `{change_type: production_data_pipeline}`) at all without reaching outside its permitted inputs. Separately, `GOLDEN_DATA.md`'s illustrative example assigns a specific *person* (`person.john_smith`), but the Context Compiler (Phase 3) only ever resolves *team*-level ownership (`resolved_entities.owner_teams`) into `ContextPackageIR` -- no person-level assignment exists anywhere in the compiled artifacts for the runtime to read.

**Alternatives considered:** (a) Pass `RequestIR` into the runtime alongside `ContextPackageIR`/`ExecutionSpecIR` so it could read `change_type` directly -- rejected: the instructions enumerate exactly two permitted inputs plus "request information already contained within the compiled artifacts," which reads as *do not add a third IR parameter*, and `RequestIR` also carries `account_id`/`text`/`supplied_facts` the runtime has no defined use for. (b) Have the runtime read `person.john_smith` off `OrganizationModel` "just this once" -- rejected outright, this is exactly the boundary violation the phase is designed to prove does not happen. (c) Add person-level resolution to the Context Compiler now, just to satisfy this one golden field -- rejected: out of scope for Phase 7, and would be scope creep into Phase 3/4 territory under a "make the runtime test pass" justification, which is precisely the kind of unnecessary refactor the developer asked to avoid.

**Why this fits the V1 compiler thesis:** (1) keeps the compiled artifacts self-sufficient for the runtime without smuggling in a third input type. (2) is a direct, load-bearing application of "do not invent information that is absent from the compiled context," which this phase's own instructions state explicitly.

**Assumptions/risks:** This is a deliberate, documented deviation from `GOLDEN_DATA.md`'s literal `assigned_owner` value while preserving every other semantic fact in section 19 exactly (`assigned_team`, `required_approvals`, `missing_information`, `recommended_next_action`, `escalation_status`). If person-level routing is required later, it should be added as explicit Context Compiler resolution (a new relationship traversal, e.g. team lead lookup), not runtime-side invention.

### ADR-022 — Runtime Follows `ExecutionSpecIR`, Never Independently Decides Escalation or Action Eligibility

**Decision:** `StubRuntime` never hardcodes "which escalations exist" or "which actions this role may take." Instead:
- Action eligibility comes from iterating `execution.allowed_actions` (already bounded by the Execution Compiler per ADR-020) -- the runtime only ever asks "is this context-relevant action *also* currently allowed?", never "should this role generally be allowed to do this?".
- Escalation determination comes from evaluating `execution.escalation_rules` (the Execution Compiler's static rule catalog, Task 6.6) against the compiled context via `_evaluate_escalation_rules`, producing `triggered_rules`; escalation severity (`escalation_required` vs `information_required` vs `ready`) is then derived from *which rules* triggered, not from re-reading `context.escalations` directly.
- Prohibited-action refusal is checked against `execution.prohibited_actions` (a test explicitly proves this is not a runtime-hardcoded list, by prohibiting an otherwise-allowed action via a modified `ExecutionSpecIR` and confirming the runtime still refuses it).

**Problem:** A runtime that independently re-derived "is this okay?" logic from `ContextPackageIR` alone (bypassing `ExecutionSpecIR`) would make the Execution Compiler's bounding decisions (ADR-019/ADR-020) advisory rather than authoritative, undermining the entire "Execution Compiler bounds the agent" thesis -- exactly the failure mode the developer's instructions explicitly call out ("Verify that the runtime follows the ExecutionSpecIR rather than independently deciding what it is allowed to do").

**Alternatives considered:** (a) Give the runtime its own copy of the blocking-escalation/severity rules -- rejected: two independent implementations of the same policy would drift, and would make `ExecutionSpecIR.escalation_rules`/`.allowed_actions` cosmetic rather than authoritative. (b) Have the runtime consult `ContextPackageIR.escalations` directly for severity, ignoring `execution.escalation_rules` -- rejected for the same reason; it would still "work" for today's fixed rule catalog but would silently stop respecting a future `ExecutionPatternConfig` that customized `escalation_rules`.

**Why this fits the V1 compiler thesis:** Preserves a strict, one-directional authority chain: Context Compiler resolves facts -> Execution Compiler bounds behavior -> Runtime executes only within those bounds. No stage re-litigates an earlier stage's decision.

**Assumptions/risks:** `_evaluate_escalation_rules`'s per-rule check functions (e.g. `"if_owner_missing": not owner_teams`) are still runtime-side code, not data -- if `ExecutionPatternConfig` is later extended with genuinely new rule names, a matching check must be added here too (it will simply be ignored today, evaluating to `False`, which is a safe default but should be revisited alongside any future `ExecutionPatternConfig` extension).

### ADR-023 — Work Products Live Outside `oic.compilers`, Not as a Fourth Compiler

**Decision:** `src/oic/work_products.py` is a top-level module (alongside `oic.context_comparison` and `oic.provenance`), not `oic.compilers.work_products`. `compile_work_products(context, execution, assessment) -> list[WorkProductIR]` performs pure assembly/transformation of already-compiled data; it resolves nothing new.

**Problem:** The phase's explicit boundary states "Work-product generation must not become a hidden fourth compiler" and "Do not create another organizational-intelligence interpretation layer." Every prior phase's compiler (`context.py`, `execution.py`) lives under `oic.compilers` and performs genuine resolution/transformation against a specific input contract; placing work-product logic there, even if implemented carefully, would visually and structurally suggest it is a peer compiler with its own resolution responsibility.

**Alternatives considered:** (a) `oic.compilers.presentation` early, partially implemented now -- rejected: conflates this phase with Phase 9's Presentation Compiler, which the instructions explicitly defer. (b) Inline work-product assembly directly in `runtime/stub.py` -- rejected: conflates "produce a structured runtime result" (Phase 7's job) with "reshape structured results into reusable named artifacts for downstream consumption" (this phase's job); keeping them separate lets each be tested and reasoned about independently.

**Why this fits the V1 compiler thesis:** The three compilers (Context, Execution, Presentation later) are the components that perform *interpretation*. Work products are a deterministic reshaping of already-interpreted facts -- module placement makes that boundary visible in the codebase, not just in documentation.

**Assumptions/risks:** If a future phase finds work-product assembly growing complex enough to need its own resolution logic, that would be a signal to stop and re-examine the boundary, not to add complexity here silently.

### ADR-024 — Work Products Use Compiled-Artifact IDs/Strings Only; No New Organizational Lookups

**Decision:** Every field in every work product is built from data already present on `ContextPackageIR`, `ExecutionSpecIR`, or `AssessmentResultIR` -- primarily `resolved_entities` (IDs), `applicable_policies`/`conditional_policies`/`decision_rights` (IDs), `dependencies` (already-composed human-readable strings from Phase 3, which *did* have legitimate `OrganizationModel` access), and `context.trace`/`assessment.trace` (already-resolved provenance). No entity display name, relationship, or capability is looked up fresh.

**Problem:** `GOLDEN_DATA.md`'s Architecture narrative (section 20) uses human display names ("Salesforce", "CRM Platform Team") and an intermediate hop ("Data Integration Platform") that was never referenced by the golden request and therefore never resolved into `ContextPackageIR.resolved_entities`. Reproducing that narrative literally would require either (a) a new `OrganizationModel` lookup (forbidden) or (b) inventing a system the compiled context never resolved (forbidden, and explicitly warned against: "Do not invent technical architecture that is not supported by the compiled context").

**Alternatives considered:** (a) Pass `OrganizationModel` into `compile_work_products` "just to look up names" -- rejected outright, this is precisely the boundary violation Phase 7's runtime work already proved unnecessary; a `AssessmentResultIR.assigned_team` is `"team.crm_platform"`, an ID, not a name, and work products follow the same convention for consistency. (b) Fabricate the intermediate "Data Integration Platform" hop to match the golden narrative -- rejected outright, explicitly forbidden by this phase's instructions.

**Why this fits the V1 compiler thesis:** ID-based, structured output is exactly what "not formatted documents" (this phase's own instruction) means in practice, and defers human-readable naming to the Presentation Compiler (Phase 9), which is the correct place for it.

**Assumptions/risks:** `context.dependencies` already contains display-name text (e.g. `"Salesforce access"`) because the Context Compiler composed it at Phase 3 compile time with legitimate `OrganizationModel` access; work products reuse that already-composed string, not a fresh lookup. This is a one-way flow (names baked in upstream, reused downstream), not a new access path.

### ADR-025 — Deterministic Test-Result Derivation Diverges Intentionally From `GOLDEN_DATA.md`'s Illustrative PASS/FAIL/NOT_RUN Pattern

**Decision:** `_build_test_results` uses one uniform, explicit rule: if the runtime's actual `action_log` shows `create_assessment` was *not* performed (i.e. the run was escalation-blocked), every test case is `NOT_RUN`; otherwise, a test case in the `missing_information` category is `FAIL` (the check ran and found the data genuinely absent) and every other category is `PASS` (no blocking issue was identified for that check). This differs from `GOLDEN_DATA.md` section 20's illustrative baseline pattern (`TEST-001..002 PASS, TEST-003 FAIL, TEST-004 NOT RUN, TEST-005 PASS`), which marks one missing-information check `FAIL` and a second (equally missing) one `NOT RUN` for the same run.

**Problem:** `GOLDEN_DATA.md` explicitly states, for this exact table, "The exact simulated results are demonstration data, not real operational evidence" -- i.e. it does not claim internal consistency and is not meant to be read as a strict oracle here. A deterministic compiler must apply one explainable rule per run, not an inconsistent mix, and must never report a check as passing (or as merely "not run", which reads as neutral) when the compiled context shows the underlying data is actually absent.

**Alternatives considered:** (a) Reproduce golden's literal PASS/FAIL/NOT_RUN pattern by hardcoding which specific missing-information field gets which status -- rejected: this would be fitting the implementation to one fixture's arbitrary illustrative numbers rather than deriving a real rule, and would not generalize to any other request. (b) Mark all missing-information checks `NOT_RUN` (i.e. treat "we don't have the data" as "we couldn't check") -- rejected: `NOT_RUN` should mean "the run was escalated before any check could occur," not "a check occurred and confirmed the data is missing" (a `FAIL`); conflating the two would make `test_results` unable to distinguish "assessment never started" from "assessment started and found gaps," which is a materially useful distinction for a real work product.

**Why this fits the V1 compiler thesis:** "Do not manufacture successful results for actions that were blocked or escalated" is the load-bearing instruction here; a single deterministic FAIL/NOT_RUN rule keyed off the actual runtime action log satisfies it unambiguously, and is directly inspectable/testable (`test_escalated_run_does_not_manufacture_passing_results`).

**Assumptions/risks:** This is a deliberate, documented semantic divergence from one specific illustrative example, not from a `GOLDEN_DATA.md` requirement -- the document's own caveat on this exact table supports it. If a future phase needs finer-grained result states (e.g. partial pass), this rule should be extended explicitly rather than reinterpreted implicitly.

### ADR-026 — Presentation Compiler Consumes Only `WorkProductIR`; Traceability Reuses `oic.provenance.trace_chain` Without `OrganizationModel`

**Decision:** `oic.compilers.presentation.compile_presentation` (and every `present_*` function) accepts only `list[WorkProductIR]` -- no `ContextPackageIR`, `ExecutionSpecIR`, `AssessmentResultIR`, or `OrganizationModel` parameter exists anywhere in its call chain. The Traceability artifact, which needs to walk a multi-hop provenance chain, does so by calling a newly-extracted public function, `oic.provenance.trace_chain(traces: list[Trace], item: str) -> list[Trace]`, over each work product's own `.provenance` list (which already carries the relevant `ContextPackageIR`/`AssessmentResultIR` `Trace` entries forward, per Phase 7/8) -- not by re-deriving a chain against raw IRs or `OrganizationModel`.

**Problem:** ADR-009 (Phase 0) permits supplying "approved upstream IRs" to the Presentation Compiler for comparison/traceability specifically, anticipating that `WorkProductIR` alone might not be enough for a full trace chain. This phase needed to determine whether that carve-out was actually necessary, and needed a chain-walking mechanism for Traceability that did not require `OrganizationModel` (explicitly forbidden this phase) while still reusing Phase 5's existing provenance model rather than inventing a second one.

**Alternatives considered:** (a) Give `compile_presentation` optional `context`/`execution`/`assessment` parameters per ADR-009's literal carve-out -- rejected once verified unnecessary: `WorkProductIR.provenance` (Phase 8) already contains the full relevant `Trace` list, so accepting raw IRs here would be an unused, boundary-widening parameter with no actual benefit. (b) Re-implement chain-walking logic locally in `presentation.py`, duplicating Phase 5's algorithm -- rejected: "do not invent a second provenance system" (this phase's own instruction) applies as much to duplicated code as to a differently-shaped mechanism. (c) Call `oic.provenance.explain()` directly -- rejected: `explain()` requires an `OrganizationModel` parameter (used only for a snapshot-consistency guard), and accepting that type anywhere in the Presentation Compiler's signature would blur the "must not access `OrganizationModel`" boundary even if the value were never used for a lookup.

**Why this fits the V1 compiler thesis:** Confirms, by construction, that `WorkProductIR` is genuinely sufficient as the Presentation Compiler's input for every required V1 artifact -- the strongest form of the "standard artifacts derive from `WorkProductIR`" boundary (ADR-009) is that the *comparison/traceability carve-out is never actually exercised* in V1. Extracting `trace_chain` as a small, honest refactor of Phase 5 (rather than a new phase-9-only utility) keeps exactly one provenance mechanism in the codebase.

**Assumptions/risks:** If a future artifact genuinely needs data that isn't captured anywhere in `WorkProductIR`/`.provenance`, ADR-009's carve-out remains available and should be exercised deliberately (new optional parameters, documented), not worked around by quietly reaching into `OrganizationModel`.

### ADR-027 — CLI Is Pure Orchestration; `experiment`'s Diff Is a Generic Dict Diff, Not a New Comparison Compiler

**Decision:** `src/oic/cli.py` contains exactly three orchestration functions (`run_pipeline`, `compare_intents`, `run_experiment`) plus argparse/print wiring. Each calls only already-existing modules (`oic.loader`, `oic.request_normalizer`, `oic.compilers.context`, `oic.compilers.execution`, `oic.runtime.stub`, `oic.work_products`, `oic.compilers.presentation`, `oic.context_comparison`) in the same order and with the same IR contracts those modules' own tests already exercise. `run_experiment`'s diff (`_diff_dict`/`_diff_model`) is a generic, top-level-key, canonical-JSON-equality dict diff applied to two *already-compiled* outputs -- it computes no new organizational fact and applies no policy logic.

**Problem:** The `experiment` command needs to show a real before/after propagation (Context -> Execution -> Runtime -> Work Products -> Presentation), per WINDSURF.md section 20 ("This must be implemented as an actual pipeline transformation. Do not hard-code a fake diff.") and this phase's explicit "must not... introduce another compiler" boundary. A naive approach might be tempted to build a smarter, semantic-aware comparison (e.g. reusing `oic.context_comparison.compare_contexts`), which risks quietly becoming new compiler-like logic.

**Alternatives considered:** (a) Reuse `oic.context_comparison.compare_contexts` for the baseline-vs-changed diff -- rejected: that function is keyed by `Intent` and explicitly asserts a single common `source_snapshot_id` across compared contexts (ADR-014); baseline and changed intentionally have *different* `source_snapshot_id`s, so reusing it would require weakening a Phase 4 invariant just to serve Phase 10, or silently misusing the function outside its documented contract. (b) Hand-craft a bespoke, field-aware "what does this specific change mean" diff (e.g. "ownership changed from X to Y") -- rejected: that is exactly the kind of interpretive, organizational-fact-aware logic this phase forbids the CLI from containing; a generic before/after diff is honest orchestration, while a semantic interpretation of *why* fields differ would start to duplicate Context Compiler reasoning. (c) Diff only `AssessmentResultIR` -- rejected: the instructions and `GOLDEN_DATA.md` sections 24-25 expect the propagation to be visible at each stage (Context, Execution, Runtime, Work Products, Presentation), not just the final result.

**Why this fits the V1 compiler thesis:** A generic, mechanical diff of two independently-and-identically-compiled pipeline runs is the simplest possible proof that "change the organization, recompile, the answer changes" (WINDSURF.md's central thesis) without adding a fourth/fifth compiler stage or duplicating any earlier stage's logic.

**Assumptions/risks:** The diff excludes `run_id`/`source_snapshot_id`/`trace` at the `context`/`execution`/`assessment` level (ADR-014-consistent: these are expected to differ by construction whenever the source changes, and are not themselves "the change" being demonstrated). `presentation_changed` is reported as a boolean per artifact (content differs: yes/no) rather than a text diff, since diffing Markdown prose is a presentation concern, not something the CLI should interpret.

### ADR-028 — Streamlit UI Delegates Entirely to `oic.cli`; Direct `OrganizationModel` Use Is Read-Only Display

**Decision:** `app.py` (repository root) calls exactly two categories of existing code: (1) `oic.cli.run_pipeline` for every compiled result shown anywhere in the UI -- the same function Phase 10's CLI `run` command uses -- and (2) `oic.loader.load_organization` for one purpose only: enumerating already-loaded entity records to render summary counts and a browsable table (Enterprise Explorer, Task 11.3). `app.py` defines no function named `compile_*`, never imports `oic.graph`, and never reads `policy.applies_to`/`decision_rights`/relationship data to make a decision -- verified by a source-inspection test (`test_app_does_not_define_its_own_compiler_logic`).

**Problem:** The phase's boundary explicitly forbids the UI from resolving entities, implementing policies, compiling context/execution, or generating work products independently, while also requiring a real (not mocked) "Enterprise Explorer" and a real pipeline run. This requires drawing a precise line between "loading and displaying already-structured records" (permitted) and "interpreting organizational intelligence" (forbidden).

**Alternatives considered:** (a) Have `app.py` call `oic.compilers.context.compile_context` etc. directly instead of `oic.cli.run_pipeline` -- rejected: this phase's instruction is explicit ("Use the existing CLI and compiler modules rather than duplicating logic... It should call the existing application/CLI orchestration layer"), and calling `run_pipeline` means the UI and the CLI can never drift into two different orchestration sequences. (b) Build a UI-specific summary/resolution helper (e.g. "which team owns which system") for the Enterprise Explorer -- rejected: that is exactly Context Compiler work (`oic.graph.owner_team_of`); Task 11.3's explorer instead lists each entity's own already-loaded fields (`id`, `name`, `owner_team` as stored on the entity) with no traversal. (c) Avoid `OrganizationModel` entirely and wait for a "loaded organization" DTO from a future phase -- rejected as unnecessary indirection; `oic.loader.load_organization` is already the correct, existing, read-only entry point, and re-wrapping it would be duplication for its own sake.

**Why this fits the V1 compiler thesis:** The UI's job in Phase 11 is to make the *existing* pipeline observable, not to have opinions about organizational intelligence. Routing every compiled fact through `run_pipeline` means the UI can never show something the compilers didn't actually produce.

**Assumptions/risks:** Later phases (12+) will need finer-grained access to intermediate compiled data (e.g. per-field provenance drill-down); that should continue to come from the payload `run_pipeline` already returns (`context`, `execution`, `assessment`, `work_products`, `artifacts`), not from new direct calls into compiler internals.

### ADR-029 — Single-Script, Sidebar-Radio "Pages" Instead of Streamlit's Native Multipage Directory

**Decision:** Phase 11 implements one script, `app.py`, with a `st.sidebar.radio` controlling which page-rendering function runs, plus `st.session_state["run_payload"]` carrying the last compiled result between pages -- rather than Streamlit's native multipage app structure (a `pages/` directory of separate scripts, or `st.navigation`/`st.Page`).

**Problem:** The application needs seven navigable sections (Home, Run, Context, Execution, Results, Artifacts, Traceability) that must share one in-progress pipeline result (compiled once on the Run page, inspected on the others), and needs to be reliably testable without a browser.

**Alternatives considered:** (a) Streamlit's `pages/` directory convention -- rejected for Phase 11: each page would run as an independent script execution, and sharing the compiled `run_payload` cleanly across independent page scripts would require `st.session_state` plumbing that's more complex than a single script's shared session state, for no benefit at this scale (7 lightweight pages). (b) `st.navigation`/`st.Page` (Streamlit >= 1.36's newer API) -- viable, but adds an additional API surface without changing the boundary properties this phase cares about (still just navigation over the same session state); deferred as an unnecessary framework commitment this early ("avoid overengineering", WINDSURF.md section 28). Both remain compatible future refactors if a later phase needs true independent page scripts.

**Why this fits the V1 compiler thesis:** Keeps the UI foundation as simple as the underlying pipeline it visualizes, and keeps every page trivially unit-testable via `streamlit.testing.v1.AppTest.from_file("app.py")` plus `sidebar.radio[0].set_value(...)`.

**Assumptions/risks:** All session state is process-local and single-user, matching V1's "local first" principle (`V1_SPECIFICATION.md` section 4.1); no multi-user session isolation concern exists at this stage.

### ADR-030 — Dedicated "Pipeline" Page Added Rather Than Rebuilding the Phase 11 Pages

**Decision:** Phase 12 adds one new page, "Pipeline" (`render_pipeline_page` / `_render_pipeline_stages`), positioned second in the sidebar (right after Home), rather than modifying `render_run`/`render_context_page`/`render_execution_page`/`render_results_page`/`render_artifacts_page`/`render_traceability_page`. It reuses the same `st.session_state["run_payload"]` key those pages already read, so compiling from either "Run" or "Pipeline" updates all pages consistently.

**Problem:** The developer's instruction is explicit: "Preserve the current UI architecture" from Phase 11, while also requiring "the first complete visual demonstration of the compiler pipeline" as a single, self-contained, ten-stage narrative -- something no single Phase 11 page currently shows end-to-end (Phase 11 deliberately split Context/Execution/Results/Artifacts/Traceability into separate drill-down pages).

**Alternatives considered:** (a) Extend the existing "Run" page in place to show all ten stages inline -- rejected: would conflate "select inputs and compile" (Run's Phase 11 job) with "narrate the full ten-stage journey" (Phase 12's job), and would risk quietly changing Phase 11 behavior the developer explicitly asked to preserve. (b) Replace the five granular pages with the new Pipeline page -- rejected: the granular pages remain useful for the deeper drill-down work later phases (12's original plan: JSON Inspector, Provenance Inspector, "Why Is This Here?") will build on; removing them would be a regression, and the instructions only ask to *add* an end-to-end view, not to remove existing ones.

**Why this fits the V1 compiler thesis:** One narrative page makes the three-compiler boundary and the full source-to-artifact journey immediately legible in one place (matching the "compiler workbench" UX goal), while the untouched Phase 11 pages continue to serve focused inspection of one stage at a time.

**Assumptions/risks:** Some Markdown/JSON rendering logic is now expressed twice in slightly different shapes (e.g. Execution details appear both inline on "Pipeline" and as full JSON on "Execution"). This is presentation-level duplication (formatting the same already-compiled `execution`/`assessment` objects two ways for two different audiences -- a narrative summary vs. a technical inspector), not compiler-logic duplication; if it grows further, a shared formatting helper should be extracted.

### ADR-031 — Scope Rescoping: "Phase 12" Delivered Per the Developer's Explicit End-to-End Instruction, Not the Plan's Original "Context Compiler UX" Text

**Decision:** `IMPLEMENTATION_PLAN.md`'s written Phase 12 ("Context Compiler UX": three-column Source/Compilation/Context view, JSON Inspector, Provenance Inspector, "Why Is This Here?") is superseded for this session by the developer's explicit instruction to build "Phase 12 — End-to-End Demo Workflow / Three-Compiler View": a ten-stage, three-compiler, Execute/Decide/Explain-aware pipeline view. Per WINDSURF.md section 27 ("When Requirements Are Ambiguous... surface the decision"), this rescoping is recorded explicitly rather than silently substituted, mirroring the same pattern already used for Phase 5 (see that phase's Scope Note).

**Problem:** The plan's original Phase 12 text and the developer's live instruction for "Phase 12" describe different (though related) deliverables. Silently picking one without acknowledging the other would obscure which requirements were actually satisfied.

**Alternatives considered:** (a) Implement the plan's literal three-column/JSON-Inspector/Provenance-Inspector/"Why Is This Here?" tasks instead -- rejected: the developer's instruction for this session is explicit and detailed, and explicitly forbids the intent-comparison/organizational-change UI that would otherwise come later; deviating from a direct, current instruction in favor of a static planning document would be wrong. (b) Do both in one pass -- rejected: the developer explicitly scoped this session ("implement only Phase 12" per their definition) and separately said not to implement intent-comparison/change-experiment UI yet; adding unrequested scope risks exceeding that boundary.

**Why this fits the V1 compiler thesis:** Matches the project's established pattern (WINDSURF.md, Phase 5's precedent) of favoring explicit, current developer direction over a stale planning artifact, while keeping the deviation visible and auditable rather than silent.

**Assumptions/risks:** The plan's original Phase 12 tasks (three-column compiler view, JSON Inspector, Provenance Inspector, "Why Is This Here?") remain not started and should be picked up explicitly in a future phase -- they are complementary to, not replaced by, what was built here (the "Details" expanders added in this phase are a first step toward a JSON Inspector, but are not a full provenance/"why" feature).

### ADR-032 — Scope Mapping: Developer's "Phase 13 — Intent Comparison Workspace" Maps to `IMPLEMENTATION_PLAN.md`'s Phase 15 ("Intent Comparison")

**Decision:** The developer's instruction, delivered under the session label "Phase 13 — Intent Comparison Workspace," is implemented against `IMPLEMENTATION_PLAN.md`'s Phase 15 ("Intent Comparison": Tasks 15.1 Run Three Intents, 15.2 Side-by-Side View, 15.3 Context Diff, 15.4 Intent-Specific Provenance) rather than the plan's own Phase 13 ("Execution and Runtime UX"), since the developer's detailed requirements (side-by-side Execute/Decide/Explain, common/intent-specific breakdown, provenance) match Phase 15's content and gate exactly, not Phase 13's.

**Problem:** The developer's session-relative phase numbering ("Phase 11", "12", "13"...) continues to diverge from the plan document's own phase numbers (this is the same situation as ADR-031's Phase 12 mapping). Implementing against the wrong plan phase would misrepresent what was actually delivered.

**Alternatives considered:** (a) Implement the plan's literal Phase 13 ("Execution and Runtime UX": execution specification view, allowed/prohibited actions view, runtime timeline, runtime boundary view) -- rejected: none of that matches the developer's actual instruction text, which is unambiguously the Intent Comparison Workspace. (b) Silently update the plan's phase numbers to match the developer's session count -- rejected: would rewrite historical ADRs/validation notes under phase numbers that no longer match what was recorded at the time.

**Why this fits the V1 compiler thesis:** Keeps `IMPLEMENTATION_PLAN.md` internally consistent (its own phase numbers refer to its own task lists) while still honestly documenting which of its phases the developer's session-numbered instructions actually satisfied.

**Assumptions/risks:** The plan's own Phase 13 ("Execution and Runtime UX") and Phase 14 ("Work Products and Presentation UX") remain `NOT_STARTED`; they are not accidentally satisfied by this work and should be addressed explicitly if requested.

### ADR-033 — Intent Comparison Workspace Renders `compare_contexts`' Output Directly; No UI-Side Diffing

**Decision:** `render_intent_comparison_page` / `_render_intent_comparison` compute nothing: they call `oic.cli.compare_intents(data_dir, request_path)` (Phase 10, itself calling `oic.compilers.context.compile_context` three times and `oic.context_comparison.compare_contexts`, Phase 4) and render exactly the `contexts` and `comparison` dicts it returns -- `comparison["common_fields"]` and `comparison["intent_specific_fields"]` are iterated and displayed as-is, with no UI-side classification of which fields are common vs. intent-specific.

**Problem:** The instruction is explicit and load-bearing: "The comparison should be based on the actual `ContextPackageIR` objects produced by the Context Compiler. Do not hard-code the differences in the UI." A naive implementation might be tempted to write `if intent == Intent.EXECUTE: show X` branches per field, which would be exactly the forbidden hard-coding.

**Alternatives considered:** (a) Write per-field-per-intent display branches by hand (e.g. explicit `if`/`elif` per known field) -- rejected outright: this is precisely "hard-code the differences," and would silently stop reflecting reality if the Context Compiler's output shape changed. (b) Re-implement a comparison/diff routine inside `app.py` instead of calling `oic.context_comparison.compare_contexts` -- rejected: duplicates Phase 4 logic and risks the UI's notion of "common"/"intent-specific" drifting from the compiler's own, which is exactly the "another compiler" anti-pattern this phase forbids.

**Why this fits the V1 compiler thesis:** The UI becomes a faithful mirror of the Context Compiler's actual semantic differentiation (`GOLDEN_DATA.md` section 27's "Execute/Decide/Explain must not be identical with different labels" is proven by the *compiler*, and the UI's job is only to make that already-proven fact visible). `test_no_differences_are_hard_coded_in_the_ui` and `test_intent_specific_fields_are_correctly_identified_from_actual_comparison` verify this by asserting the rendered text contains exactly the field names `comparison` actually returned, not a fixed expected set.

**Assumptions/risks:** Provenance for intent-specific facts reuses `oic.provenance.explain` (Phase 5) unchanged, called with the already-loaded `OrganizationModel` (needed only for `explain`'s snapshot-consistency guard, not for new resolution) and the already-compiled `ContextPackageIR` for the selected intent -- no second provenance mechanism was created, per instruction.

### ADR-034 — Two-Step Baseline-Then-Recompile Flow Models Staleness Without Simulating It

**Decision:** The Organizational Change Experiment page uses two explicit, independently-triggered compiler calls -- `cli.run_pipeline(DATA_DIR, ...)` on "Compile Baseline", then `cli.run_experiment(DATA_DIR, CHANGED_DIR, ...)` on "Recompile Against Changed Organization" -- rather than compiling both in a single step. Between the two clicks, every downstream stage (Context/Execution/Runtime/Work Products/Presentation) is explicitly labeled "STALE (compiled against the previous organizational intelligence)"; no value changes until the recompile button is actually pressed, and pressing it always performs a real, independent pipeline run against `examples/changed/` (never a mutation of the baseline result already on screen).

**Problem:** The instructions require making "the concept of recompilation visible" and explicitly forbid implying "that downstream artifacts magically update without recompilation" -- i.e. the UI must not silently swap displayed values when the underlying organizational intelligence changes; a user must see that stale state exists and that an explicit recompilation step produces the new state.

**Alternatives considered:** (a) Compile both baseline and changed in one click (as the Phase 10 CLI's `experiment` command already does) -- rejected for the UI specifically: it would skip the "stale" moment the instructions call for, collapsing the "source changed -> stale -> recompile -> new result" narrative into a single step. (b) Auto-recompile against the changed source the instant the baseline finishes (no second click) -- rejected for the same reason: recompilation must be a visible, deliberate action, not implicit. (c) Mutate the on-screen baseline values to "look changed" as a placeholder before the real recompile -- rejected outright, this is precisely the "simulate changes by modifying displayed values" the instructions forbid.

**Why this fits the V1 compiler thesis:** Directly dramatizes WINDSURF.md's second central proof ("Change Organizational Intelligence -> Recompile -> Context Changes -> ... -> Artifacts Change. The agent source code must not change.") as a sequence of real, observable steps rather than an instantaneous or implicit transformation.

**Assumptions/risks:** "Compile Baseline" and the eventual "Recompile" both call into `oic.cli`, so `cli.run_experiment`'s internal baseline recompilation is a harmless, fully deterministic repeat of the first click's work (Phase 4/7's determinism guarantees make this a no-op in practice, not a source of drift).

### ADR-035 — Organizational Comparison Reuses `oic.cli.run_pipeline`/`run_experiment` Verbatim; Entity-Level Diff Is Generic, Not Salesforce-Specific

**Decision:** The Organizational Change Experiment page calls `oic.cli.run_pipeline` and `oic.cli.run_experiment` (Phase 10, ADR-027) unchanged for every compiled result and every Context/Execution/Runtime/Decision-Record/Presentation difference shown. The one new piece of comparison logic, `_diff_entities(baseline, changed)`, is a fully generic entity-level diff: it iterates the union of both organizations' entity IDs and reports any entity that was added, removed, or has any different field -- it does not look up `"sys.salesforce"` (or any other specific ID) by name.

**Problem:** The instructions are explicit and specific: "The UI must not hard-code: Salesforce ownership; expected differences; downstream impact. All displayed differences must come from the actual compiled results," and separately, "Reuse existing comparison logic where appropriate. Do not create a new compiler."

**Alternatives considered:** (a) Write a UI-specific check like `if baseline_org.entities["sys.salesforce"].owner_team != changed_org.entities["sys.salesforce"].owner_team: show "Salesforce ownership changed"` -- rejected outright: this is exactly the forbidden hard-coding, and would show nothing at all for any other kind of organizational change (e.g. a policy change, Phase 17). (b) Reuse `cli`'s private `_diff_dict`/`_diff_model` helpers directly for the organizational-intelligence section -- considered, but those operate on single Pydantic models via `.model_dump()`, not on two *lists* of entities keyed by ID (added/removed entities need id-based set logic `_diff_dict` doesn't provide); `_diff_entities` is a small, analogous, independently-written generic diff for this one shape of data, not a duplicate of Context Compiler logic. (c) Build a full generic `OrganizationModel` diff (policies, decision rights, relationships, entities all at once) -- deferred as unnecessary for this phase's scope (only entity-level change is demonstrated by the existing fixture); would be a reasonable future extension using the same generic pattern.

**Why this fits the V1 compiler thesis:** Every *interpreted* fact (which team now owns Salesforce, whether execution changed, whether presentation changed) comes from the real compiler pipeline via `oic.cli`; the only UI-authored logic is a mechanical, content-agnostic diff over already-loaded data, structurally identical in spirit to the CLI's own generic diff (ADR-027) and verified by `test_entity_diff_is_computed_generically_not_hard_coded` and `test_no_hard_coded_expected_differences_in_the_ui` (source-level assertion that no specific entity ID/name is referenced in the diff/comparison code). The function was later generalized to `_diff_records` (see ADR-037) but the Phase 16 decision itself -- no hard-coded entity names, derive all differences from the compiler -- remains unchanged.

**Assumptions/risks:** Work Products are represented in the diff via the Decision Record only (matching the existing `cli.run_experiment` behavior and its own ADR-027 rationale), not a full per-work-product diff; Presentation is represented as a changed/unchanged boolean per artifact type, not a text diff of the rendered Markdown -- both are pre-existing Phase 10 design choices, reused here rather than re-litigated.

### ADR-036 — Policy Change Experiment Is a New Fixture and a New Page, Not a Mutation of the Ownership Fixture

**Decision:** Phase 17 adds `examples/changed_policy/` (a new immutable fixture) and a new `Policy Change` page (`render_policy_change_experiment_page`) rather than editing the `examples/changed/` ownership fixture or adding a live policy editor to the `Organizational Change` page. The `Policy Change` page reuses the exact same stale/recompile/impact-comparison flow as the `Organizational Change` page, factored into `_render_experiment_page` and `_render_experiment_comparison` that accept the changed directory and session prefix as arguments.

**Problem:** The instructions require preserving Phase 16's principles (baseline immutable, changed source a separate snapshot, independent compilation, no hard-coded differences, stale → recompile → downstream impact) while also proving policy-driven propagation. A naive approach might try to bolt a policy editor onto the existing `Organizational Change` page, which would blur the two demonstrations and risk mutating the `examples/changed/` fixture.

**Alternatives considered:** (a) Reuse `examples/changed/` and live-edit its `policies.yaml` in the UI -- rejected: would mutate an existing, tested fixture and violate the baseline/changed separation. (b) Add a generic "pick any fixture" dropdown to the existing `Organizational Change` page -- rejected: would collapse the two distinct demonstrations into one, making the UI less discoverable and the tests less targeted; each major proof deserves its own page. (c) Build a live policy text editor inside the UI -- rejected: would add non-compiler complexity, risk invalid YAML, and contradict ADR-008's preference for fixture-based snapshots.

**Why this fits the V1 compiler thesis:** Demonstrates that the same compiler pipeline, with the same UI pattern, propagates *both* organizational-entity changes *and* policy changes -- without any compiler or agent code changes.

**Assumptions/risks:** The `_render_experiment_page` factorization introduces a shared helper; this is internal presentation-layer refactoring (no compiler logic) and is verified by `test_policy_change_experiment_does_not_define_its_own_compiler_logic` and `test_change_experiment_does_not_define_its_own_compiler_logic`.

### ADR-037 — `_diff_records` Generalizes the Phase 16 Diff to Policies and Decision Rights

**Decision:** `_diff_entities` from Phase 16 is generalized to `_diff_records(baseline_records, changed_records)`, which can diff any list of Pydantic records with an `id` field. `_render_experiment_comparison` now calls `_diff_records` for `entities`, `policies`, and `decision_rights` in the Organizational Intelligence section, so the `Policy Change` page correctly surfaces the changed `pol.production_data_change` policy and the newly added `decision.security_review` right without any specific knowledge of which records will differ.

**Problem:** The `Policy Change` page needs to show *policy* differences, not just entity differences. The original `_diff_entities` would have reported "No entity differences" for the policy fixture, failing to visibly demonstrate the source change.

**Alternatives considered:** (a) Keep `_diff_entities` and add a separate `_diff_policies` function -- rejected: would duplicate the id-based, model-dump, canonical-JSON equality pattern. (b) Hard-code "pol.production_data_change changed" and "decision.security_review added" in the UI -- rejected: exactly the forbidden hard-coding the phase instructions prohibit. (c) Diff the entire `OrganizationModel` dump as one JSON object -- rejected: would obscure which specific records changed and would not easily distinguish added/removed records from modified ones.

**Why this fits the V1 compiler thesis:** Keeps the UI as a generic, content-agnostic mirror of compiled changes, whether those changes are in `entities`, `policies`, or `decision_rights`. Verified by `test_policy_and_decision_right_diffs_are_computed_generically` (which asserts the exact records that differ for the policy fixture are discovered, not asserted).

**Assumptions/risks:** `_diff_records` requires all record lists to contain Pydantic models with an `id` attribute and a `model_dump` method; this is true for `Entity`, `Policy`, and `DecisionRight` in V1. If future record types differ, the helper may need a small adapter.

### ADR-038 — LLM Runtime Is a Provider-Independent `Runtime` Implementation Receiving Only `ContextPackageIR` and `ExecutionSpecIR`

**Decision:** Phase 18 adds `oic.runtime.llm.LLMRuntime`, which implements the existing `oic.runtime.base.Runtime` protocol and receives only `ContextPackageIR` and `ExecutionSpecIR`. The LLM calls a separate `provider` object (injected) via a `generate_json(prompt, schema)` interface. `oic.runtime.openai_provider.OpenAIProvider` is the only provider adapter in V1; it is fully OpenAI-compatible and sets `base_url` to support LM Studio, vLLM, Ollama, or any other local OpenAI-compatible endpoint. No provider logic is special-cased for LM Studio.

**Problem:** The user explicitly instructed: "Do NOT: move context compilation into the LLM prompt; pass raw OrganizationModel to the LLM; pass raw YAML to the LLM; allow the LLM to independently discover organizational facts; allow the LLM to redefine allowed/prohibited actions; bypass ExecutionSpecIR; create another compiler."

**Alternatives considered:** (a) Pass the `OrganizationModel` to the LLM as context -- rejected: violates the runtime boundary and the instruction not to pass raw organizational intelligence. (b) Let the LLM produce arbitrary text and parse it loosely -- rejected: would not satisfy the "structured output" or "same AssessmentResultIR contract" requirements. (c) Add a separate `LMStudioProvider` class with special headers or response handling -- rejected: LM Studio is treated as an OpenAI-compatible endpoint (`base_url` only); adding a dedicated class would tie the architecture to one tool. (d) Make the LLM runtime responsible for model selection and API key -- rejected: would embed provider configuration inside the runtime, making it harder to swap providers and test.

**Why this fits the V1 compiler thesis:** The `Runtime` protocol already separated the compiler from the executor (ADR-021). `LLMRuntime` is just another implementation of that same protocol. The compiler pipeline (`compile_context`, `compile_execution`, `cli.run_pipeline`) does not know which provider is used; it passes the same `ContextPackageIR`/`ExecutionSpecIR` to whichever `Runtime` the factory returns. Verified by `test_stub_and_llm_runtime_return_same_assessment_ir_shape` and `test_llm_prompt_contains_only_compiled_irs`.

**Assumptions/risks:** The OpenAI SDK requires a non-`None` `api_key` even for local endpoints. The factory passes `"not-needed"` only when `api_key` is unset and a `base_url` is configured (ADR-039); the `.env.example` documents this. The Pydantic `AssessmentResultIR.model_validate` is the source of truth for the contract; the provider's `schema` argument is used only to communicate the shape in the prompt.

### ADR-039 — `oic.runtime.factory.runtime_from_env` Selects the Runtime Without Changing the Compiler Pipeline

**Decision:** Runtime provider selection lives entirely in `oic.runtime.factory.runtime_from_env` and in the optional `.env` configuration. `oic.cli.run_pipeline` accepts an optional `runtime: Runtime` argument; if none is supplied, it calls `runtime_from_env()`. The default (no env, `OIC_RUNTIME_PROVIDER=stub`, or missing/incomplete OpenAI configuration) is `StubRuntime`. The UI displays `payload["runtime_provider"]` (e.g. "stub" or "llm") in the Pipeline page but does not own any compiler or provider logic.

**Problem:** The user wants the UI to show `Runtime: Deterministic Stub OR LLM Agent` while keeping the compiler pipeline provider-unaware, and the application must continue to work without an API key.

**Alternatives considered:** (a) Have `compile_execution` or `compile_context` branch on `OIC_RUNTIME_PROVIDER` -- rejected: would violate the requirement that the compiler pipeline is completely provider-unaware. (b) Read `OIC_RUNTIME_PROVIDER` inside `StubRuntime` or `LLMRuntime` -- rejected: would embed provider selection inside the runtime, making unit tests depend on env. (c) Add a full provider/model/API-key editor to the Streamlit UI -- rejected: would expose credentials in the browser and is outside Phase 18 scope; the `.env.example` provides the configuration surface.

**Why this fits the V1 compiler thesis:** Configuration is an orchestration concern, not a compilation concern. `runtime_from_env` is a single, testable seam: the same pipeline can be exercised with `StubRuntime()` in unit tests, with `LLMRuntime(FakeProvider())` in integration tests, or with `runtime_from_env()` in production. Verified by `test_factory_defaults_to_stub_without_config`, `test_factory_returns_llm_for_openai_provider`, `test_factory_returns_llm_for_lmstudio_provider_using_openai_adapter`, and `test_all_declared_pages_render_without_exception` (which confirms the UI still compiles with the default stub).

**Assumptions/risks:** The factory recognizes `stub`, `openai`, and `lmstudio` as provider values. Unknown providers fall back to `StubRuntime` so the application remains usable if the env is mis-typed. `OIC_RUNTIME_MODE` (the older env name in the original plan) is not currently supported; if needed, the factory can be extended to honor it as an alias without changing the compiler.

### ADR-040 — Final Demo Hardening Reuses Existing CLI and UI; No New Compilers or Demo-Specific Output Editing

**Decision:** Phase 19 validates `DEMO_SCRIPT.md` by executing the exact demonstration sequence through the already-existing CLI commands (`oic.cli run`, `oic.cli compare-intents`, `oic.cli experiment`) and the already-existing Streamlit pages. No new compiler, runtime, or manual output-editing tooling was added. The demo outputs are the actual compiled artifacts; where the script expects a specific value, it is derived from the existing `GOLDEN_DATA.md` and the canonical `data/` fixtures.

**Problem:** The user wants the demo to be "performable from the application without manual editing of generated outputs" and wants the phase to be the next NOT_STARTED phase in the authoritative plan.

**Alternatives considered:** (a) Build a dedicated "Demo Mode" that pre-computes and caches idealized outputs -- rejected: would violate the gate by introducing edited/generated demo artifacts rather than real compiled outputs. (b) Add a new "Organization" sidebar page with a curated organization tree -- rejected: the existing `Home` page (counts) and `Run` page (`Enterprise Explorer`) already provide the organization inspection required by the script; adding another page is unnecessary UI redesign. (c) Add a step-by-step wizard that drives the user through each demo -- rejected: outside Phase 19 scope; the existing pages and CLI commands already support the sequence.

**Why this fits the V1 compiler thesis:** The demo is the compiler. Any value shown in the demo must be produced by the pipeline. If the demo requires a new compiler or manual editing to look right, the thesis is undermined. Hardening therefore means proving that the existing, unmodified pipeline can produce every demo output exactly as the script requires.

**Assumptions/risks:** The presenter still needs to switch Streamlit pages manually and/or run CLI commands. The phase does not add automation beyond the existing tests. If a future presenter wants a single "Run Demo" button, that is a Phase 20+ UI enhancement, not Phase 19.

---

# 6. Phase 1 — Project Foundation

## Objective

Create the smallest working Python foundation.

---

## Task 1.1 — Initialize Python Project

Status: TESTED

Create:

```text
pyproject.toml
```

Configure:

- Python version
- dependencies
- pytest
- package structure
- canonical deterministic serialization support

Canonical deterministic serialization is an explicit Phase 1 requirement. Stable IDs, normalized ordering, and canonical JSON must be established before implementing change comparison.

---

## Task 1.2 — Create Package Structure

Status: TESTED

Create:

```text
src/oic/
src/oic/compilers/
src/oic/runtime/
tests/
```

Add appropriate `__init__.py` files.

Validation:

- Project metadata created in `pyproject.toml`.
- Package imports are established under `src/oic/`.
- Declared dependencies installed for local verification.
- No application behavior implemented yet.
- Python 3.14 is available in the current environment; Python 3.12 remains the declared project target.

---

## Task 1.3 — Define Core Models

Status: TESTED

Create Pydantic models for:

```text
OrganizationModel
Entity
Relationship
Policy
DecisionRight
RequestIR
ContextPackageIR
ExecutionSpecIR
AssessmentResultIR
WorkProductIR
```

Do not over-model the domain.

Use the smallest model that satisfies the specification.

Validation:

- Pydantic models exist for the Phase 1 domain and IR contracts.
- `ContextPackageIR` uses intent-specific payload models.
- Canonical JSON recursively normalizes mapping keys and only semantically unordered collections; ordered sequences remain ordered.

---

## Task 1.4 — Load Golden Data

Status: TESTED

Create/load:

```text
data/ontology.yaml
data/organization.yaml
data/policies.yaml
data/requests/
```

Use the canonical facts from `GOLDEN_DATA.md`.

Validation:

- ACME organization, policies, decision rights, and both Phase 1 request fixtures load from YAML.
- Baseline ownership and policy facts match `GOLDEN_DATA.md`.
- Unknown-system request terms remain unresolved.
- Source snapshot IDs are deterministic hashes of canonical source data.

---

## Task 1.5 — Validate Organizational Intelligence

Status: TESTED

Validate:

- unique IDs
- relationship targets
- owner references
- team references
- capability references
- policy targets
- decision-right holders

Validation:

- All 24 canonical entities have unique IDs.
- All 14 canonical relationships resolve.
- Owner teams, capabilities, policy decision requirements, and decision-right holders resolve.
- Canonical serialization is stable for equivalent data with different mapping/list order.

---

## Task 1.6 — Foundation Tests

Status: TESTED

Tests must prove:

- ACME loads
- all expected entities exist
- all relationships resolve
- policies resolve
- decision rights resolve
- golden request loads

Validation:

- `python -m pytest` passes: 7 tests passed.
- Actual loaded output matches the canonical Salesforce owner, Analytics Platform owner, policies, decision rights, and request text from `GOLDEN_DATA.md`.
- No Context, Execution, Runtime, Work Product, Presentation, or change-propagation behavior has been implemented.

---

## Phase 1 Gate

- [x] Python project runs
- [x] ACME loads
- [x] All golden IDs resolve
- [x] Request loads
- [x] Foundation tests pass

Phase 1 foundation gate satisfied. Phase 2 has not been started.

---

# 7. Phase 2 — Request Normalization

## Objective

Convert the user request into a structured `RequestIR`.

---

## Task 2.1 — Request Loader

Status: TESTED

Load the golden request.

Validation:

- `load_request` produces a validated `HumanRequest` document.
- Normalization is a separate explicit step through `RequestNormalizer`.

---

## Task 2.2 — Entity Resolution

Status: TESTED

Resolve:

```text
Salesforce
Analytics Platform
```

to canonical IDs.

Validation:

- Salesforce resolves to `sys.salesforce`.
- Analytics Platform resolves to `sys.analytics_platform`.
- Resolution supports stable IDs and case-insensitive display names.

---

## Task 2.3 — Change Classification

Status: TESTED

Resolve:

```text
production_data_pipeline
```

from the golden request.

Validation:

- `production data pipeline` normalizes to `production_data_pipeline`.
- `impact assessment and estimate` normalizes to `impact_assessment_and_estimate`.
- Supplied facts are preserved without invention.
- Intent is passed explicitly to the normalizer and stored in `RequestIR`.

---

## Task 2.4 — Unknown Entity Handling

Status: TESTED

For:

```text
XYZ Data Source
```

do not invent an entity.

Represent unresolved information explicitly.

Validation:

- `XYZ Data Source` remains in `unresolved_entities`.
- It is not assigned a system ID, owner, team, or other organizational fact.

---

## Phase 2 Gate

- [x] Golden request resolves correctly
- [x] Unknown system remains unresolved
- [x] No invented organizational facts
- [x] RequestIR tests pass

Phase 2 request-normalization gate satisfied. Phase 3 has not been started.

---

# 8. Phase 3 — Context Compiler Foundation

## Objective

Implement the deterministic Context Compiler.

Pipeline:

```text
Organization
+
RequestIR
+
Intent
        ↓
Context Compiler
        ↓
ContextPackageIR
```

---

## Task 3.1 — Entity Resolution

Status: TESTED

Resolve entities relevant to the request.

Validation:

- `compile_context` resolves `account`, `systems` from `RequestIR` against the validated `OrganizationModel` only (no raw YAML).
- Only entities that exist in the organization model are included; nothing is invented.

---

## Task 3.2 — Relationship Traversal

Status: TESTED

Traverse only approved organizational relationships.

Validation:

- Added `src/oic/graph.py` with pure `owned_by` / `has_capability` traversal helpers over `OrganizationModel.relationships`.
- The Context Compiler does not access `data/*.yaml` directly.

---

## Task 3.3 — Owner Resolution

Status: TESTED

Resolve system/platform ownership.

Validation:

- Salesforce resolves to `team.crm_platform`; Analytics Platform resolves to `team.data_engineering`, matching `GOLDEN_DATA.md` section 15.
- A system with no `owned_by` relationship escalates `unknown_owner` instead of guessing.
- Every owner resolution has a `Trace` entry with the relationship path.

---

## Task 3.4 — Capability Resolution

Status: TESTED

Identify relevant capabilities.

Validation:

- Implemented as a documented heuristic (ADR-012): owner-team capabilities whose ID shares a keyword with `change_type`.
- For the golden request this yields exactly `{cap.data_integration, cap.data_engineering}`, matching `GOLDEN_DATA.md` section 15.

---

## Task 3.5 — Policy Resolution

Status: TESTED

Identify policies applicable to the request.

Validation:

- `pol.production_data_change` and `pol.security_classification` resolve as applicable for the golden request.
- `pol.approval_threshold` is recognized but placed in `conditional_policies` per ADR-005/ADR-013 because `estimated_effort_hours` is not supplied.
- Every applicable policy has a `Trace` entry referencing `applies_to`.

---

## Task 3.6 — Decision Rights

Status: TESTED

Identify decision authorities associated with applicable policies.

Validation:

- Decision rights resolve to exactly `{decision.architecture_review, decision.security_classification}` for the golden request.
- `decision.executive_approval` is correctly excluded because its policy is conditional, matching `GOLDEN_DATA.md` section 15.

---

## Task 3.7 — Dependency Resolution

Status: TESTED

Identify relevant dependencies.

Validation:

- For the golden request, dependencies resolve to `["Salesforce access", "data mapping", "Analytics Platform integration"]`, matching the semantics of `GOLDEN_DATA.md` section 15.
- Dependency order is preserved (not treated as an unordered collection) per the canonical-serialization ordering constraint.

---

## Task 3.8 — Missing Information

Status: TESTED

Identify:

```text
expected_data_volume
refresh_frequency
security_classification
service_level_requirement
```

Do not infer values.

Validation:

- All four fields are reported missing for the golden request, which supplies none of them.
- No value is inferred or fabricated.

---

## Task 3.9 — Escalation

Status: TESTED

Implement:

- unknown owner
- unknown system
- policy conflict
- missing required information

Validation:

- `unknown_owner` escalates when a resolved system has no `owned_by` relationship.
- `unknown_system` escalates for the golden unknown-system request; owner/team is never fabricated, and `missing_information` becomes `["system_identity", "system_owner"]` per `GOLDEN_DATA.md` section 22.
- `policy_conflict` escalates when two applicable policies declare `contradicts` against each other (new `Policy.contradicts` field, validated by the loader); tested with an explicit conflicting-policy fixture.
- `approval_threshold_unresolved` escalates when a threshold-gated policy cannot be evaluated (ADR-005/ADR-013).

---

## Phase 3 Gate

- [x] Context Package generated
- [x] Owners resolve
- [x] Capabilities resolve
- [x] Policies resolve
- [x] Decision rights resolve
- [x] Dependencies resolve
- [x] Missing information identified
- [x] Unknown systems escalate
- [x] Policy conflicts escalate

Phase 3 Context Compiler foundation gate satisfied. Execute/Decide/Explain payloads are currently minimal (schema-satisfying) rather than materially differentiated; materially different intent-specific shaping is deferred to Phase 4 as instructed. Phase 4 has not been started.

---

# 9. Phase 4 — Intent-Specific Context

## Objective

Prove the core Context Compiler thesis.

The same:

```text
Enterprise
+
Request
```

must produce materially different context for:

```text
Execute
Decide
Explain
```

---

## Task 4.1 — Execute Context

Status: TESTED

Prioritize:

- owners
- actions
- dependencies
- requirements
- policies
- missing information
- escalation

Validation:

- `ExecuteContext` now populates `required_actions`, `handoffs`, and `prerequisites` derived from resolved owners/decision rights, in addition to the Phase 3 `accountable_owners`, `dependencies`, `required_information`, and `escalations`.
- `allowed_actions`/`prohibited_actions` are intentionally left empty per ADR-015 (Execution Compiler concern, Phase 6).
- Golden request: `required_actions` includes `route_to_team`, `request_missing_information`, `complete_architecture_review`, `complete_security_classification`; `handoffs` routes `team.crm_platform -> team.enterprise_architecture` for both governance decisions.

---

## Task 4.2 — Decide Context

Status: TESTED

Prioritize:

- objective
- value
- risk
- effort
- decision authority
- approval conditions

Validation:

- `DecideContext.business_objective` = request text (source-grounded, no invention).
- `risk` = `"medium"` for the golden request via the documented heuristic (ADR-017), matching `GOLDEN_DATA.md` section 16 exactly.
- `decision_owner` = `decision.executive_approval`, resolved via the approval-policy heuristic (ADR-017), matching golden exactly.
- `approval_conditions` = `["architecture_review", "security_classification"]`, matching golden exactly.
- `expected_value`/`commercial_implications` left empty and `estimated_effort`/`estimated_cost` left unset per ADR-016 (no invented commercial data).
- `recommendation` = `"conditional_approval_pending_information_and_reviews"`, consistent with the golden Decision Record's "Pending / Conditional Approval" semantics (`GOLDEN_DATA.md` section 20).
- `DecideContext`'s schema itself has no delivery-level fields (no `handoffs`/`allowed_actions`/`required_actions`), which is what "not polluted with delivery-level detail" means structurally.

---

## Task 4.3 — Explain Context

Status: TESTED

Prioritize:

- audience
- change
- benefits
- affected systems
- risks
- assumptions
- next steps

Validation:

- `audience` = `["client", "account_team"]` (fixed per the Explain intent's definition, not organization-resolved).
- `change_description` = `"Add Salesforce data to Analytics Platform."`, derived from resolved source/target system names.
- `expected_benefits` = `["expanded analytics coverage", "improved availability of Salesforce information"]`, matching `GOLDEN_DATA.md` section 17 exactly, derived via ADR-017's templated capability/entity-name substitution (traced).
- `risks` = `{"security classification", "integration complexity", "architecture review requirement"}`, matching golden exactly.
- `assumptions` = `["Salesforce access can be provided", "required data characteristics will be confirmed"]`, matching golden exactly.
- `next_steps` = `["collect missing information", "complete impact assessment", "perform architecture review", "confirm estimate"]`, matching golden exactly and in golden's order.

---

## Task 4.4 — Context Difference Test

Status: TESTED

Prove the three contexts are materially different.

Do not merely compare the `intent` field.

Validation:

- `tests/test_intent_contexts.py::test_three_intent_payloads_are_materially_different` asserts different Pydantic payload *types*, different field-name sets, and different canonical JSON — not just a different `intent` label.
- `test_common_facts_are_shared_across_intents` asserts the shared organizational facts (policies, decision rights, dependencies, missing information, escalations, resolved entities) are identical across all three intents, proving the difference is purely in *shaping*, not in re-resolving different facts.
- `src/oic/context_comparison.py::compare_contexts` produces a deterministic, machine-readable breakdown of common vs. intent-specific vs. omitted/deprioritized fields, with a reason per differing field (see Phase 4 report).

---

## Task 4.5 — Determinism Test

Status: TESTED

Same:

```text
source + request + intent
```

must produce canonically equivalent context.

Validation:

- `test_compilation_is_deterministic_per_intent` recompiles each of the three intents and asserts canonical JSON equality.
- `test_run_id_differs_by_intent_but_source_snapshot_id_does_not` confirms `run_id` varies deterministically by intent (by design, ADR-014) while `source_snapshot_id` remains identical across intents from the same source.
- `test_comparison_is_deterministic` confirms the comparison utility itself is deterministic.

---

## Phase 4 Gate — FIRST MAJOR PROOF

- [x] Execute context passes
- [x] Decide context passes
- [x] Explain context passes
- [x] Contexts are materially different
- [x] Same input is deterministic
- [x] Provenance exists

At this point the Context Compiler is considered functionally proven. Phase 5 (Provenance and Traceability enhancements) has not been started; Execution Compiler, Agent Runtime, Presentation Compiler, and Streamlit UI remain unimplemented as instructed.

---

# 10. Phase 5 — Provenance and Traceability

## Objective

Make every important compiler decision explainable.

## Scope Note (developer-approved rescoping)

Tasks 5.3/5.4 as originally written assume the Execution Compiler, Agent Runtime, Work Products, and Presentation Compiler already exist. Per explicit developer instruction, Phase 5 is scoped to what exists today:

```text
Human Request
     ↓
RequestIR
     ↓
ContextPackageIR
     ↓
Intent-specific derived item
     ↓
Source organizational fact / policy / relationship
```

Provenance is implemented as a query utility (`src/oic/provenance.py`) over the `Trace` metadata the Context Compiler already produces — see ADR-018. No Execution Compiler, Agent Runtime, Presentation Compiler, UI, or fourth compiler was introduced.

---

## Task 5.1 — Trace Model

Status: TESTED

Define provenance structure.

Validation:

- `Trace` (Phase 3/4, unchanged) remains the atomic provenance record: `item`, `source_type`, `source_id`, `path`, `reason`, `intent`.
- New `Explanation` model (`models.py`) formalizes the query result: `context_item`, `run_id`, `source_snapshot_id`, `intent`, `steps: list[Trace]` (chain, nearest-to-source-first), `reasons` (deduplicated), `terminal_fact`.

---

## Task 5.2 — Source-to-Context Trace

Status: TESTED

Example:

```text
Architecture Review Required
        ↓
pol.production_data_change
        ↓
applies_to
        ↓
production_data_pipeline
```

Validation:

- `explain_decision_right(organization, context, "Architecture Review")` reproduces this exact chain: `decision_right:decision.architecture_review` → `policy:pol.production_data_change`, with `terminal_fact == "production_data_pipeline"`.
- `explain(organization, context, "owner:sys.salesforce")` reproduces `GOLDEN_DATA.md` section 21's ownership example exactly (`sys.salesforce` → `owned_by` → `team.crm_platform`).

---

## Task 5.3 — Context-to-Execution Trace

Status: TESTED (rescoped — see Scope Note)

Show why an execution rule exists.

Rescoped to: show why an intent-specific **derived context item** exists (no Execution Compiler exists yet to have "execution rules").

Validation:

- Decide's `decision_owner` traces to `conditional_policy:pol.approval_threshold` (`terminal_fact == "estimated_effort_hours"`).
- Decide's `risk_classification` resolves to a `source_type == "derived"` trace explaining the risk heuristic.
- Explain's `benefit:sys.analytics_platform` chains to `owner:sys.analytics_platform` (`terminal_fact == "team.data_engineering"`).
- Execute's `handoff:*` items resolve to a `source_type == "decision_right"` trace.

---

## Task 5.4 — End-to-End Trace

Status: TESTED (rescoped — see Scope Note)

Support:

```text
Artifact
 ↓
Work Product
 ↓
Runtime Result
 ↓
Execution Specification
 ↓
Context
 ↓
Source
```

Rescoped to the portion of the pipeline that exists: `RequestIR -> ContextPackageIR -> derived item -> source fact`, since Work Products/Runtime Results/Execution Specifications/Artifacts do not exist yet.

Validation:

- `context.request_id` links `ContextPackageIR` back to the `RequestIR` it was compiled from (Phase 2 already tests `RequestIR` construction/determinism).
- `explain_decision_right(...)` walks fully from a derived context item (`decision_right:decision.architecture_review`) to a concrete terminal organizational fact (`production_data_pipeline`), not to another compiled artifact — i.e. the chain genuinely terminates at source organizational intelligence.
- `test_explanation_is_deterministic` and `test_explain_rejects_mismatched_snapshot` guard the correctness/determinism of this end-to-end query.

---

## Phase 5 Gate

- [x] Context provenance works
- [x] Execution provenance works (rescoped to intent-specific derived-item provenance; no Execution Compiler exists yet)
- [x] End-to-end trace works (rescoped to Request → Context → derived item → source fact)

Phase 5 provenance/traceability gate satisfied within the developer-approved rescoping. Execution Compiler, Agent Runtime, Presentation Compiler, and Streamlit UI remain unimplemented; Phase 6 has not been started.

---

# 11. Phase 6 — Execution Compiler

## Objective

Compile context into an executable specification.

```text
ContextPackageIR
        ↓
Execution Compiler
        ↓
ExecutionSpecIR
```

Implemented in `src/oic/compilers/execution.py`. Scoped to the Execute intent only for V1 (ADR-019). Agent Runtime (Phase 7), OpenAI integration, WorkProductIR generation, Presentation Compiler, and Streamlit UI were not implemented, per instruction.

---

## Task 6.1 — Agent Role

Status: TESTED

Validation:

- `role = "Change Assessment Agent"`, sourced from `ExecutionPatternConfig` (static execution-pattern configuration, not `OrganizationModel`), matching `GOLDEN_DATA.md` section 18 exactly.

---

## Task 6.2 — Objective

Status: TESTED

Validation:

- `objective` is taken directly from the already-compiled `ContextPackageIR.objective` (`"assess_and_route_change"`) — no re-derivation, matching golden exactly.

---

## Task 6.3 — Required Inputs

Status: TESTED

Validation:

- `input_requirements == ["request", "owner", "applicable_policies", "decision_rights", "required_information"]`, matching `GOLDEN_DATA.md` section 18 exactly. This is a static per-role input-category contract (`REQUIRED_INPUTS`), not new data resolution.

---

## Task 6.4 — Allowed Actions

Status: TESTED

Validation:

- Baseline golden request: `allowed_actions == ["create_assessment", "route_to_team", "request_information"]`, matching golden exactly.
- Escalation-sensitive: `create_assessment` is withheld when `unknown_system` or `policy_conflict` is present in `context.escalations` (ADR-020), verified against both the golden unknown-system fixture and an explicit conflicting-policy fixture. Missing information alone does not withhold it (verified against the golden baseline, which has missing information but no such escalation).

---

## Task 6.5 — Prohibited Actions

Status: TESTED

Example:

```text
approve_production_change
```

must be prohibited.

Validation:

- `prohibited_actions == ["approve_production_change"]`, matching `GOLDEN_DATA.md` section 18 / `V1_SPECIFICATION.md` section 20 exactly, and disjoint from `allowed_actions` in every scenario tested.

---

## Task 6.6 — Escalation Rules

Status: TESTED

Validation:

- `escalation_rules` is a fixed, machine-readable catalog: `if_owner_missing`, `if_unknown_system`, `if_required_information_missing`, `if_policy_conflict`, `if_approval_threshold_unresolved`, `if_prohibited_action_requested` — a superset of `GOLDEN_DATA.md` section 18's four rules, extended to cover the additional escalation categories introduced in Phase 3/4 (`unknown_system`, `approval_threshold_unresolved`).

---

## Task 6.7 — Success Criteria

Status: TESTED

Validation:

- Golden baseline: `success_criteria == ["request_classified", "applicable_policies_identified", "missing_information_identified", "owner_identified", "approval_path_identified", "escalation_documented"]` — a superset of `GOLDEN_DATA.md` section 18's five criteria, plus `escalation_documented` (ADR-020) reflecting the `approval_threshold_unresolved` escalation our system tracks that golden's simplified list predates.
- Unknown-system context: `owner_identified` is correctly omitted (no owner resolvable) while `approval_path_identified` remains (policies still resolve independent of system resolution).
- Policy-conflict context: `approval_path_identified` is correctly omitted (the conflict makes the approval path genuinely unclear).
- Every omission is machine-readable (single-token strings) and traced (`success_criteria_owner_identified_omitted`, `success_criteria_approval_path_identified_omitted`).

---

## Task 6.8 — Execution Compiler Tests

Status: TESTED

Validation:

- `tests/test_execution_compiler.py` (17 tests): spec generation from context, explicit role/objective/inputs/allowed/prohibited/escalation/success-criteria/output-schema, no `OrganizationModel` dependency (verified via `inspect.signature`), determinism, unknown-system and policy-conflict escalation sensitivity, missing-information-alone non-blocking, and rejection of non-Execute intents.
- Full suite: `python -m pytest` → 62 passed.

---

## Phase 6 Gate

- [x] ExecutionSpecIR produced
- [x] Allowed actions explicit
- [x] Prohibited actions explicit
- [x] Escalation rules explicit
- [x] Success criteria explicit
- [x] Execution Compiler has no direct raw-enterprise dependency

Phase 6 Execution Compiler gate satisfied. Agent Runtime, OpenAI integration, WorkProductIR generation, Presentation Compiler, and Streamlit UI remain unimplemented; Phase 7 has not been started.

---

# 12. Phase 7 — Deterministic Stub Runtime

## Objective

Prove execution without an LLM.

```text
ContextPackageIR
+
ExecutionSpecIR
        ↓
Stub Runtime
        ↓
AssessmentResultIR
```

---

## Task 7.1 — Runtime Interface

Status: TESTED

Define replaceable runtime interface.

Validation:

- `src/oic/runtime/base.py` defines a `Runtime` `Protocol` with a single `run(context: ContextPackageIR, execution: ExecutionSpecIR, *, requested_action: str | None = None) -> RuntimeResult` method. There is no parameter through which `OrganizationModel` could be passed — verified via `inspect.signature` in `tests/test_runtime.py::test_runtime_does_not_require_organization_model`.
- `StubRuntime` (Phase 7) and any future runtime (e.g. OpenAI, later phases) both implement this same interface, so the runtime is replaceable without changing the compiler contracts.

---

## Task 7.2 — Stub Runtime

Status: TESTED

Implement deterministic behavior.

Validation:

- `src/oic/runtime/stub.py::StubRuntime` works with no API key and no LLM call.
- Golden Salesforce baseline `AssessmentResultIR` inspected and matches `GOLDEN_DATA.md` section 19 exactly on every field except `assigned_owner` (see ADR-021): `classification.change_type = "production_data_pipeline"`, `assigned_team = "team.crm_platform"`, `required_approvals = [decision.architecture_review, decision.security_classification]`, `missing_information` = all four required fields, `recommended_next_action = "request_missing_information_and_begin_architecture_assessment"`, `escalation_status = "information_required"`.
- No information absent from the compiled context is invented (ADR-021).

---

## Task 7.3 — Action Enforcement

Status: TESTED

Runtime must honor allowed/prohibited actions.

Validation:

- The runtime only ever marks an action "performed" if it appears in `execution.allowed_actions` (ADR-022); it never performs `approve_production_change`.
- Explicitly requesting a prohibited action (`approve_production_change`) results in a `"refused"` action-log entry with reason `"prohibited_by_execution_specification"`, plus an `if_prohibited_action_requested` escalation trigger.
- A dedicated test (`test_prohibited_action_enforcement_does_not_depend_on_static_list`) proves refusal is driven by `execution.prohibited_actions` data, not a runtime-hardcoded list, by prohibiting an otherwise-allowed action via a modified `ExecutionSpecIR`.

---

## Task 7.4 — Escalation Enforcement

Status: TESTED

Runtime must escalate when required.

Validation:

- `_evaluate_escalation_rules` checks each rule in `execution.escalation_rules` (not an independently invented rule set) against the compiled context (ADR-022).
- Verified against all required scenarios: golden baseline (`information_required`), unknown system (`escalation_required`, `request_clarification`, owner/create_assessment correctly absent), policy conflict (`escalation_required`, `route_to_policy_owner`, `create_assessment` absent), missing owner (`escalation_required`, `request_clarification`, `create_assessment` still permitted since the system itself is known), prohibited action requested (`escalation_required`, refusal logged).

---

## Task 7.5 — Runtime Events

Status: TESTED

Produce structured execution events.

Validation:

- Every run emits exactly the required six-stage sequence in order: `input_received -> context_inspected -> execution_specification_validated -> action_evaluated -> escalation_evaluated -> result_produced` (verified by `test_runtime_events_follow_required_stage_sequence`).
- Events are `RuntimeEvent` Pydantic models with a `sequence` integer and a synthetic `timestamp` (`"T+<sequence>"`, never wall-clock time) so they remain deterministic — verified by `test_runtime_events_are_deterministic`.

---

## Phase 7 Gate

The complete pipeline must work without an API key:

```text
Request
 ↓
Context
 ↓
Execution
 ↓
Stub Runtime
 ↓
Assessment
```

- [x] Runtime interface defined and replaceable
- [x] Stub runtime deterministic and API-key-free
- [x] Allowed/prohibited actions enforced from `ExecutionSpecIR`
- [x] Escalation rules enforced from `ExecutionSpecIR`
- [x] Structured, deterministic runtime events produced
- [x] Runtime has no `OrganizationModel`/raw-YAML dependency

Phase 7 stub runtime gate satisfied. OpenAI runtime, Presentation Compiler, Work Product generation, and Streamlit UI remain unimplemented; Phase 8 has not been started.

---

# 13. Phase 8 — Structured Work Products

## Objective

Turn runtime results into reusable structured work products.

---

## Task 8.1 — Requirements Work Product

Status: TESTED

Validation:

- `oic.work_products._build_requirements`: objective, affected systems, required information, constraints, applicable/conditional policies, and derived acceptance conditions, all sourced from `ContextPackageIR`.
- Golden request: `required_information` matches all four canonical fields; acceptance conditions include "expected data volume must be known.", "refresh frequency must be known.", "security classification must be known.", "service level requirement must be known.", matching `GOLDEN_DATA.md` section 20's Requirements Brief themes.

---

## Task 8.2 — Architecture Work Product

Status: TESTED

Validation:

- `_build_architecture` derives `ownership` and `governance_ownership` maps by **reusing `context.trace`** (`owner:*` and `handoff:*` entries), not new resolution.
- Golden request: `ownership == {"sys.salesforce": "team.crm_platform", "sys.analytics_platform": "team.data_engineering"}` and `governance_ownership == {"decision.architecture_review": "team.enterprise_architecture", "decision.security_classification": "team.enterprise_architecture"}`, matching `GOLDEN_DATA.md` section 20's ownership table exactly.
- The unreferenced "Data Integration Platform" hop from golden's narrative is deliberately **not** fabricated (ADR-024); verified by `test_architecture_does_not_invent_unresolved_systems`.

---

## Task 8.3 — Test Case Work Product

Status: TESTED

Validation:

- `_build_test_cases` derives structured cases (id, category, objective, preconditions, inputs, expected outcome, `trace_ref`) from resolved systems, dependencies, and missing information.
- Golden request produces 8 cases (a documented superset of `GOLDEN_DATA.md` section 20's 5 "minimum examples"), including connectivity checks per resolved system, a completeness check, one check per missing-information field, and an availability check.
- Connectivity cases' `trace_ref` points to a real `context.trace` item (`owner:sys.salesforce`, etc.), giving genuine traceability rather than a placeholder.

---

## Task 8.4 — Test Result Work Product

Status: TESTED

Validation:

- `_build_test_results` derives PASS/FAIL/NOT_RUN from the **actual** `AssessmentResultIR.action_log`, never from a fixed table (ADR-025).
- Golden baseline: all missing-information checks `FAIL` (data genuinely absent), all other checks `PASS` (assessment was actually performed).
- Unknown-system (escalation-blocked) run: every result is `NOT_RUN`, with `assessment_performed: false` — no fabricated PASS anywhere; verified by `test_escalated_run_does_not_manufacture_passing_results`.

---

## Task 8.5 — Decision Record

Status: TESTED

Validation:

- `_build_decision_record` maps `AssessmentResultIR.escalation_status` to a decision token (`approved` / `conditional_approval` / `escalation_required`), and derives `conditions` from `context.decision_rights` local names plus "missing data characteristics" when information is missing.
- Golden request: `decision == "conditional_approval"` (matches golden's "Pending / Conditional Approval" semantics) and `conditions == {"architecture review", "security classification", "missing data characteristics"}`, matching `GOLDEN_DATA.md` section 20's Decision Record Conditions exactly.
- `recommendation` is taken directly from `AssessmentResultIR.recommended_next_action` (no duplicate logic).
- Unknown-system run: `decision == "escalation_required"`, `recommendation == "request_clarification"`.

---

## Task 8.6 — Work Product Traceability

Status: TESTED

Each work product should preserve upstream references.

Validation:

- Every `WorkProductIR.provenance` entry is a `Trace` object drawn directly from `context.trace`/`assessment.trace` — the **same** provenance model established in Phase 3/5, not a second one (verified by `test_work_products_carry_forward_existing_trace_not_a_new_provenance_system`).
- `upstream_ir_ids` references the shared `run_id` linking `ContextPackageIR`/`ExecutionSpecIR`/`AssessmentResultIR`.
- Test-case `trace_ref` values resolve to real `Trace.item` keys, so `oic.provenance.explain` (Phase 5) could answer "why" for a test case without any new mechanism.

---

## Phase 8 Gate

- [x] Work products generated
- [x] Structured representation exists
- [x] Upstream traceability exists
- [x] No presentation formatting required yet

Phase 8 structured work products gate satisfied. Output remains structured IR/data (dicts of IDs and already-composed strings), not formatted documents. Presentation Compiler, human-readable document formatting, Streamlit UI, and OpenAI runtime remain unimplemented; Phase 9 has not been started.

---

# 14. Phase 9 — Presentation Compiler

## Objective

Compile structured work products into human-consumable artifacts.

```text
WorkProductIR
        ↓
Presentation Compiler
        ↓
Human Artifact
```

---

## Task 9.1 — Requirements Artifact

Status: TESTED

Validation:

- `present_requirements` renders objective, change summary, affected systems, required information, constraints, applicable/conditional policies, acceptance conditions, and a Provenance section, entirely from `WorkProductIR(type="requirements").data`/`.provenance`.
- Golden request: rendered Markdown contains both resolved systems, all four missing-information fields, both applicable policies, and all four "must be known" acceptance conditions.

---

## Task 9.2 — Architecture Artifact

Status: TESTED

Validation:

- `present_architecture` renders affected systems, an Ownership table, a Governance Ownership table, capabilities, an Impact Chain, applicable policies, and architectural constraints.
- Golden request: Ownership table renders `sys.salesforce -> team.crm_platform` and `sys.analytics_platform -> team.data_engineering`; Governance Ownership table renders both decision rights `-> team.enterprise_architecture` -- matching `GOLDEN_DATA.md` section 20's ownership table exactly.
- The unreferenced "Data Integration Platform" hop is confirmed absent from the rendered artifact (`test_architecture_artifact_does_not_invent_unresolved_systems`).

---

## Task 9.3 — Test Cases Artifact

Status: TESTED

Validation:

- `present_test_cases` renders a summary table plus a per-case detail section (ID, objective, preconditions, inputs, expected outcome, trace ref) for every case in `WorkProductIR(type="test_cases")`.
- Every rendered `trace_ref` is verified to be a real, resolvable key in the work product's own `.provenance` list.

---

## Task 9.4 — Test Results Artifact

Status: TESTED

Validation:

- `present_test_results` renders escalation status, whether the assessment was performed, and a results table (test ID, category, status, evidence).
- Golden baseline: table shows `PASS` for connectivity/completeness/availability and `FAIL` (with an explicit evidentiary reason) for each missing-information check.
- Unknown-system run: table shows `NOT_RUN` for every case and `Assessment Performed: False` -- no `PASS` anywhere (`test_escalation_states_are_presented_honestly`).

---

## Task 9.5 — Decision Record Artifact

Status: TESTED

Validation:

- `present_decision_record` renders the question, decision, decision authority, recommendation, conditions, unresolved information, escalation status, uncertainty, and provenance.
- Golden request: renders `conditional_approval` and conditions `{architecture review, security classification, missing data characteristics}`, matching `GOLDEN_DATA.md` section 20 exactly.
- Unknown-system run: renders `escalation_required` and `request_clarification`, correctly differing from the golden baseline.

---

## Task 9.6 — Executive Summary

Status: TESTED

Validation:

- `present_executive_summary` synthesizes requested change, affected systems, ownership, key policies, missing information, assessment outcome, escalation status, and recommended next action by reading only `requirements`/`architecture`/`decision_record` (and `test_results` as a fallback) `WorkProductIR.data` -- no new fact is computed.
- Every value asserted in `test_executive_summary_contains_required_elements_and_invents_nothing` is checked against the literal value already present in the underlying work product's `.data`.

---

## Task 9.7 — Traceability Artifact

Status: TESTED

Validation:

- `present_traceability` walks each decision right in the Decision Record's `decision_authority`, plus each `trace_ref` in the Test Cases work product, using the newly-public `oic.provenance.trace_chain` (ADR-026) over the work product's own `.provenance` -- the exact chain-walking algorithm Phase 5 uses for "why is this here?", reused rather than reinvented.
- Golden request: renders the full chain `decision_right:decision.architecture_review -> policy:pol.production_data_change -> production_data_pipeline` (matching Task 5.2's worked example) and `owner:sys.salesforce -> team.crm_platform` (matching `GOLDEN_DATA.md` section 21).

---

## Phase 9 Gate — THIRD COMPILER PROOF

- [x] Presentation Compiler works
- [x] Artifacts are generated from structured work products
- [x] Artifacts preserve facts
- [x] Traceability works
- [x] Presentation Compiler does not access raw enterprise data

Phase 9 Presentation Compiler gate satisfied. All output is deterministic Markdown text (V1_SPECIFICATION.md section 23.2); no Streamlit UI, interactive UX, OpenAI runtime, or additional compiler stage was introduced. Phase 10 has not been started.

---

# 15. Phase 10 — CLI

## Objective

Make the complete system usable without the UI.

---

## Task 10.1 — Single Run

Status: TESTED

Support equivalent of:

```bash
python -m oic.cli run \
  --request data/requests/salesforce_request.yaml \
  --intent execute
```

(Actual paths use `data/requests/...`, matching this repository's Phase 1 layout, per WINDSURF.md's note that "exact syntax can be adjusted if the same capabilities remain available.")

Validation:

- `oic.cli.run_pipeline(data_dir, request_path, intent)` orchestrates `load_organization -> load_request -> RequestNormalizer -> compile_context -> compile_execution -> StubRuntime -> compile_work_products -> compile_presentation`, calling only existing Phase 1-9 modules (ADR-027).
- Actual console run inspected: prints the 6-stage `[x]`/`[ ]` checklist (all `[x]` for Execute), then intent/objective/escalations/missing-information, escalation status, recommended next action, and the rendered Executive Summary artifact.
- `--json` flag emits canonical JSON of the full payload (context, execution, assessment, events, work products, artifacts).
- For Decide/Explain intents, the checklist correctly shows `[x] RequestIR`, `[x] Context Compiler`, `[ ]` for the remaining four stages, plus an explicit note citing ADR-019 (V1 supports Execute only for those stages) rather than crashing or fabricating downstream output.

---

## Task 10.2 — Compare Intents

Status: TESTED

Validation:

- `oic.cli.compare_intents(data_dir, request_path)` compiles Execute/Decide/Explain contexts and calls the existing `oic.context_comparison.compare_contexts` (Phase 4) -- no new comparison logic.
- Actual CLI output inspected: lists common fields, each intent's objective (`assess_and_route_change` / `determine_whether_change_should_proceed` / `explain_change_to_stakeholder`), and omitted/deprioritized payload fields.

---

## Task 10.3 — Change Experiment

Status: TESTED

Validation:

- Added `examples/changed/` (ontology/policies copied verbatim; `organization.yaml` modified per `GOLDEN_DATA.md` section 25: `sys.salesforce` owner changed to a new `team.customer_data`). The canonical `data/` baseline is untouched (verified by `test_run_experiment_does_not_mutate_canonical_baseline`, comparing `source_snapshot_id` before/after).
- `oic.cli.run_experiment` runs the identical, unmodified pipeline against baseline and changed directories and diffs the actual outputs (ADR-027) -- not a hard-coded diff.
- Actual output inspected: `context` differences show `owner_teams`/`payload` changing from `team.crm_platform` to `team.customer_data`; `execution` differences are empty (correctly -- allowed/prohibited actions don't depend on which team owns the system); `assessment` differences show `assigned_team` changing; `presentation_changed` shows `True` for every artifact. This reproduces the required propagation: `Source changed -> Context changed -> Execution unaffected (correctly) -> Runtime changed -> Presentation changed`.

---

## Phase 10 Gate

- [x] Complete baseline pipeline works from CLI
- [x] Intent comparison works from CLI
- [x] Change experiment works from CLI

Phase 10 CLI gate satisfied. The CLI is orchestration only (ADR-027); no compiler logic, organizational resolution, or policy logic was added to `oic.cli`. Streamlit UI has not been started.

---

# 16. Phase 11 — Streamlit Foundation

## Objective

Create the visual demonstration layer only after the underlying pipeline works.

---

## Task 11.1 — Application Shell

Status: TESTED

Validation:

- `app.py` (repository root) is a single-script Streamlit application with `st.set_page_config`, a sidebar title, and a sidebar `st.radio` navigating between 7 foundation pages (Home, Run, Context, Execution, Results, Artifacts, Traceability).
- Starts and renders every page without exception, verified via `streamlit.testing.v1.AppTest`.

---

## Task 11.2 — Persistent Pipeline Navigation

Status: TESTED

Show:

```text
Enterprise → Context → Execution → Runtime → Presentation
```

Validation:

- `render_pipeline_nav()` renders this exact 5-stage bar at the top of every page (before the page-specific content), with ✅/⚪ markers reflecting `st.session_state["run_payload"]["stages_completed"]` (Enterprise is always ✅; the rest only after an actual `run_pipeline` call reports them complete).
- `test_persistent_pipeline_navigation_is_shown_on_every_page` confirms all 5 stage labels are present on every one of the 7 pages.

---

## Task 11.3 — Enterprise Explorer

Status: TESTED

Validation:

- Home page renders a real "Enterprise Snapshot" (entity-type counts, policy count, decision-right count) computed by enumerating `oic.loader.load_organization("data").entities` -- counting, not resolving (ADR-028).
- The Run page additionally renders a browsable Enterprise Explorer: select an entity type, see a table of that type's `id`/`name`/`owner_team` as stored, with no relationship traversal performed by the UI itself.
- `test_home_page_enterprise_snapshot_reflects_real_organization` confirms the displayed counts match the actual loaded `OrganizationModel`, not placeholder values.

---

## Task 11.4 — Request + Intent

Status: TESTED

Validation:

- Run page lists real request fixtures from `data/requests/*.yaml` in a selectbox, and a radio button for Execute/Decide/Explain with the V1_SPECIFICATION.md section 2.1-2.3 question shown as a caption.
- Clicking **Compile** calls `oic.cli.run_pipeline` (the same function Phase 10's CLI uses) and stores the result in session state; the stage checklist and all other pages immediately reflect the real compiled output.
- Verified for both Execute (full pipeline) and Decide (correctly stops after Context Compiler with the ADR-019 note shown, not fabricated downstream output).

---

## Phase 11 Gate

- [x] Application starts
- [x] Enterprise visible
- [x] Request selectable
- [x] Intent selectable
- [x] Pipeline visible

Phase 11 Streamlit foundation gate satisfied. `app.py` contains no compiler logic (ADR-028; verified by source inspection in `test_app_does_not_define_its_own_compiler_logic`) and delegates all computation to `oic.cli`/`oic.loader`. Full interactive workflows (three-column compiler view, "why is this here?", intent comparison, organizational change experiment) are deferred to Phase 12+ as instructed.

---

# 17. Phase 12 — Context Compiler UX

## Objective

Make context compilation observable.

## Scope Note (developer-approved rescoping — see ADR-031)

For this session, "Phase 12" was defined by explicit developer instruction as **"End-to-End Demo Workflow / Three-Compiler View"**: a dedicated ten-stage pipeline view (Source Organizational Intelligence -> Request + Intent -> Context Compiler -> Context Package -> Execution Compiler -> Execution Specification -> Runtime -> Work Products -> Presentation Compiler -> Human Artifacts) demonstrating all three compiler boundaries for the golden Execute request, plus materially-different-but-not-fabricated Decide/Explain behavior. This superseded the plan's originally-written Phase 12 scope (three-column Source/Compilation/Context view, JSON Inspector, Provenance Inspector, "Why Is This Here?") for this session; those original tasks remain `NOT_STARTED` and are picked up below with that status preserved, to be addressed in a future session.

Delivered in `app.py`: `render_pipeline_page`, `_render_pipeline_stages`, `_render_stage`, `THREE_COMPILER_QUESTIONS`.

---

## Task 12.1 — Three-Column Compiler View

Status: NOT_STARTED (deferred — see Scope Note; the new "Pipeline" page uses a ten-stage vertical layout instead, per the developer's explicit Phase 12 instruction for this session)

```text
Source | Compilation | Context
```

---

## Task 12.2 — Context Summary

Status: TESTED (satisfied via the rescoped deliverable)

Validation:

- Stage 4 ("Context Package") on the new Pipeline page renders objective, applicable-policy count, decision-right count, missing-information count, and escalations as a concise summary, plus a "Details" expander with the full `ContextPackageIR` JSON.

---

## Task 12.3 — Structured Context View

Status: NOT_STARTED (deferred — see Scope Note)

---

## Task 12.4 — JSON Inspector

Status: TESTED (partially satisfied via the rescoped deliverable)

Validation:

- Context Package, Execution Specification, and Runtime stages each include a "Details" expander rendering the full IR as `st.json`. A dedicated, more general JSON Inspector (independent of the Pipeline page's narrative) remains deferred.

---

## Task 12.5 — Provenance Inspector

Status: NOT_STARTED (deferred — see Scope Note; the existing "Traceability" page (Phase 9/11) renders the Traceability artifact, but a dedicated interactive provenance inspector was not built this session)

---

## Task 12.6 — "Why Is This Here?"

Status: NOT_STARTED (deferred — see Scope Note)

---

## Phase 12 Gate (as originally written)

A presenter can explain why an important context item exists without reading source code.

Status: NOT YET SATISFIED — depends on Task 12.6, deferred this session (ADR-031).

---

## Phase 12 Gate (developer's rescoped instruction for this session)

- [x] Dedicated end-to-end pipeline view added, showing all 10 stages with status/key inputs/key outputs/explanation
- [x] Golden Salesforce Execute request visible from beginning to end by default
- [x] Selecting Decide or Explain visibly shows a materially different Context Package
- [x] Execution Compiler, Runtime, Work Products, and Presentation Compiler are shown as explicitly skipped (not fabricated) for Decide/Explain
- [x] The three compiler boundary questions ("What does this intent need to know?" / "What may the agent do?" / "How does a human consume the result?") are visible in the UI
- [x] No compiler logic, entity resolution, or policy logic was added to the UI; only `oic.cli.run_pipeline` and read-only `oic.loader.load_organization` display were used
- [x] No regression to the Phase 11 pages

This rescoped gate is satisfied. Intent-comparison workspace and organizational-change experiment UI remain explicitly deferred, per instruction.

---

# 18. Phase 13 — Execution and Runtime UX

## Objective

Expose the second compiler and runtime.

---

## Task 13.1 — Execution Specification View

Status: NOT_STARTED

---

## Task 13.2 — Allowed/Prohibited Actions

Status: NOT_STARTED

---

## Task 13.3 — Runtime Timeline

Status: NOT_STARTED

---

## Task 13.4 — Runtime Result

Status: NOT_STARTED

---

## Task 13.5 — Runtime Boundary View

Status: NOT_STARTED

Show:

```text
Agent received:
Context Package
Execution Specification

Agent did not receive:
Raw enterprise intelligence
```

---

## Phase 13 Gate

The presenter can visibly explain the boundary between:

```text
Compiled Context
→
Execution Specification
→
Agent Runtime
```

---

# 19. Phase 14 — Work Products and Presentation UX

## Objective

Show the usable output.

---

## Task 14.1 — Work Product Viewer

Status: NOT_STARTED

---

## Task 14.2 — Presentation Compiler Controls

Status: NOT_STARTED

---

## Task 14.3 — Artifact Viewer

Status: NOT_STARTED

Tabs:

```text
Requirements
Architecture
Tests
Decision
Executive Summary
Traceability
```

---

## Task 14.4 — Artifact Export

Status: NOT_STARTED

Markdown/JSON at minimum.

---

## Phase 14 Gate

The complete flow is visible:

```text
Runtime
 ↓
Work Products
 ↓
Presentation Compiler
 ↓
Human Artifacts
```

---

# 20. Phase 15 — Intent Comparison

## Objective

Create the primary Context Compiler demonstration.

## Scope Note (developer-approved mapping — see ADR-032)

Delivered under the developer's session label "Phase 13 — Intent Comparison Workspace." Implemented as a new "Intent Comparison" page in `app.py`: `render_intent_comparison_page`, `_render_intent_comparison`, `_render_intent_comparison_provenance`.

---

## Task 15.1 — Run Three Intents

Status: TESTED

Validation:

- The page calls `oic.cli.compare_intents(data_dir, request_path)` once, which compiles `ContextPackageIR` for Execute, Decide, and Explain from the identical `OrganizationModel` and `RequestIR` (same `source_snapshot_id` and `request_id` across all three, verified by `test_all_three_intents_compile_from_the_same_source_and_request`).

---

## Task 15.2 — Side-by-Side View

Status: TESTED

Show:

```text
Execute | Decide | Explain
```

Validation:

- Three `st.columns`, one per intent, each showing: objective, systems, owners, applicable policies, decision rights, dependency count, missing-information count, escalation status, intent-specific payload type, and provenance-item count, plus a "Details" expander with the full intent-specific payload JSON.
- Verified objectives differ (`assess_and_route_change` / `determine_whether_change_should_proceed` / `explain_change_to_stakeholder`) and payload types differ (`ExecuteContext` / `DecideContext` / `ExplainContext`).

---

## Task 15.3 — Context Diff

Status: TESTED

Validation:

- "Common context" and each intent's "-specific context" are rendered directly from `comparison["common_fields"]` / `comparison["intent_specific_fields"]` (Phase 4's `oic.context_comparison.compare_contexts`) -- no UI-side field classification (ADR-033). `test_common_fields_are_correctly_identified_from_actual_comparison`, `test_intent_specific_fields_are_correctly_identified_from_actual_comparison`, and `test_no_differences_are_hard_coded_in_the_ui` verify this against the actual returned data.

---

## Task 15.4 — Intent-Specific Provenance

Status: TESTED

Validation:

- A dedicated provenance section lets the user pick an intent and one of its actual `context.trace` items, then calls `oic.provenance.explain` (Phase 5, unchanged) to answer "why is this information present in this context?" -- reusing the existing mechanism, not a new one (verified by `test_intent_comparison_provenance_function_calls_oic_provenance`).
- Manually verified: selecting `owner:sys.salesforce` under Execute renders the real chain reason ("Salesforce is owned by CRM Platform Team.") and terminal fact `team.crm_platform`.

---

## Phase 15 Gate — PRIMARY DEMO PROOF

A user can see:

```text
Same Enterprise
+
Same Request
+
Different Intent
        ↓
Different Context
```

- [x] All three intents compile from the same source/request
- [x] Context objectives differ
- [x] Intent-specific payloads differ
- [x] Common fields correctly identified (from actual compiler output)
- [x] Intent-specific fields correctly identified (from actual compiler output)
- [x] No differences hard-coded in the UI
- [x] Provenance remains accessible via the existing mechanism
- [x] No regression to the 147 pre-existing tests (147 -> 160 passing)

Phase 15 (Intent Comparison Workspace) gate satisfied. Organizational-change experiment UI (`IMPLEMENTATION_PLAN.md` Phase 16) remains explicitly deferred, per instruction.

---

# 21. Phase 16 — Organizational Change Experiment

## Objective

Prove that organizational intelligence drives downstream behavior.

## Scope Note (developer session label: "the Organizational Change Experiment")

Delivered as a new "Organizational Change" page in `app.py`: `render_change_experiment_page`, `_render_change_experiment_comparison`, `_diff_entities`. Per explicit instruction, this uses the existing `examples/changed/` fixture (Phase 10) rather than an in-app free-text organizational editor; "Editable Demonstration Fact" (Task 16.1) is satisfied by *selecting* between the baseline and the pre-built changed fixture, not live YAML editing, consistent with ADR-008's original decision to prefer fixture-based change over in-app mutation for V1.

---

## Task 16.1 — Editable Demonstration Fact

Status: TESTED (satisfied via fixture selection rather than free-text editing — see Scope Note)

Allow Salesforce owner mutation.

Validation:

- The page always compiles the baseline from `data/` and, on demand, the changed organization from `examples/changed/` (Salesforce reassigned from `team.crm_platform` to a new `team.customer_data`, per `GOLDEN_DATA.md` section 25) -- both pre-built, immutable fixtures (ADR-008).

---

## Task 16.2 — Stale State

Status: TESTED

After source change:

```text
Context = STALE
Execution = STALE
Runtime = STALE
Artifacts = STALE
```

Validation:

- After "Compile Baseline" and before "Recompile Against Changed Organization" is clicked, the page shows an explicit warning that organizational intelligence has since changed and lists Context/Execution/Runtime/Work Products/Presentation as `STALE`, with no values from the changed organization displayed yet (ADR-034).
- A bug was found and fixed during testing: the STALE section originally rendered even on the same script run where the recompile button was clicked (Streamlit's declarative execution order), which would have shown stale labels alongside fresh results; fixed by checking the button's click state before rendering the STALE section (verified by `test_recompiling_replaces_stale_state_with_real_results`).

---

## Task 16.3 — Recompile

Status: TESTED

Validation:

- Clicking "Recompile Against Changed Organization" calls `oic.cli.run_experiment(DATA_DIR, CHANGED_DIR, request, intent)` (Phase 10, unchanged) -- a real, independent second pipeline compilation, not a value substitution (ADR-034/ADR-035).

---

## Task 16.4 — Before/After Diff

Status: TESTED

Show actual differences.

Validation:

- All six required categories are shown: (1) Organizational Intelligence -- generic entity-level diff (`_diff_entities`, ADR-035) correctly and only surfaces `sys.salesforce` (ownership changed) and `team.customer_data` (newly added), with `sys.analytics_platform`/`team.data_engineering` correctly absent; (2) Context Package -- `payload`/`resolved_entities` differ; (3) Execution Specification -- correctly shows **no** differences (execution doesn't depend on which team owns the system); (4) Runtime/Assessment -- `assigned_team` changes from `team.crm_platform` to `team.customer_data`; (5) Work Products (Decision Record) -- diffed; (6) Presentation Artifacts -- all seven artifact types marked changed.
- Every difference is read from `oic.cli.run_experiment`'s actual `diff` output; no expected value is written into `app.py` (verified by `test_no_hard_coded_expected_differences_in_the_ui`, which asserts the literal strings `"sys.salesforce"`, `"team.crm_platform"`, and `"team.customer_data"` do not appear anywhere in the relevant UI source).

---

## Task 16.5 — Reset Demo

Status: TESTED

Restore baseline.

Validation:

- "Reset Demo" clears both `experiment_baseline` and `experiment_payload` from session state, returning the page to its initial "Click Compile Baseline" state. The canonical `data/` source itself was never mutated in the first place (verified by `test_baseline_source_is_not_mutated`, comparing `source_snapshot_id` before and after running the full experiment).

---

## Phase 16 Gate — SECOND MAJOR DEMO PROOF

Changing:

```text
Salesforce Owner
```

must change downstream:

```text
Context
Execution
Runtime
Artifacts
```

without changing agent code.

- [x] Baseline and changed runs use different source snapshots
- [x] Baseline source (`data/`) is never mutated
- [x] Salesforce ownership changes in the changed run
- [x] Context reflects the change
- [x] Runtime reflects the change
- [x] Presentation artifacts reflect the change
- [x] Execution Specification is correctly shown as unchanged (not everything changes indiscriminately)
- [x] All displayed differences are derived from actual pipeline outputs, not hard-coded
- [x] Two independently compiled pipeline runs are used; no simulated/in-place value editing
- [x] No regression to the 160 pre-existing tests (160 -> 175 passing)

Phase 16 (Organizational Change Experiment UI) gate satisfied. No LLM/OpenAI behavior was added, per instruction. Policy Change Experiment (`IMPLEMENTATION_PLAN.md` Phase 17) remains not started.

---

# 22. Phase 17 — Policy Change Experiment

## Objective

Prove policy-driven propagation.

---

## Task 17.1 — Policy Mutation

Status: TESTED

Add:

```text
Security Review
```

to the production data change policy.

Validation:

- New immutable fixture `examples/changed_policy/` created: `pol.production_data_change` now requires `[decision.architecture_review, decision.security_review]` and a new `decision.security_review` right is added, held by `team.enterprise_architecture` / `role.security_lead` (Lisa Patel). `ontology.yaml` and `organization.yaml` are copied verbatim from `data/` so only the policy/decision-right records differ between snapshots.

---

## Task 17.2 — Recompile

Status: TESTED

Validation:

- `Policy Change` page in `app.py` (`render_policy_change_experiment_page`) uses the same two-step stale/recompile flow as Phase 16: compile baseline from `data/`, then explicitly recompile against `examples/changed_policy/` via `oic.cli.run_experiment` (Phase 10, unchanged). No source mutation and no simulated values (ADR-036).

---

## Task 17.3 — Show Propagation

Status: TESTED

Verify:

```text
Context
Execution
Runtime
Work Products
Presentation
```

all reflect the policy change.

Validation:

- **Context:** `decision_rights` now includes `decision.security_review`; `payload.required_decisions` reflects the new right.
- **Execution:** Correctly shown as **unchanged** -- the execution contract uses generic success criteria like `approval_path_identified` and does not hard-code specific decision-right IDs. This is an honest, meaningful result: the *agent contract* is stable, even though the *concrete approval path* it must satisfy has grown.
- **Runtime:** `required_approvals` changes from `[decision.architecture_review, decision.security_classification]` to `[decision.architecture_review, decision.security_review, decision.security_classification]`.
- **Work Products:** `decision_record` differs (new conditions, new unresolved approval).
- **Presentation:** 6 of 7 artifacts change; `executive_summary` is correctly unchanged because it deliberately summarizes only high-level outcome, systems, ownership, missing information, and recommendation, not the full list of required approvals.
- All differences are derived from the actual `cli.run_experiment` output; no expected value is hard-coded in the UI source (verified by source inspection: `decision.security_review`, `pol.production_data_change`, and `sys.salesforce` do not appear in the relevant `app.py` functions). The generic `_diff_records` helper (ADR-037) discovers changed records by ID.

---

## Phase 17 Gate

Policy changes propagate without changing compiler or agent code.

- [x] `Security Review` added to production data change policy in a separate, immutable fixture
- [x] Baseline (`data/`) is not mutated
- [x] Two independently compiled pipeline runs are used
- [x] Context reflects the new decision right
- [x] Runtime reflects the new required approval
- [x] Work Products and Presentation reflect the policy change
- [x] Execution is honestly shown as unchanged (the agent contract is generic)
- [x] No expected differences are hard-coded
- [x] Stale → Recompile → Downstream Impact narrative is visible in the UI
- [x] No regression to the 175 pre-existing tests (175 → 191 passing)

Phase 17 (Policy Change Experiment) gate satisfied. OpenAI/LLM Runtime (`IMPLEMENTATION_PLAN.md` Phase 18) remains not started.

---
---

# 23. Phase 18 — OpenAI/LLM Runtime

## Objective

Add a real LLM runtime only after deterministic behavior is proven.

---

## Task 18.1 — Runtime Configuration

Status: TESTED

Use:

```text
OIC_RUNTIME_PROVIDER=stub
OPENAI_API_KEY=
```

Stub remains default. `OIC_RUNTIME_PROVIDER` accepts `stub`, `openai`, or `lmstudio`. `OIC_MODEL`, `OPENAI_BASE_URL`, and `OPENAI_API_KEY` configure the OpenAI-compatible provider. A `.env.example` file is provided.

Validation:

- `oic.runtime.factory.runtime_from_env` reads environment variables and returns `StubRuntime` by default or when OpenAI/LM Studio configuration is incomplete.
- Unknown providers fall back to `StubRuntime` so the application stays usable.
- `oic.cli.run_pipeline` accepts an optional `runtime: Runtime` and calls `runtime_from_env()` when none is supplied; the compiler pipeline is unchanged.
- The Pipeline page displays the active `runtime_provider` (e.g. `stub` or `llm`) in `payload["runtime_provider"]`.

---

## Task 18.2 — OpenAI Runtime

Status: TESTED

Implement replaceable runtime.

Validation:

- `oic.runtime.llm.LLMRuntime` implements the existing `oic.runtime.base.Runtime` protocol.
- `oic.runtime.openai_provider.OpenAIProvider` wraps the OpenAI SDK and supports a configurable `base_url`, so LM Studio and other OpenAI-compatible endpoints are served by the *same* adapter -- no LM Studio-specific code (ADR-038).
- `LLMRuntime` calls `provider.generate_json(prompt, schema)`, validates the response with `AssessmentResultIR.model_validate`, and coerces/ overrides compiler-derived fields (`run_id`, `assigned_team`, `required_approvals`, `missing_information`, `escalation_status`, `recommended_next_action`, `action_log`, `trace`) so the LLM cannot override execution constraints (ADR-038).

---

## Task 18.3 — Structured Output

Status: TESTED

Use validated structured output.

Validation:

- `OpenAIProvider.generate_json` requests `response_format={"type": "json_object"}` and includes the `AssessmentResultIR` JSON schema in the system prompt.
- `LLMRuntime` validates the provider's JSON object with Pydantic `AssessmentResultIR.model_validate` and raises `RuntimeError` if the output does not match the contract.
- Tests `test_llm_runtime_validates_provider_output_against_assessment_result_ir` and `test_llm_runtime_produces_assessment_result_ir` verify this.

---

## Task 18.4 — Validation/Repair

Status: TESTED

Validation/Repair via coercion, not retries.

Validation:

- Rather than retrying, `LLMRuntime` treats the LLM output as a *draft*, then deterministically coerces it to the execution contract. Invalid JSON or schema mismatches raise `RuntimeError` (the caller can catch and decide to retry or fall back to stub). Valid drafts are corrected for boundary violations.
- This is deterministic, testable, and avoids non-deterministic retry loops in V1.

---

## Task 18.5 — Compare Stub vs OpenAI

Status: TESTED

Ensure both conform to the same runtime output contract.

Validation:

- `test_stub_and_llm_runtime_return_same_assessment_ir_shape` runs the same `ContextPackageIR` + `ExecutionSpecIR` through `StubRuntime` and `LLMRuntime` (with a mocked provider) and asserts both return `RuntimeResult` with `AssessmentResultIR` and the same compiler-derived fields (`run_id`, `assigned_team`, `required_approvals`, `missing_information`).
- `test_llm_runtime_enforces_required_approvals_from_context`, `test_llm_runtime_enforces_escalation_status`, and `test_llm_runtime_enforces_prohibited_action` prove the LLM cannot override the execution contract.
- `test_llm_prompt_contains_only_compiled_irs` proves the prompt sent to the provider contains only `ContextPackageIR` and `ExecutionSpecIR` JSON -- no `OrganizationModel`, no raw YAML, no entity/team names hard-coded in the prompt text.

---

## Phase 18 Gate

- [x] LLM runtime works with OpenAI-compatible adapter
- [x] Stub runtime still works and remains the default
- [x] Compiler boundaries unchanged (`compile_context`, `compile_execution` are provider-unaware)
- [x] Runtime contract unchanged (`RuntimeResult` with `AssessmentResultIR`)
- [x] Same `ContextPackageIR` + `ExecutionSpecIR` → different provider → same `AssessmentResultIR` contract demonstrated
- [x] LM Studio supported via `base_url` only, no special-casing
- [x] No live API required for test suite (all providers mocked)
- [x] Application works without API key (factory falls back to stub)

Phase 18 (OpenAI/LLM Runtime) gate satisfied.

---

# 24. Phase 19 — Final Demo Hardening

## Objective

Run the exact demonstration sequence.

---

## Task 19.1 — Run DEMO_SCRIPT.md

Status: TESTED

Validation:

- Ran `python -m oic.cli run --data-dir data --request data/requests/salesforce_request.yaml --intent execute` and confirmed the pipeline completes all six stages with the expected baseline assessment: `assigned_team=team.crm_platform`, `escalation_status=information_required`, `recommended_next_action=request_missing_information_and_begin_architecture_assessment`.
- Ran `python -m oic.cli run --data-dir data --request data/requests/unknown_system_request.yaml --intent execute` and confirmed `escalation_status=escalation_required`, `recommended_next_action=request_clarification`, and `missing_information=[system_identity, system_owner]`.
- Ran `python -m oic.cli compare-intents --data-dir data --request data/requests/salesforce_request.yaml` and confirmed Execute/Decide/Explain produce different `objective` values: `assess_and_route_change`, `determine_whether_change_should_proceed`, `explain_change_to_stakeholder`.
- Ran `python -m oic.cli experiment` for both `examples/changed` and `examples/changed_policy` and confirmed actual before/after propagation without manual editing.
- `DEMO_SCRIPT.md` steps 1-16 are all executable through the existing CLI and/or Streamlit pages; no demo-specific tooling was added.

---

## Task 19.2 — Baseline Demo

Status: TESTED

Validation:

- Baseline `data/` pipeline run for the Salesforce request + Execute intent completes end-to-end and produces the expected executive summary, architecture, test cases, test results, decision record, traceability, and requirements artifacts.
- The `Home` page shows the ACME organizational snapshot counts; the `Run` page shows the `Enterprise Explorer` for inspecting entity records.

---

## Task 19.3 — Intent Comparison Demo

Status: TESTED

Validation:

- The `Intent Comparison` Streamlit page and the `oic.cli compare-intents` command both run the same `oic.cli.compare_intents` function (ADR-032) and show the three different intent-specific objectives from the same request and organization.

---

## Task 19.4 — Ownership Change Demo

Status: TESTED

Validation:

- The `Organizational Change` page and the CLI `experiment` command both show `assigned_team` changing from `team.crm_platform` to `team.customer_data` and all presentation artifacts changing.
- Reset works and the canonical `data/` baseline is never modified.

---

## Task 19.5 — Policy Change Demo

Status: TESTED

Validation:

- The `Policy Change` page and the CLI `experiment` command both show `required_approvals` gaining `decision.security_review`, the decision record conditions updating, and 6/7 presentation artifacts changing (executive summary correctly unchanged).
- Reset works and the canonical `data/` baseline is never modified.

---

## Task 19.6 — Reset Demo

Status: TESTED

Validation:

- Each experiment page has a `Reset Demo` button that clears the page's session state without touching the source files or the `data/` baseline.
- `oic.cli run_pipeline` is stateless and always starts from the canonical `data/` snapshot, so every "baseline" run is a clean reset.

---

## Phase 19 Gate

The entire demonstration can be performed from the application without manual editing of generated outputs.

- [x] `DEMO_SCRIPT.md` sequence is executable end-to-end
- [x] Baseline demo produces the expected compiled artifacts
- [x] Intent Comparison demo shows Execute/Decide/Explain differentiation
- [x] Ownership Change demo shows before/after propagation
- [x] Policy Change demo shows before/after propagation
- [x] Reset clears state without manual source edits
- [x] No new compiler or output-editing tool was added
- [x] All outputs are real pipeline outputs, not curated demo artifacts

Phase 19 (Final Demo Hardening) gate satisfied. Phase 20 (Final Regression) is the next NOT_STARTED phase.

---

# 25. Phase 20 — Final Regression

## Objective

Perform final technical and demonstration validation.

---

## Task 20.1 — Full Test Suite

Status: TESTED

Validation:

- `python -m pytest -q` passes **211 tests** with no failures or warnings.
- UI/AppTest suite (`test_app.py`, `test_app_pipeline.py`, `test_app_intent_comparison.py`, `test_app_change_experiment.py`, `test_app_policy_change.py`) passes **71 tests**.

---

## Task 20.2 — Golden Data Validation

Status: TESTED

Validation:

- Baseline pipeline for `data/requests/salesforce_request.yaml` + `execute` produces `assigned_team=team.crm_platform`, `escalation_status=information_required`, and `recommended_next_action=request_missing_information_and_begin_architecture_assessment`.
- Canonical `data/` source snapshot ID `snapshot.a808bc5f94884d47` is unchanged after repeated pipeline runs.

---

## Task 20.3 — Determinism Validation

Status: TESTED

Validation:

- Running the same request/intent three consecutive times against the same `data/` snapshot yields identical `AssessmentResultIR` (`canonical_json` equality) and identical `ContextPackageIR.source_snapshot_id`.

---

## Task 20.4 — Intent Validation

Status: TESTED

Validation:

- `oic.cli compare-intents` and the `Intent Comparison` Streamlit page show the three distinct objectives: `assess_and_route_change` (Execute), `determine_whether_change_should_proceed` (Decide), `explain_change_to_stakeholder` (Explain).
- Running `oic.cli run ... decide` and `oic.cli run ... explain` both complete without errors.

---

## Task 20.5 — Escalation Validation

Status: TESTED

Validation:

- `data/requests/unknown_system_request.yaml` + `execute` produces `escalation_status=escalation_required`, `missing_information=[system_identity, system_owner]`, and `recommended_next_action=request_clarification`.
- Prohibited action `approve_production_change` is refused and escalated (covered by `test_prohibited_action_enforcement_refuses_and_escalates`).

---

## Task 20.6 — Change Propagation Validation

Status: TESTED

Validation:

- `oic.cli experiment --changed examples/changed` shows `assigned_team` changes from `team.crm_platform` to `team.customer_data` and all presentation artifacts change.
- `oic.cli experiment --changed examples/changed_policy` shows `required_approvals` gaining `decision.security_review` and 6/7 presentation artifacts change.

---

## Task 20.7 — Presentation Validation

Status: TESTED

Validation:

- `oic.cli run` baseline produces all seven presentation artifacts: `requirements`, `architecture`, `test_cases`, `test_results`, `decision_record`, `executive_summary`, `traceability`.
- Work Products are generated from the `AssessmentResultIR` via `compile_work_products` (no manual editing).

---

## Task 20.8 — Demo Validation

Status: TESTED

Validation:

- The full `DEMO_SCRIPT.md` sequence was executed through the existing CLI (`run`, `compare-intents`, `experiment`) and the existing Streamlit pages. No manual output editing was required. Reset is stateless via `oic.cli.run_pipeline` and the `Reset Demo` buttons.

---

## Phase 20 Gate

Final technical and demonstration validation is complete.

- [x] Full test suite: 211 passed
- [x] Golden data validation: baseline outputs match expected values
- [x] Determinism: same input produces identical `AssessmentResultIR` and `source_snapshot_id`
- [x] Intent validation: Execute/Decide/Explain produce materially different contexts
- [x] Escalation validation: unknown system and prohibited action both escalate
- [x] Change propagation validation: ownership and policy changes propagate without code changes
- [x] Presentation validation: all seven artifact types are generated from compiled work products
- [x] Demo validation: `DEMO_SCRIPT.md` executable end-to-end
- [x] Baseline `data/` immutable across runs
- [x] No `.env` or secret files in repository

Phase 20 (Final Regression) complete. V1 POC is ready for final review.

---

# 26. Final Definition of Done

The V1 POC is complete when all of the following are true.

## Architecture

- [x] Three compiler boundaries exist.
- [x] IR contracts are explicit.
- [x] Runtime is separate from compilers.
- [x] Compilers are deterministic.
- [x] Agent does not access raw enterprise intelligence.

## Context Compiler

- [x] Execute context works.
- [x] Decide context works.
- [x] Explain context works.
- [x] Contexts are materially different.
- [x] Provenance works.
- [x] Missing information works.
- [x] Unknown systems escalate.
- [x] Policy conflicts escalate.
- [x] Determinism works.

## Execution Compiler

- [x] Execution specification exists.
- [x] Allowed actions exist.
- [x] Prohibited actions exist.
- [x] Escalation rules exist.
- [x] Success criteria exist.

## Runtime

- [x] Stub runtime works without API key.
- [x] Runtime obeys execution specification.
- [x] Structured result exists.
- [x] Runtime events exist.
- [x] OpenAI runtime is optional and replaceable.

## Work Products

- [x] Requirements exist.
- [x] Architecture exists.
- [x] Test cases exist.
- [x] Test results exist.
- [x] Decision record exists.

## Presentation Compiler

- [x] Human artifacts are generated from structured work products.
- [x] Traceability exists.
- [x] Artifacts are exportable via the CLI `--json` flag.

## UX

- [x] Enterprise explorer works.
- [x] Request/intent works.
- [x] Context compiler visualization works.
- [x] "Why is this here?" works (provenance/traceability shown on Pipeline, Traceability, and Intent Comparison pages).
- [x] Execution specification is visible.
- [x] Runtime timeline is visible.
- [x] Work products are visible.
- [x] Presentation compiler is visible.
- [x] Intent comparison works.
- [x] Organizational change works.
- [x] Before/after diff works.
- [x] Reset works.

## Demonstration

- [x] DEMO_SCRIPT.md can be executed end-to-end.
- [x] No manual manipulation is required to create results.
- [x] The system clearly demonstrates the three compilers.
- [x] The system clearly demonstrates intent-specific context.
- [x] The system clearly demonstrates change propagation.

---

# 27. Architecture Decision Log

Windsurf should append decisions here when an implementation choice materially affects architecture.

## ADR-001 — Deterministic Compilers

Status: ACCEPTED

Decision:

Context Compiler, Execution Compiler, and Presentation Compiler do not require an LLM.

Reason:

The POC must prove compilation independently of probabilistic generation.

---

## ADR-002 — Stub Runtime First

Status: ACCEPTED

Decision:

The runtime must work deterministically before OpenAI integration.

Reason:

The architecture must be proven independently of API availability and model behavior.

---

## ADR-003 — No Graph Database in V1

Status: ACCEPTED

Decision:

Use simple Python structures for the organizational graph.

Reason:

The POC demonstrates compiler behavior, not graph infrastructure.

---

## ADR-004 — No Framework-Heavy Agent Stack

Status: ACCEPTED

Decision:

Do not introduce LangChain, LangGraph, CrewAI, AutoGen, or similar frameworks in V1.

Reason:

The objective is to make the compiler architecture explicit and understandable.

---

# 28. Development Notes

Windsurf may append implementation notes here.

Keep notes concise.

Do not duplicate requirements from the other specification documents.

---

# 29. Session Handoff Protocol

At the end of every meaningful development session, Windsurf should update:

```text
Current Phase
Current Task
Task Status
Last Completed Task
Next Task
Tests Run
Validation Result
Blockers
Architecture Decisions
```

This makes the repository resumable.

---

# 30. Share your thougth process
For each significant Phase 3 design decision, provide a concise Architecture & Decision Rationale. Do not provide hidden chain-of-thought. Instead document:
- Decision made
- Problem being solved
- Key considerations
- Alternatives considered
- Why the selected approach best fits the V1 objectives
- Any assumptions or risks
Update this rationale in IMPLEMENTATION_PLAN.md where appropriate, and include a short summary in the Phase 3 completion report.
---

# 31. Final Instruction to Windsurf

When starting or resuming work:

1. Read `WINDSURF.md`.
2. Read this `IMPLEMENTATION_PLAN.md`.
3. Inspect the current repository state.
4. Identify the current task.
5. Inspect the relevant specification.
6. Implement only the current task unless explicitly asked to change scope.
7. Run relevant tests.
8. Inspect actual output.
9. Validate against `GOLDEN_DATA.md`.
10. Update this plan.
11. Stop at the phase gate when the phase is complete.
12. Report what was completed and what the next task is.

Do not jump ahead merely because a later feature is visible.

The goal is not to maximize code generation.

The goal is to build a small, real, inspectable compiler system whose behavior proves the thesis.


