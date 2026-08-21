# WINDSURF.md — Organizational Intelligence Compiler V1

**Purpose:** Instructions for Windsurf/Coding Agent to develop the Organizational Intelligence Compiler V1 POC.

This file is the operating instruction for development. The four companion Markdown files define the product requirements, canonical data, demonstration narrative, and UX.

---

# 1. Source Documents

The repository contains four authoritative project documents.

```text
V1_SPECIFICATION.md
GOLDEN_DATA.md
DEMO_SCRIPT.md
UX_AND_DEMO_EXPERIENCE.md
```

Use them in this order:

1. `V1_SPECIFICATION.md` — primary technical/product specification
2. `GOLDEN_DATA.md` — canonical data and expected semantic behavior
3. `UX_AND_DEMO_EXPERIENCE.md` — UI and interaction requirements
4. `DEMO_SCRIPT.md` — final demonstration sequence

If these documents appear to conflict:

1. Preserve the architectural invariants in `V1_SPECIFICATION.md`.
2. Prefer explicit requirements over inferred implementation choices.
3. Do not silently invent requirements.
4. Surface the conflict before implementing it.

---

# 2. Where the Documents Belong

All four files belong in the repository root:

```text
organizational-intelligence-compiler/
│
├── WINDSURF.md
├── V1_SPECIFICATION.md
├── GOLDEN_DATA.md
├── DEMO_SCRIPT.md
├── UX_AND_DEMO_EXPERIENCE.md
│
├── README.md
├── pyproject.toml
├── .env.example
├── .gitignore
│
├── data/
├── src/
├── tests/
├── templates/
├── examples/
└── runs/
```

Do not move these documents into source directories.

They are project-level development context.

---

# 3. Recommended Repository Structure

Use this as the target structure:

```text
organizational-intelligence-compiler/

├── WINDSURF.md
├── V1_SPECIFICATION.md
├── GOLDEN_DATA.md
├── DEMO_SCRIPT.md
├── UX_AND_DEMO_EXPERIENCE.md
├── README.md
├── pyproject.toml
├── .env.example
├── .gitignore
│
├── data/
│   ├── ontology.yaml
│   ├── organization.yaml
│   ├── policies.yaml
│   └── requests/
│       ├── salesforce_request.yaml
│       └── unknown_system_request.yaml
│
├── src/
│   └── oic/
│       ├── __init__.py
│       ├── models.py
│       ├── loader.py
│       ├── graph.py
│       ├── request_normalizer.py
│       ├── tracing.py
│       ├── artifacts.py
│       ├── cli.py
│       │
│       ├── compilers/
│       │   ├── __init__.py
│       │   ├── context.py
│       │   ├── execution.py
│       │   └── presentation.py
│       │
│       └── runtime/
│           ├── __init__.py
│           ├── agent.py
│           └── stub.py
│
├── templates/
│   ├── context_comparison.md
│   ├── execution_plan.md
│   ├── requirements.md
│   ├── architecture.md
│   ├── test_cases.md
│   ├── test_results.md
│   ├── decision_record.md
│   └── executive_summary.md
│
├── tests/
│   ├── test_models.py
│   ├── test_loader.py
│   ├── test_context_compiler.py
│   ├── test_intent_contexts.py
│   ├── test_execution_compiler.py
│   ├── test_runtime.py
│   ├── test_presentation.py
│   └── test_change_propagation.py
│
├── examples/
│   ├── baseline/
│   └── changed/
│
├── runs/
│
└── app.py
```

`runs/` contains generated runtime output and must be gitignored.

---

# 4. Core Architectural Thesis

The prototype demonstrates:

```text
Organizational Intelligence
        ↓
Context Compiler
        ↓
Context Package
        ↓
Execution Compiler
        ↓
Execution Specification
        ↓
Agent / Runtime
        ↓
Structured Work Products
        ↓
Presentation Compiler
        ↓
Human Artifacts
```

The central proof is:

```text
Same Enterprise
+
Same Request
+
Different Intent
        ↓
Different Context Packages
```

The second proof is:

```text
Change Organizational Intelligence
        ↓
Recompile
        ↓
Context Changes
        ↓
Execution Changes
        ↓
Runtime Result Changes
        ↓
Artifacts Change
```

The agent source code must not change during this experiment.

---

# 5. Architectural Invariants

These are non-negotiable.

## Invariant 1

The Context Compiler never calls an LLM.

## Invariant 2

The Execution Compiler never calls an LLM.

## Invariant 3

The Execution Compiler receives the Context Package. It does not directly access raw organizational intelligence.

## Invariant 4

The Agent Runtime does not access raw organizational intelligence.

It receives the Context Package and Execution Specification.

## Invariant 5

The Presentation Compiler does not reinterpret raw organizational intelligence.

It consumes structured work products and approved intermediate representations.

## Invariant 6

The Presentation Compiler does not modify source facts or runtime results.

## Invariant 7

Important context items must have provenance.

## Invariant 8

Same source + same request + same intent must produce canonically equivalent Context Package output.

## Invariant 9

Different intent must produce materially different contexts when the information requirements differ.

## Invariant 10

Changing organizational intelligence must propagate downstream without changing agent code.

---

# 6. Development Philosophy

Build the smallest real system that proves the thesis.

Do not build a general-purpose AI platform.

Prefer:

```text
Python functions
Pydantic models
YAML
Deterministic logic
Simple templates
Streamlit
pytest
```

over introducing frameworks.

Do not introduce the following unless explicitly approved:

- Neo4j
- PostgreSQL
- Vector databases
- RAG
- LangChain
- LangGraph
- CrewAI
- AutoGen
- MCP
- Multi-agent orchestration
- Kubernetes
- Cloud services
- Authentication
- External ticketing
- External workflow systems
- Real email/message delivery

---

# 7. Development Order

Do not build the entire application in one pass.

Work in phases.

## Phase 0 — Analyze Before Coding

Before writing application code:

1. Read all four project documents.
2. Inspect the repository.
3. Identify ambiguities.
4. Propose the domain model.
5. Propose the module structure.
6. Identify assumptions.
7. Identify any requirement conflicts.

Do not make broad implementation changes until this analysis is complete.

---

# 8. Phase 1 — Foundation

Implement only:

- Python project setup
- `pyproject.toml`
- Pydantic models
- YAML loader
- ontology validation
- organization loader
- policy loader
- stable IDs
- RequestIR
- basic CLI
- synthetic ACME data

At the end of Phase 1:

```bash
pytest
```

must pass.

No LLM.

No Streamlit complexity yet.

---

# 9. Phase 2 — Context Compiler

Implement the Context Compiler independently.

Required processing:

```text
Resolve entities
      ↓
Traverse approved relationships
      ↓
Identify capabilities
      ↓
Identify owners
      ↓
Identify policies
      ↓
Identify decision rights
      ↓
Identify dependencies
      ↓
Detect missing information
      ↓
Detect conflicts
      ↓
Shape for intent
      ↓
Generate provenance
      ↓
ContextPackageIR
```

Implement:

- Execute context
- Decide context
- Explain context
- provenance
- uncertainty
- escalation
- deterministic canonical serialization

The Context Compiler must not use an LLM.

---

# 10. Phase 2 Acceptance Gate

Do not proceed until these work:

### Same source + Execute

Produces Execute Context.

### Same source + Decide

Produces materially different Decide Context.

### Same source + Explain

Produces materially different Explain Context.

### Unknown system

Produces escalation.

### Policy conflict

Produces escalation.

### Provenance

Important context items trace to source data.

### Determinism

Repeated compilation produces canonically equivalent output.

---

# 11. Phase 3 — Execution Compiler

Implement:

```text
ContextPackageIR
       ↓
Execution Compiler
       ↓
ExecutionSpecIR
```

The execution specification must contain:

- role
- objective
- instructions
- required inputs
- allowed actions
- prohibited actions
- escalation rules
- success criteria
- output schema
- trace

No LLM.

---

# 12. Phase 4 — Stub Runtime

Implement a deterministic runtime first.

It must work without an API key.

The stub runtime receives:

```text
ContextPackageIR
+
ExecutionSpecIR
```

It must not read:

```text
ontology.yaml
organization.yaml
policies.yaml
```

directly.

Generate:

- AssessmentResultIR
- simulated action events
- WorkProductIR

The runtime must respect:

- allowed actions
- prohibited actions
- escalation rules
- missing information

---

# 13. Phase 5 — Presentation Compiler

Implement the Presentation Compiler using deterministic templates.

Required outputs:

- Requirements
- Architecture / Impact Assessment
- Test Cases
- Test Results
- Decision Record
- Executive Summary
- Context Comparison
- Traceability

The Presentation Compiler should consume structured IRs.

It should not become an additional reasoning engine.

---

# 14. Phase 6 — Streamlit UX

Implement the UX described in:

`UX_AND_DEMO_EXPERIENCE.md`

The primary experience must be a visible compilation pipeline.

The user should see:

```text
Enterprise
    ↓
Request
    ↓
Intent
    ↓
Context
    ↓
Execution
    ↓
Runtime
    ↓
Work Products
    ↓
Presentation
```

Required UI capabilities:

- Enterprise explorer
- Request entry
- Intent selector
- Context compiler visualization
- Context inspector
- JSON/IR inspector
- Provenance
- "Why is this here?"
- Execution specification viewer
- Runtime timeline
- Work product viewer
- Presentation compiler
- Artifact viewer
- Intent comparison
- Uncertainty/escalation
- Organizational change experiment
- Before/after diff
- Reset Demo

---

# 15. UX Rule

The UI must not bypass the architecture.

Prohibited:

```text
UI → Raw enterprise data → LLM
```

Required:

```text
UI
 ↓
RequestIR
 ↓
Context Compiler
 ↓
ContextPackageIR
 ↓
Execution Compiler
 ↓
ExecutionSpecIR
 ↓
Runtime
 ↓
WorkProductIR
 ↓
Presentation Compiler
 ↓
Artifacts
```

The UI is a controller/observer of the pipeline.

It is not a substitute for the pipeline.

---

# 16. Phase 7 — OpenAI Runtime

Only after the deterministic system is complete and tested:

Implement the OpenAI runtime.

Requirements:

- OpenAI Python SDK
- environment-based API key
- structured JSON output
- Pydantic validation
- one repair/retry if invalid
- visible failure if still invalid

The LLM should be replaceable by the stub runtime.

The architecture must not depend on the LLM for compiler correctness.

---

# 17. Golden Data Rules

`GOLDEN_DATA.md` is the canonical semantic test oracle.

Do not invent a different ACME organization.

Use its:

- stable IDs
- teams
- people
- systems
- capabilities
- policies
- decision rights
- relationships
- request
- expected semantic outputs
- change propagation cases

When implementation choices are ambiguous, preserve the semantic facts in `GOLDEN_DATA.md`.

---

# 18. Golden Scenario

The primary request is:

> ACME wants to add Salesforce data to its existing analytics platform. It needs an impact assessment and an estimate.

Baseline:

```text
Salesforce
    owned_by
CRM Platform Team
```

Analytics:

```text
Analytics Platform
    owned_by
Data Engineering Team
```

The request is deliberately incomplete.

The system must identify missing information such as:

- expected data volume
- refresh frequency
- security classification
- service level requirement

Do not invent these values.

---

# 19. Intent Demonstration

The same enterprise and request must produce:

## Execute

Focus on:

- owners
- actions
- dependencies
- requirements
- policies
- missing information
- escalation

## Decide

Focus on:

- objective
- value
- risk
- effort/cost
- decision authority
- approval conditions

## Explain

Focus on:

- audience
- change
- benefits
- affected systems
- risks
- assumptions
- next steps

These contexts must be materially different.

Do not implement them as the same object with only an `intent` label changed.

---

# 20. Change Propagation Demonstration

Baseline:

```text
Salesforce owner = CRM Platform Team
```

Change:

```text
Salesforce owner = Customer Data Team
```

Do not change code.

Run the same request and intent.

Expected:

```text
Source changed
    ↓
Context changed
    ↓
Execution Specification changed
    ↓
Runtime result changed
    ↓
Work Products changed
    ↓
Presentation changed
```

This must be implemented as an actual pipeline transformation.

Do not hard-code a fake diff.

---

# 21. Policy Propagation

Also support a policy change:

Baseline:

```text
Production data change
    requires
Architecture Review
```

Changed:

```text
Production data change
    requires
Architecture Review
+
Security Review
```

Recompile.

The additional requirement must propagate through the pipeline.

---

# 22. Testing Requirements

Every phase must include tests.

Do not postpone testing until the end.

Required test areas:

```text
Models
YAML loading
Entity resolution
Relationship traversal
Policy evaluation
Decision rights
Context compilation
Intent differentiation
Provenance
Escalation
Execution compilation
Runtime
Presentation
Change propagation
```

Tests should assert semantic behavior, not just that functions execute.

---

# 23. Deterministic Testing

Compiler tests must not depend on an LLM.

Avoid:

```text
assert generated_text == exact_llm_sentence
```

Prefer:

```text
assert owner == "team.crm_platform"
assert "pol.production_data_change" in applicable_policies
assert "expected_data_volume" in missing_information
```

For serialized outputs, use canonical JSON ordering/normalization.

---

# 24. Security and Configuration

Use:

```text
.env
```

for secrets.

Never commit `.env`.

Provide:

```text
.env.example
```

Example:

```text
OIC_RUNTIME_MODE=stub
OPENAI_API_KEY=
```

Stub mode must remain the default.

---

# 25. Git Discipline

Use Git throughout development.

Recommended commits:

```text
chore: initialize project
feat: add organizational intelligence models
feat: add context compiler
test: add intent context tests
feat: add execution compiler
feat: add stub runtime
feat: add presentation compiler
feat: add streamlit demo
feat: add intent comparison
feat: add change propagation experiment
feat: add openai runtime
```

Avoid giant commits containing the entire application.

Each phase should be independently reviewable.

---

# 26. Development Loop

For every phase use this loop:

```text
Read requirements
      ↓
Plan
      ↓
Implement smallest increment
      ↓
Run tests
      ↓
Inspect actual output
      ↓
Compare with GOLDEN_DATA.md
      ↓
Fix
      ↓
Commit
      ↓
Move to next increment
```

Do not skip the inspection step.

---

# 27. When Requirements Are Ambiguous

Do not silently choose a complex solution.

First ask:

1. Is the ambiguity architectural?
2. Does it affect an IR?
3. Does it affect compiler boundaries?
4. Does it affect the demonstration?
5. Does it affect the golden data?

If yes, stop and surface the decision.

For minor implementation choices, choose the simplest solution consistent with the specification and document the decision.

---

# 28. Avoid Overengineering

If a requirement can be implemented with:

```python
def compile_context(...):
    ...
```

do not create a framework.

If YAML is sufficient, do not introduce a database.

If a dictionary/list is sufficient, do not introduce a graph database.

If a deterministic template is sufficient, do not use an LLM.

If Streamlit is sufficient, do not create a frontend/backend microservice architecture.

The goal is to demonstrate the compiler model, not infrastructure complexity.

---

# 29. Required CLI Capabilities

Support equivalents of:

```bash
python -m oic.cli run \
  --request examples/salesforce_request.yaml \
  --intent execute
```

```bash
python -m oic.cli compare-intents \
  --request examples/salesforce_request.yaml
```

```bash
python -m oic.cli experiment \
  --baseline examples/baseline \
  --changed examples/changed
```

Exact syntax can be adjusted if the same capabilities remain available.

---

# 30. Required Streamlit Capabilities

The application must allow a user to:

1. Inspect ACME.
2. Enter/select the request.
3. Select Execute, Decide, or Explain.
4. Compile context.
5. Inspect compiled context.
6. Inspect provenance.
7. Compile execution.
8. Inspect execution specification.
9. Execute the runtime.
10. Inspect results.
11. Inspect work products.
12. Compile presentation artifacts.
13. Compare intents.
14. Change organizational intelligence.
15. Recompile.
16. Inspect before/after differences.
17. Reset the demonstration.

---

# 31. Demo-First Validation

Before declaring the application complete, execute the complete `DEMO_SCRIPT.md`.

The demo must work without manually editing JSON or generated artifacts.

The presenter should be able to demonstrate:

```text
Enterprise
→ Execute
→ Context
→ Execution
→ Runtime
→ Work Products
→ Presentation
→ Compare Intents
→ Change Organization
→ Recompile
→ Diff
```

---

# 32. Definition of Done

The POC is done when:

### Architecture

- Three compiler boundaries are implemented.
- Runtime is separate from compilers.
- IRs are explicit.
- Compiler boundaries are respected.

### Context

- Execute/Decide/Explain produce materially different contexts.
- Provenance works.
- Missing information works.
- Escalation works.
- No raw enterprise data is passed directly to the agent.

### Execution

- Execution specification is explicit.
- Allowed/prohibited actions are enforced.
- Stub runtime works without an API key.
- OpenAI runtime can be added without changing compiler contracts.

### Presentation

- Structured work products exist.
- Human artifacts are compiled from structured representations.
- Traceability is visible.

### UX

- The pipeline is visible.
- Intent comparison is visible.
- "Why is this here?" works.
- Change propagation is visible.
- Before/after diff is visible.
- Demo can be completed entirely through the application.

### Reproducibility

A new developer can:

```text
clone
↓
install
↓
run tests
↓
run stub demo
↓
launch Streamlit
↓
reproduce intent comparison
↓
reproduce change propagation
```

---

# 33. Final Development Instruction

Do not optimize for the amount of code produced.

Optimize for the clarity of the proof.

The finished POC must make this statement observable:

> **Enterprise Intelligence is the source. Context is compiled for intent. Execution is compiled from context. Agents are runtimes. Human artifacts are presentation targets. When organizational intelligence changes, the system can recompile rather than requiring the agent to be rewritten.**

If a proposed implementation makes that statement harder to see, simplify it.
