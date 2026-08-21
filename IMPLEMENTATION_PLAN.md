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
Phase 0 — Analysis

Current Task:
0.1 — Read and reconcile project specifications

Status:
NOT_STARTED

Last Completed Task:
None

Blocked:
No

Next Task:
0.1

Last Validation:
None
```

Windsurf must update this section whenever development state changes materially.

---

# 5. Phase 0 — Analysis Before Coding

## Objective

Understand the complete project before writing implementation code.

---

## Task 0.1 — Read Project Specifications

Status: NOT_STARTED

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

Status: NOT_STARTED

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

Status: NOT_STARTED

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

Status: NOT_STARTED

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

- [ ] Specifications understood
- [ ] Architecture defined
- [ ] IR boundaries defined
- [ ] Module structure defined
- [ ] Test strategy defined
- [ ] Ambiguities identified
- [ ] Developer has reviewed any architectural decisions requiring approval

---

# 6. Phase 1 — Project Foundation

## Objective

Create the smallest working Python foundation.

---

## Task 1.1 — Initialize Python Project

Status: NOT_STARTED

Create:

```text
pyproject.toml
```

Configure:

- Python version
- dependencies
- pytest
- package structure

---

## Task 1.2 — Create Package Structure

Status: NOT_STARTED

Create:

```text
src/oic/
src/oic/compilers/
src/oic/runtime/
tests/
```

Add appropriate `__init__.py` files.

---

## Task 1.3 — Define Core Models

Status: NOT_STARTED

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

---

## Task 1.4 — Load Golden Data

Status: NOT_STARTED

Create/load:

```text
data/ontology.yaml
data/organization.yaml
data/policies.yaml
data/requests/
```

Use the canonical facts from `GOLDEN_DATA.md`.

---

## Task 1.5 — Validate Organizational Intelligence

Status: NOT_STARTED

Validate:

- unique IDs
- relationship targets
- owner references
- team references
- capability references
- policy targets
- decision-right holders

---

## Task 1.6 — Foundation Tests

Status: NOT_STARTED

Tests must prove:

- ACME loads
- all expected entities exist
- all relationships resolve
- policies resolve
- decision rights resolve
- golden request loads

---

## Phase 1 Gate

- [ ] Python project runs
- [ ] ACME loads
- [ ] All golden IDs resolve
- [ ] Request loads
- [ ] Foundation tests pass

---

# 7. Phase 2 — Request Normalization

## Objective

Convert the user request into a structured `RequestIR`.

---

## Task 2.1 — Request Loader

Status: NOT_STARTED

Load the golden request.

---

## Task 2.2 — Entity Resolution

Status: NOT_STARTED

Resolve:

```text
Salesforce
Analytics Platform
```

to canonical IDs.

---

## Task 2.3 — Change Classification

Status: NOT_STARTED

Resolve:

```text
production_data_pipeline
```

from the golden request.

---

## Task 2.4 — Unknown Entity Handling

Status: NOT_STARTED

For:

```text
XYZ Data Source
```

do not invent an entity.

Represent unresolved information explicitly.

---

## Phase 2 Gate

- [ ] Golden request resolves correctly
- [ ] Unknown system remains unresolved
- [ ] No invented organizational facts
- [ ] RequestIR tests pass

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

Status: NOT_STARTED

Resolve entities relevant to the request.

---

## Task 3.2 — Relationship Traversal

Status: NOT_STARTED

Traverse only approved organizational relationships.

---

## Task 3.3 — Owner Resolution

Status: NOT_STARTED

Resolve system/platform ownership.

---

## Task 3.4 — Capability Resolution

Status: NOT_STARTED

Identify relevant capabilities.

---

## Task 3.5 — Policy Resolution

Status: NOT_STARTED

Identify policies applicable to the request.

---

## Task 3.6 — Decision Rights

Status: NOT_STARTED

Identify decision authorities associated with applicable policies.

---

## Task 3.7 — Dependency Resolution

Status: NOT_STARTED

Identify relevant dependencies.

---

## Task 3.8 — Missing Information

Status: NOT_STARTED

Identify:

```text
expected_data_volume
refresh_frequency
security_classification
service_level_requirement
```

Do not infer values.

---

## Task 3.9 — Escalation

Status: NOT_STARTED

Implement:

- unknown owner
- unknown system
- policy conflict
- missing required information

---

## Phase 3 Gate

- [ ] Context Package generated
- [ ] Owners resolve
- [ ] Capabilities resolve
- [ ] Policies resolve
- [ ] Decision rights resolve
- [ ] Dependencies resolve
- [ ] Missing information identified
- [ ] Unknown systems escalate
- [ ] Policy conflicts escalate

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

Status: NOT_STARTED

Prioritize:

- owners
- actions
- dependencies
- requirements
- policies
- missing information
- escalation

---

## Task 4.2 — Decide Context

Status: NOT_STARTED

Prioritize:

- objective
- value
- risk
- effort
- decision authority
- approval conditions

---

## Task 4.3 — Explain Context

Status: NOT_STARTED

Prioritize:

- audience
- change
- benefits
- affected systems
- risks
- assumptions
- next steps

---

## Task 4.4 — Context Difference Test

Status: NOT_STARTED

Prove the three contexts are materially different.

Do not merely compare the `intent` field.

---

## Task 4.5 — Determinism Test

Status: NOT_STARTED

Same:

```text
source + request + intent
```

must produce canonically equivalent context.

---

## Phase 4 Gate — FIRST MAJOR PROOF

- [ ] Execute context passes
- [ ] Decide context passes
- [ ] Explain context passes
- [ ] Contexts are materially different
- [ ] Same input is deterministic
- [ ] Provenance exists

At this point the Context Compiler is considered functionally proven.

---

# 10. Phase 5 — Provenance and Traceability

## Objective

Make every important compiler decision explainable.

---

## Task 5.1 — Trace Model

Status: NOT_STARTED

Define provenance structure.

---

## Task 5.2 — Source-to-Context Trace

Status: NOT_STARTED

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

---

## Task 5.3 — Context-to-Execution Trace

Status: NOT_STARTED

Show why an execution rule exists.

---

## Task 5.4 — End-to-End Trace

Status: NOT_STARTED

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

---

## Phase 5 Gate

- [ ] Context provenance works
- [ ] Execution provenance works
- [ ] End-to-end trace works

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

---

## Task 6.1 — Agent Role

Status: NOT_STARTED

---

## Task 6.2 — Objective

Status: NOT_STARTED

---

## Task 6.3 — Required Inputs

Status: NOT_STARTED

---

## Task 6.4 — Allowed Actions

Status: NOT_STARTED

---

## Task 6.5 — Prohibited Actions

Status: NOT_STARTED

Example:

```text
approve_production_change
```

must be prohibited.

---

## Task 6.6 — Escalation Rules

Status: NOT_STARTED

---

## Task 6.7 — Success Criteria

Status: NOT_STARTED

---

## Task 6.8 — Execution Compiler Tests

Status: NOT_STARTED

---

## Phase 6 Gate

- [ ] ExecutionSpecIR produced
- [ ] Allowed actions explicit
- [ ] Prohibited actions explicit
- [ ] Escalation rules explicit
- [ ] Success criteria explicit
- [ ] Execution Compiler has no direct raw-enterprise dependency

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

Status: NOT_STARTED

Define replaceable runtime interface.

---

## Task 7.2 — Stub Runtime

Status: NOT_STARTED

Implement deterministic behavior.

---

## Task 7.3 — Action Enforcement

Status: NOT_STARTED

Runtime must honor allowed/prohibited actions.

---

## Task 7.4 — Escalation Enforcement

Status: NOT_STARTED

Runtime must escalate when required.

---

## Task 7.5 — Runtime Events

Status: NOT_STARTED

Produce structured execution events.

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

---

# 13. Phase 8 — Structured Work Products

## Objective

Turn runtime results into reusable structured work products.

---

## Task 8.1 — Requirements Work Product

Status: NOT_STARTED

---

## Task 8.2 — Architecture Work Product

Status: NOT_STARTED

---

## Task 8.3 — Test Case Work Product

Status: NOT_STARTED

---

## Task 8.4 — Test Result Work Product

Status: NOT_STARTED

---

## Task 8.5 — Decision Record

Status: NOT_STARTED

---

## Task 8.6 — Work Product Traceability

Status: NOT_STARTED

Each work product should preserve upstream references.

---

## Phase 8 Gate

- [ ] Work products generated
- [ ] Structured representation exists
- [ ] Upstream traceability exists
- [ ] No presentation formatting required yet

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

Status: NOT_STARTED

---

## Task 9.2 — Architecture Artifact

Status: NOT_STARTED

---

## Task 9.3 — Test Cases Artifact

Status: NOT_STARTED

---

## Task 9.4 — Test Results Artifact

Status: NOT_STARTED

---

## Task 9.5 — Decision Record Artifact

Status: NOT_STARTED

---

## Task 9.6 — Executive Summary

Status: NOT_STARTED

---

## Task 9.7 — Traceability Artifact

Status: NOT_STARTED

---

## Phase 9 Gate — THIRD COMPILER PROOF

- [ ] Presentation Compiler works
- [ ] Artifacts are generated from structured work products
- [ ] Artifacts preserve facts
- [ ] Traceability works
- [ ] Presentation Compiler does not access raw enterprise data

---

# 15. Phase 10 — CLI

## Objective

Make the complete system usable without the UI.

---

## Task 10.1 — Single Run

Status: NOT_STARTED

Support equivalent of:

```bash
python -m oic.cli run \
  --request examples/salesforce_request.yaml \
  --intent execute
```

---

## Task 10.2 — Compare Intents

Status: NOT_STARTED

---

## Task 10.3 — Change Experiment

Status: NOT_STARTED

---

## Phase 10 Gate

- [ ] Complete baseline pipeline works from CLI
- [ ] Intent comparison works from CLI
- [ ] Change experiment works from CLI

---

# 16. Phase 11 — Streamlit Foundation

## Objective

Create the visual demonstration layer only after the underlying pipeline works.

---

## Task 11.1 — Application Shell

Status: NOT_STARTED

---

## Task 11.2 — Persistent Pipeline Navigation

Status: NOT_STARTED

Show:

```text
Enterprise → Context → Execution → Runtime → Presentation
```

---

## Task 11.3 — Enterprise Explorer

Status: NOT_STARTED

---

## Task 11.4 — Request + Intent

Status: NOT_STARTED

---

## Phase 11 Gate

- [ ] Application starts
- [ ] Enterprise visible
- [ ] Request selectable
- [ ] Intent selectable
- [ ] Pipeline visible

---

# 17. Phase 12 — Context Compiler UX

## Objective

Make context compilation observable.

---

## Task 12.1 — Three-Column Compiler View

Status: NOT_STARTED

```text
Source | Compilation | Context
```

---

## Task 12.2 — Context Summary

Status: NOT_STARTED

---

## Task 12.3 — Structured Context View

Status: NOT_STARTED

---

## Task 12.4 — JSON Inspector

Status: NOT_STARTED

---

## Task 12.5 — Provenance Inspector

Status: NOT_STARTED

---

## Task 12.6 — "Why Is This Here?"

Status: NOT_STARTED

---

## Phase 12 Gate

A presenter can explain why an important context item exists without reading source code.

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

---

## Task 15.1 — Run Three Intents

Status: NOT_STARTED

---

## Task 15.2 — Side-by-Side View

Status: NOT_STARTED

Show:

```text
Execute | Decide | Explain
```

---

## Task 15.3 — Context Diff

Status: NOT_STARTED

---

## Task 15.4 — Intent-Specific Provenance

Status: NOT_STARTED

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

---

# 21. Phase 16 — Organizational Change Experiment

## Objective

Prove that organizational intelligence drives downstream behavior.

---

## Task 16.1 — Editable Demonstration Fact

Status: NOT_STARTED

Allow Salesforce owner mutation.

---

## Task 16.2 — Stale State

Status: NOT_STARTED

After source change:

```text
Context = STALE
Execution = STALE
Runtime = STALE
Artifacts = STALE
```

---

## Task 16.3 — Recompile

Status: NOT_STARTED

---

## Task 16.4 — Before/After Diff

Status: NOT_STARTED

Show actual differences.

---

## Task 16.5 — Reset Demo

Status: NOT_STARTED

Restore baseline.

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

---

# 22. Phase 17 — Policy Change Experiment

## Objective

Prove policy-driven propagation.

---

## Task 17.1 — Policy Mutation

Status: NOT_STARTED

Add:

```text
Security Review
```

to the production data change policy.

---

## Task 17.2 — Recompile

Status: NOT_STARTED

---

## Task 17.3 — Show Propagation

Status: NOT_STARTED

Verify:

```text
Context
Execution
Runtime
Work Products
Presentation
```

all reflect the policy change.

---

## Phase 17 Gate

Policy changes propagate without changing compiler or agent code.

---

# 23. Phase 18 — OpenAI Runtime

## Objective

Add a real LLM runtime only after deterministic behavior is proven.

---

## Task 18.1 — Runtime Configuration

Status: NOT_STARTED

Use:

```text
OIC_RUNTIME_MODE=stub
OPENAI_API_KEY=
```

Stub remains default.

---

## Task 18.2 — OpenAI Runtime

Status: NOT_STARTED

Implement replaceable runtime.

---

## Task 18.3 — Structured Output

Status: NOT_STARTED

Use validated structured output.

---

## Task 18.4 — Validation/Repair

Status: NOT_STARTED

One retry/repair for invalid structured output.

---

## Task 18.5 — Compare Stub vs OpenAI

Status: NOT_STARTED

Ensure both conform to the same runtime output contract.

---

## Phase 18 Gate

- [ ] OpenAI runtime works
- [ ] Stub runtime still works
- [ ] Compiler boundaries unchanged
- [ ] Runtime contract unchanged

---

# 24. Phase 19 — Final Demo Hardening

## Objective

Run the exact demonstration sequence.

---

## Task 19.1 — Run DEMO_SCRIPT.md

Status: NOT_STARTED

---

## Task 19.2 — Baseline Demo

Status: NOT_STARTED

---

## Task 19.3 — Intent Comparison Demo

Status: NOT_STARTED

---

## Task 19.4 — Ownership Change Demo

Status: NOT_STARTED

---

## Task 19.5 — Policy Change Demo

Status: NOT_STARTED

---

## Task 19.6 — Reset Demo

Status: NOT_STARTED

---

## Phase 19 Gate

The entire demonstration can be performed from the application without manual editing of generated outputs.

---

# 25. Phase 20 — Final Regression

## Objective

Perform final technical and demonstration validation.

---

## Task 20.1 — Full Test Suite

Status: NOT_STARTED

---

## Task 20.2 — Golden Data Validation

Status: NOT_STARTED

---

## Task 20.3 — Determinism Validation

Status: NOT_STARTED

---

## Task 20.4 — Intent Validation

Status: NOT_STARTED

---

## Task 20.5 — Escalation Validation

Status: NOT_STARTED

---

## Task 20.6 — Change Propagation Validation

Status: NOT_STARTED

---

## Task 20.7 — Presentation Validation

Status: NOT_STARTED

---

## Task 20.8 — Demo Validation

Status: NOT_STARTED

---

# 26. Final Definition of Done

The V1 POC is complete when all of the following are true.

## Architecture

- [ ] Three compiler boundaries exist.
- [ ] IR contracts are explicit.
- [ ] Runtime is separate from compilers.
- [ ] Compilers are deterministic.
- [ ] Agent does not access raw enterprise intelligence.

## Context Compiler

- [ ] Execute context works.
- [ ] Decide context works.
- [ ] Explain context works.
- [ ] Contexts are materially different.
- [ ] Provenance works.
- [ ] Missing information works.
- [ ] Unknown systems escalate.
- [ ] Policy conflicts escalate.
- [ ] Determinism works.

## Execution Compiler

- [ ] Execution specification exists.
- [ ] Allowed actions exist.
- [ ] Prohibited actions exist.
- [ ] Escalation rules exist.
- [ ] Success criteria exist.

## Runtime

- [ ] Stub runtime works without API key.
- [ ] Runtime obeys execution specification.
- [ ] Structured result exists.
- [ ] Runtime events exist.
- [ ] OpenAI runtime is optional and replaceable.

## Work Products

- [ ] Requirements exist.
- [ ] Architecture exists.
- [ ] Test cases exist.
- [ ] Test results exist.
- [ ] Decision record exists.

## Presentation Compiler

- [ ] Human artifacts are generated from structured work products.
- [ ] Traceability exists.
- [ ] Artifacts are exportable.

## UX

- [ ] Enterprise explorer works.
- [ ] Request/intent works.
- [ ] Context compiler visualization works.
- [ ] "Why is this here?" works.
- [ ] Execution specification is visible.
- [ ] Runtime timeline is visible.
- [ ] Work products are visible.
- [ ] Presentation compiler is visible.
- [ ] Intent comparison works.
- [ ] Organizational change works.
- [ ] Before/after diff works.
- [ ] Reset works.

## Demonstration

- [ ] DEMO_SCRIPT.md can be executed end-to-end.
- [ ] No manual manipulation is required to create results.
- [ ] The system clearly demonstrates the three compilers.
- [ ] The system clearly demonstrates intent-specific context.
- [ ] The system clearly demonstrates change propagation.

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

# 30. Final Instruction to Windsurf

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
