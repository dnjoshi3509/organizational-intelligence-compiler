# Organizational Intelligence Compiler — V1 Specification

**Version:** 1.0  
**Status:** Development Starting Point  
**Purpose:** Local, runnable prototype demonstrating Organizational Intelligence → Context Compilation → Execution Compilation → Agent Runtime → Structured Work Products → Presentation Compilation.

---

# 1. Purpose

Build a small, runnable local prototype that demonstrates the following thesis:

> **Enterprise knowledge is not the same thing as task context. A Context Compiler deterministically compiles an intent-specific, traceable projection of organizational intelligence. An Execution Compiler transforms that context into an executable specification. A runtime executes that specification. A Presentation Compiler transforms structured results into human-consumable artifacts.**

The prototype must make every transformation visible, repeatable, testable, and easy to change.

The complete pipeline is:

```text
                 ORGANIZATIONAL INTELLIGENCE
                           │
                           ▼
                  ┌─────────────────┐
                  │ Context Compiler│
                  └────────┬────────┘
                           │
                    Context Package
                           │
                           ▼
                 ┌───────────────────┐
                 │ Execution Compiler│
                 └────────┬──────────┘
                          │
                  Execution Specification
                          │
                          ▼
                 ┌──────────────────┐
                 │ Execution Runtime│
                 │  Agent / System  │
                 └────────┬─────────┘
                          │
                  Structured Work Products
                          │
                          ▼
                ┌────────────────────┐
                │ Presentation       │
                │ Compiler            │
                └──────────┬─────────┘
                           │
                           ▼
                   Human Artifacts
```

The objective is **not** to build a general-purpose agent platform.

The objective is to prove that:

1. Organizational intelligence can be represented explicitly.
2. Context can be compiled from that intelligence.
3. Context is dependent on intent.
4. An execution specification can be compiled from context.
5. An agent can execute within that specification.
6. Structured work products can be generated.
7. A presentation compiler can turn those work products into useful human artifacts.
8. Changing organizational intelligence changes downstream behavior without changing agent code.

---

# 2. Core Demonstration

The prototype will use one deliberately small synthetic enterprise called **ACME**.

The primary business request is:

> **ACME wants to add Salesforce data to its existing analytics platform. It needs an impact assessment and an estimate.**

The same enterprise intelligence and the same request will be evaluated using three different intents.

## 2.1 Intent: Execute

Question:

> **What needs to happen to execute this change?**

Consumer:

**Delivery / Execution Agent**

Context should emphasize:

- Systems
- Capabilities
- Owners
- Dependencies
- Requirements
- Policies
- Decision rights
- Required actions
- Missing information
- Escalation conditions

Expected outcome:

> A bounded execution/routing plan and assessment.

---

## 2.2 Intent: Decide

Question:

> **Should this change be approved?**

Consumer:

**Executive / Approver**

Context should emphasize:

- Business objective
- Expected value
- Risk
- Effort/cost
- Decision authority
- Approval conditions
- Commercial implications
- Dependencies
- Recommendation

Expected outcome:

> A decision recommendation with rationale and approval conditions.

---

## 2.3 Intent: Explain

Question:

> **How should this change be explained to a client or account stakeholder?**

Consumer:

**Client / Account Team**

Context should emphasize:

- What is changing
- Why it matters
- Systems affected
- Expected benefits
- Risks
- Assumptions
- Next steps
- Status

Expected outcome:

> A clear human-oriented explanation of the change.

---

# 3. Central Context Compiler Demonstration

The central experiment is:

```text
Same Enterprise
      +
Same Request
      +
Different Intent
      ↓
Context Compiler
      ↓
Different Context Packages
```

The Context Compiler must demonstrate that it does **not** simply retrieve or filter the enterprise knowledge graph.

It creates a **purpose-specific semantic view** of the enterprise.

For example:

```text
Enterprise Intelligence
        │
        ├────────────── Execute
        │                    ↓
        │             Delivery Context
        │
        ├────────────── Decide
        │                    ↓
        │             Decision Context
        │
        └────────────── Explain
                             ↓
                       Communication Context
```

The resulting context packages must be materially different in structure, priorities, and included information while maintaining traceability to the same underlying organizational intelligence.

---

# 4. V1 Design Principles

## 4.1 Local First

The entire prototype must run locally.

No required cloud deployment.

No database service is required for V1.

---

## 4.2 Deterministic Compilers

The Context Compiler and Execution Compiler must be deterministic.

They must not call an LLM.

Given the same source intelligence, request, intent, and configuration, they must produce canonically equivalent outputs.

---

## 4.3 Agent as Runtime

The LLM-backed agent is a runtime.

It is **not** the organizational knowledge source.

The agent receives:

```text
Context Package
+
Execution Specification
```

It must not directly read the raw ontology or knowledge graph.

---

## 4.4 Structured Intermediate Representations

Every major stage must have a defined, validated intermediate representation.

The primary IRs are:

```text
Organization Model
       ↓
RequestIR
       ↓
ContextPackageIR
       ↓
ExecutionSpecIR
       ↓
AssessmentResultIR
       ↓
WorkProductIR
       ↓
Human Artifact
```

All IRs must be Pydantic models and serializable to canonical JSON.

---

## 4.5 Inspectability

Every major transformation must be inspectable.

A user must be able to see:

```text
Source Intelligence
      ↓
Normalized Request
      ↓
Context Package
      ↓
Execution Specification
      ↓
Runtime Result
      ↓
Work Products
      ↓
Presentation Artifacts
```

---

## 4.6 Provenance

Every important context item and work product must be traceable back to its source.

The system must be able to answer:

> **Why is this item present?**

For example:

```text
Context Item:
Architecture Review Required

Source:
Policy pol.production_data_change

Relationship:
policy.applies_to → change_type.production_data_pipeline

Reason:
Production data changes require architecture review.
```

---

# 5. Architectural Invariants

These are mandatory design constraints.

### Invariant 1

**Context Compiler never calls an LLM.**

### Invariant 2

**Execution Compiler never calls an LLM.**

### Invariant 3

**Execution Compiler does not directly access raw organizational intelligence.**

It receives the Context Package.

### Invariant 4

**Agent Runtime does not access raw organizational intelligence.**

It receives the Execution Specification and Context Package.

### Invariant 5

**Presentation Compiler does not reinterpret raw organizational intelligence.**

It consumes structured work products and/or approved intermediate representations.

### Invariant 6

**Presentation Compiler does not modify source facts or runtime results.**

### Invariant 7

**Every compiled context item must have provenance where applicable.**

### Invariant 8

**Same source + same request + same intent must produce canonically equivalent Context Package output.**

### Invariant 9

**Different intent must produce materially different context packages where the information requirements differ.**

### Invariant 10

**Changing organizational intelligence must propagate downstream without changing agent code.**

These invariants are more important than any specific framework implementation.

---

# 6. Minimal Technology Stack

Use the simplest technology stack possible.

```text
Python 3.12
PyYAML
Pydantic v2
OpenAI Python SDK
Streamlit
pytest
Git
```

Responsibilities:

| Technology | Purpose |
|---|---|
| Python | Core implementation |
| YAML | Organizational intelligence source |
| PyYAML | YAML loading |
| Pydantic | IR and schema validation |
| OpenAI SDK | Optional single-agent runtime |
| Streamlit | Local demonstration UI |
| pytest | Deterministic testing |
| Git | Version organizational intelligence and experiments |

---

# 7. Explicit V1 Non-Goals

Do not introduce the following into V1:

- Neo4j
- Other graph databases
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
- Cloud deployment
- Enterprise authentication
- External ticketing systems
- External workflow systems
- Real email/message delivery
- Autonomous production actions

If an additional framework or infrastructure component appears necessary, explain the reason before introducing it.

The default assumption is:

> **Python functions and Pydantic models are sufficient.**

---

# 8. Organizational Intelligence Model

The source organizational intelligence will be represented using YAML.

The YAML represents two related concepts:

1. **Ontology:** allowed entity and relationship types.
2. **Knowledge Graph:** actual ACME entities and relationships.

---

## 8.1 Entity Types

V1 must support:

- Account
- Contract
- System
- Platform
- Capability
- Team
- Person
- Role
- ChangeRequest
- Requirement
- Policy
- DecisionRight
- Approval
- Dependency

---

## 8.2 Required Relationships

At minimum:

```text
Account uses System/Platform

System owned_by Team

Team has_capability Capability

Person member_of Team

Person has_role Role

Policy applies_to Request/System/ChangeType

Role/Team holds_decision_right Decision

Request affects System

Request requires Capability
```

---

# 9. Synthetic ACME Organization

The source data must contain approximately:

- 5–10 people
- 3 teams
- 4–6 systems/capabilities
- 1 account
- 1 contract
- 5–8 policies/decision rules

Recommended teams:

```text
CRM Platform Team
Data Engineering Team
Enterprise Architecture Team
```

Recommended people:

```text
John Smith
CRM Platform Lead

Mary Jones
Data Engineering Lead

Sarah Wilson
Enterprise Architect

David Brown
Account Executive

Lisa Patel
Security Lead
```

The exact names are not important.

Stable IDs are important.

---

# 10. Required Scenario Facts

The source data must establish:

```text
Salesforce
    owned_by
CRM Platform Team
```

```text
Analytics Platform
    owned_by
Data Engineering Team
```

The organization must also include:

- Data Integration capability
- Data Engineering capability
- Architecture capability
- Security capability
- Platform ownership
- Account ownership
- Decision authority

---

# 11. Required Policies

At minimum:

### Production Data Change

Production data pipeline changes require architecture review.

### Security Classification

Production data changes require security classification.

### Approval Threshold

Changes above a defined effort/cost threshold require appropriate decision authority.

The exact numeric threshold can be synthetic and clearly labeled as demonstration data.

---

# 12. Stable IDs

Never use display names as the primary identity.

Examples:

```text
sys.salesforce
sys.analytics_platform

team.crm_platform
team.data_engineering
team.enterprise_architecture

cap.data_integration
cap.data_engineering
cap.analytics
cap.security

pol.production_data_change
pol.security_classification
pol.approval_threshold
```

Stable IDs are required for:

- provenance
- tests
- traceability
- change detection
- diffing

---

# 13. Request IR

Define a validated `RequestIR`.

Minimum fields:

```yaml
schema_version:
request_id:
text:
account_id:
system_refs:
change_type:
requested_outcome:
supplied_facts:
intent:
```

The request normalizer may use deterministic rules or simple matching.

It must never silently invent facts.

If an entity cannot be resolved, preserve the unresolved term.

Example:

```yaml
unresolved_entities:
  - XYZ Data Source
```

---

# 14. Context Package IR

Define a validated `ContextPackageIR`.

Common fields:

```yaml
schema_version:
run_id:
source_snapshot_id:
intent:
objective:
resolved_entities:
applicable_policies:
decision_rights:
constraints:
dependencies:
missing_information:
escalations:
trace:
```

---

## 14.1 Execute Context

The Execute context must emphasize:

```yaml
required_actions:
accountable_owners:
handoffs:
prerequisites:
allowed_actions:
prohibited_actions:
dependencies:
required_information:
escalations:
```

---

## 14.2 Decide Context

The Decide context must emphasize:

```yaml
business_objective:
expected_value:
risk:
estimated_effort:
estimated_cost:
decision_owner:
approval_conditions:
commercial_implications:
dependencies:
recommendation:
```

It must not be polluted with unnecessary delivery-level detail.

---

## 14.3 Explain Context

The Explain context must emphasize:

```yaml
audience:
summary:
change_description:
affected_systems:
expected_benefits:
risks:
assumptions:
next_steps:
status:
```

---

# 15. Context Compiler

The Context Compiler is the most important component in V1.

## Input

```text
Validated Organization Model
+
Knowledge Graph
+
RequestIR
+
Intent
+
Optional Current State
```

## Output

```text
ContextPackageIR
```

## Required processing stages

```text
1. Resolve entities
2. Traverse approved relationships
3. Identify applicable capabilities
4. Identify owners
5. Identify policies
6. Identify decision rights
7. Identify dependencies
8. Detect missing information
9. Detect conflicts
10. Apply intent-specific shaping
11. Generate provenance traces
12. Produce ContextPackageIR
```

The compiler must be deterministic.

It must not query the LLM.

It must not pass the complete knowledge graph to the agent.

---

# 16. Context Provenance

Each significant context item should include trace information.

Example:

```yaml
item:
  name: architecture_review

source:
  source_type: policy
  source_id: pol.production_data_change

path:
  - pol.production_data_change
  - applies_to
  - change_type.production_data_pipeline

reason:
  Production data changes require architecture review.
```

The UI must expose this information.

---

# 17. Execution Specification IR

Define `ExecutionSpecIR`.

Minimum structure:

```yaml
schema_version:
run_id:
source_snapshot_id:
target:
role:
objective:
instructions:
input_requirements:
allowed_actions:
prohibited_actions:
escalation_rules:
success_criteria:
output_schema:
trace:
```

Initial target:

```text
single_agent
```

---

# 18. Execution Compiler

## Input

```text
ContextPackageIR
+
Static execution-pattern configuration
```

## Output

```text
ExecutionSpecIR
```

The Execution Compiler translates context into:

- Agent role
- Objective
- Instructions
- Input requirements
- Allowed actions
- Prohibited actions
- Escalation rules
- Success criteria
- Output schema

It must not:

- call an LLM
- access raw YAML
- access the source knowledge graph
- invent missing facts

Future execution targets may include:

```text
Agent
Workflow
System
```

without changing the Context Package contract.

---

# 19. Execution Runtime

V1 requires one runtime:

> **Single Agent Runtime**

The runtime receives:

```text
ExecutionSpecIR
+
ContextPackageIR
```

The runtime must not receive raw organizational intelligence.

---

## 19.1 Stub Mode

Stub mode is mandatory.

The application must work completely without an API key.

Stub mode must return deterministic results for test fixtures.

---

## 19.2 OpenAI Mode

OpenAI mode uses the OpenAI Python SDK.

The LLM must be required to return structured JSON corresponding to `AssessmentResultIR`.

If invalid:

1. Validate output.
2. Attempt one repair/retry.
3. If still invalid, fail visibly.

Do not silently convert invalid output into a successful result.

---

# 20. Agent Actions

The initial runtime can expose simulated actions:

```text
create_assessment
route_to_team
request_information
```

The agent must not be allowed to:

```text
approve_production_change
```

All actions are simulated.

They should create local event/artifact records.

No real external messages or tickets should be created.

---

# 21. Assessment Result IR

Define:

```text
AssessmentResultIR
```

It should capture:

```yaml
classification:
assigned_team:
assigned_owner:
required_approvals:
missing_information:
recommended_next_action:
confidence:
uncertainty:
escalation_status:
action_log:
trace:
```

The result must be validated using Pydantic.

---

# 22. Work Product IR

Define:

```text
WorkProductIR
```

Initial work products:

1. Requirements Brief
2. Architecture / Impact Assessment
3. Test Cases
4. Test Results
5. Routing / Approval Decision Record

Each work product must include:

```yaml
type:
id:
status:
data:
provenance:
upstream_ir_ids:
```

The work product is the structured source for human presentation.

---

# 23. Presentation Compiler

The Presentation Compiler is the third compiler.

Its purpose is:

> **Transform structured machine-readable representations into human-consumable representations.**

It is not an LLM-based writing agent.

It should initially use deterministic templates.

---

## 23.1 Input

The Presentation Compiler may consume:

```text
ContextPackageIR
ExecutionSpecIR
AssessmentResultIR
WorkProductIR
```

depending on the requested artifact.

---

## 23.2 Output

V1 output formats:

```text
Markdown
HTML-style views
```

PDF and PowerPoint are future targets.

---

## 23.3 Required Presentation Outputs

The Presentation Compiler must produce:

### Context Comparison

Execute vs Decide vs Explain.

### Execution Plan

Human-readable representation of the Execution Specification.

### Assessment Report

Outcome, routing, approvals, missing information, and next actions.

### Requirements Brief

Business and functional requirements derived from structured work products.

### Architecture / Impact Assessment

Systems, capabilities, dependencies, ownership, and impact.

### Test Case Report

Test cases mapped to requirements.

### Test Results

Pass/fail status and evidence.

### Decision Record

Decision, rationale, authority, conditions, and unresolved risks.

### Traceability View

A human-readable representation of:

```text
Artifact
   ↓
Work Product
   ↓
Runtime Result
   ↓
Execution Specification
   ↓
Context Item
   ↓
Source Enterprise Intelligence
```

---

# 24. Presentation Compiler Principle

The presentation compiler must not become another source of truth.

The source of truth remains:

```text
Enterprise Intelligence
+
Structured IRs
+
Runtime Results
```

Presentation is a compiled view.

Changing presentation templates must not change the underlying facts.

---

# 25. Uncertainty and Escalation

The system must never fabricate organizational facts.

The following conditions require explicit structured uncertainty/escalation:

- Unknown system
- Ambiguous entity
- No owning team
- Missing required information
- Conflicting policies
- Conflicting decision rights
- Prohibited requested action
- Insufficient information for recommendation

Example:

```yaml
status: escalation_required

reason:
  - owner_not_found

missing_information:
  - system_owner

escalation_to:
  team: enterprise_architecture
```

The runtime may request information or route for review.

It may not silently make up an answer.

---

# 26. Inspectability

Every run must persist:

```text
Source snapshot
RequestIR
ContextPackageIR
ExecutionSpecIR
AssessmentResultIR
WorkProductIR
Runtime events
Generated artifacts
Trace information
```

Each run must have:

```text
run_id
source_snapshot_id
```

The source snapshot must be immutable for that run.

Generated run folders should be excluded from Git by default.

---

# 27. Change Propagation Experiment

This is the primary proof experiment.

## Baseline

Run:

```text
Request:
Add Salesforce data to Analytics Platform.

Intent:
Execute
```

Preserve:

- Context Package
- Execution Specification
- Runtime Result
- Work Products
- Presentation Artifacts

---

## Change

Change the organizational intelligence.

Example:

```text
Before:

Salesforce
    owned_by
CRM Platform Team
```

Change to:

```text
Salesforce
    owned_by
Customer Data Team
```

OR add a new security-review policy.

Do not modify agent code.

---

## Re-run

Run the exact same request and intent.

Compare:

```text
Source Intelligence
Context Package
Execution Specification
Runtime Result
Work Products
Presentation Artifacts
```

The differences must be visible.

---

## Required conclusion

The experiment should demonstrate:

```text
Organizational change
        ↓
Context change
        ↓
Execution specification change
        ↓
Runtime behavior change
        ↓
Work product change
        ↓
Human artifact change
```

This is the primary evidence that the compilers are real transformations rather than architectural terminology.

---

# 28. Streamlit UI

Build a simple local Streamlit application.

The UI should contain:

## 28.1 Request Panel

- Request input
- Fixture selector
- Intent selector
- Run button
- Runtime mode

---

## 28.2 Organization Panel

Display:

- People
- Teams
- Systems
- Capabilities
- Policies
- Decision rights

Allow inspection of the source YAML.

---

## 28.3 Pipeline Panel

Display:

```text
Request
   ↓
Context Package
   ↓
Execution Specification
   ↓
Runtime Result
   ↓
Work Products
   ↓
Presentation
```

Each stage should be expandable.

---

## 28.4 Context Comparison

For the same request:

```text
EXECUTE              DECIDE              EXPLAIN
---------             --------            --------
Context A             Context B           Context C
```

Display them side by side where practical.

---

## 28.5 Trace Panel

Allow users to expand a context item and see:

```text
Context Item
    ↓
Source Entity
    ↓
Relationship Path
    ↓
Policy / Rule
    ↓
Reason
```

---

## 28.6 Escalation Panel

Display:

- Missing information
- Conflicts
- Escalation target
- Reason

---

## 28.7 Change Diff Panel

Display before/after differences for:

- Context
- Execution specification
- Runtime result
- Work products
- Human artifacts

---

## 28.8 Artifact Panel

Allow viewing/downloading:

- Markdown
- JSON
- HTML-style artifacts

---

# 29. CLI

The project should also provide a simple CLI so the demonstration does not depend on the UI.

Example:

```bash
python -m oic.cli run \
  --request examples/salesforce_request.yaml \
  --intent execute
```

And:

```bash
python -m oic.cli compare-intents \
  --request examples/salesforce_request.yaml
```

And:

```bash
python -m oic.cli experiment \
  --baseline examples/baseline \
  --changed examples/changed
```

The exact command syntax may be adjusted during implementation.

---

# 30. Repository Structure

Recommended structure:

```text
organizational-intelligence-compiler/

├── README.md
├── V1_SPECIFICATION.md
├── DEMO_SCRIPT.md
├── GOLDEN_DATA.md
├── pyproject.toml
├── .env.example
├── .gitignore
│
├── data/
│   ├── ontology.yaml
│   ├── organization.yaml
│   ├── policies.yaml
│   └── requests/
│
├── src/
│   └── oic/
│       ├── models.py
│       ├── loader.py
│       ├── graph.py
│       ├── request_normalizer.py
│       │
│       ├── compilers/
│       │   ├── context.py
│       │   ├── execution.py
│       │   └── presentation.py
│       │
│       ├── runtime/
│       │   ├── agent.py
│       │   └── stub.py
│       │
│       ├── artifacts.py
│       ├── tracing.py
│       └── cli.py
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
│   ├── salesforce_request.yaml
│   ├── baseline/
│   └── changed/
│
├── runs/
│
└── app.py
```

`runs/` should be gitignored.

---

# 31. Implementation Phases

## Phase 1 — Foundation

Implement:

- Python project
- Pydantic models
- YAML loading
- Ontology validation
- Synthetic ACME organization
- Stable IDs
- RequestIR
- CLI fixture loading

No LLM.

---

## Phase 2 — Context Compiler

Implement:

- Entity resolution
- Relationship traversal
- Policy resolution
- Decision-right resolution
- Missing information detection
- Conflict detection
- Execute context
- Decide context
- Explain context
- Provenance
- Deterministic tests

This phase is the first major milestone.

---

## Phase 3 — Execution Compiler

Implement:

- ExecutionSpecIR
- Intent-specific execution patterns
- Allowed actions
- Prohibited actions
- Escalation rules
- Success criteria
- Output schema

No LLM.

---

## Phase 4 — Stub Runtime

Implement:

- Deterministic stub runtime
- AssessmentResultIR
- Simulated actions
- Runtime event logging
- WorkProductIR

At this point the entire pipeline should work without an API key.

---

## Phase 5 — Presentation Compiler

Implement deterministic templates for:

- Requirements
- Architecture
- Test Cases
- Test Results
- Decision Record
- Executive Summary
- Context Comparison
- Traceability

---

## Phase 6 — Streamlit

Implement:

- Request entry
- Intent selection
- Pipeline inspection
- Context comparison
- Trace inspection
- Escalation view
- Artifact viewing
- Change diff

---

## Phase 7 — OpenAI Runtime

Only after the deterministic system works:

- Add OpenAI SDK
- Structured output
- Runtime validation
- One retry/repair
- Error handling
- `.env` configuration

The LLM should be interchangeable with the deterministic stub.

---

## Phase 8 — Proof Experiments

Run:

1. Execute scenario
2. Decide scenario
3. Explain scenario
4. Intent comparison
5. Ownership change
6. Policy change
7. Missing information
8. Unknown system
9. Traceability
10. End-to-end artifact generation

---

# 32. Testing Strategy

The test suite must focus heavily on deterministic compiler behavior.

## Context Compiler

Test:

```text
Correct entity resolution
Correct relationship traversal
Correct policy application
Correct owner resolution
Correct decision-right resolution
Correct missing-information detection
Correct escalation
Execute/Decide/Explain differentiation
Provenance
Determinism
```

---

## Execution Compiler

Test:

```text
Context → correct execution contract
Allowed actions
Prohibited actions
Escalation rules
Success criteria
No raw source access
Determinism
```

---

## Runtime

Test:

```text
Valid output
Invalid output
Retry/repair
Missing information
Escalation
Prohibited action
Stub determinism
```

---

## Presentation Compiler

Test:

```text
Correct artifact structure
Correct values
Correct provenance
No source modification
No hallucinated values
Correct rendering
```

---

## Change Propagation

Test:

```text
Change source ownership
        ↓
Context changes
        ↓
Execution spec changes
        ↓
Runtime result changes
        ↓
Work product changes
        ↓
Presentation changes
```

Agent source code must remain unchanged.

---

# 33. Acceptance Criteria

V1 is acceptable when all of the following are true.

### Foundation

- Project runs locally.
- Python 3.12 is supported.
- YAML validates successfully.
- All IRs validate with Pydantic.
- No API key is required for tests or stub mode.

### Context Compiler

- Same source + request + intent produces canonically equivalent context.
- Execute and Decide produce materially different contexts.
- Explain produces a materially different communication-oriented context.
- Context items have provenance.
- Missing information is explicit.
- Conflicts are explicit.
- No organizational fact is fabricated.

### Execution Compiler

- Produces a valid ExecutionSpecIR.
- Does not call an LLM.
- Does not read raw organizational intelligence.
- Defines allowed actions.
- Defines prohibited actions.
- Defines escalation rules.
- Defines success criteria.

### Runtime

- Works in stub mode without API key.
- Works in OpenAI mode when configured.
- Produces schema-valid AssessmentResultIR.
- Cannot approve prohibited actions.
- Escalates uncertainty.

### Presentation Compiler

- Produces readable human artifacts.
- Consumes structured IRs.
- Does not reinterpret raw enterprise data.
- Does not alter source facts.
- Produces requirements, architecture, tests, test results, decision record, and traceability views.

### Intent Demonstration

For the same enterprise and same request:

```text
Execute ≠ Decide ≠ Explain
```

The Context Packages must visibly differ.

### Change Propagation

A single source change must propagate through:

```text
Ontology / Policy
      ↓
Context
      ↓
Execution Specification
      ↓
Runtime
      ↓
Work Products
      ↓
Presentation
```

without changing agent code.

### Reproducibility

A new developer must be able to:

1. Clone the repository.
2. Install dependencies.
3. Run tests.
4. Run the stub demo.
5. Run Streamlit.
6. Inspect all intermediate representations.
7. Reproduce the intent comparison.
8. Reproduce the change-propagation experiment.

---

# 34. Definition of Done

V1 is complete when the repository can demonstrate the following statement truthfully:

> **Given the same enterprise intelligence and the same request, changing the intent produces a different compiled context appropriate to that intent. That context can be compiled into an executable specification, executed by a bounded agent/runtime, transformed into structured work products, and compiled into human-consumable artifacts. When the organizational intelligence changes, the downstream context, execution behavior, and artifacts change in a traceable way without retraining or rewriting the agent.**

The prototype should make this claim **observable rather than theoretical**.

---

# 35. Final Demonstration Sequence

The final demonstration should follow this order:

```text
1. Show ACME organizational intelligence.

2. Show the request:
   "Add Salesforce data to the analytics platform."

3. Select EXECUTE.

4. Show the Context Compiler.

5. Show the Execute Context Package.

6. Show the Execution Specification.

7. Run the agent/runtime.

8. Show the structured work products.

9. Show the Presentation Compiler.

10. Show requirements, architecture,
    test cases, test results and decision record.

11. Reset to the same request.

12. Select DECIDE.

13. Show the different Context Package.

14. Select EXPLAIN.

15. Show the third Context Package.

16. Compare all three contexts.

17. Change Salesforce ownership in the
    organizational intelligence.

18. Re-run the exact same request.

19. Show the propagation:
    Organization → Context → Execution →
    Runtime → Work Products → Presentation.

20. Show the diff.

21. Explain:
    "The agent code did not change.
     The organizational intelligence changed."
```

The final message of the demonstration should be:

> **The organization was not placed into the agent's prompt. It was compiled into the context required for a particular intent. The context was then compiled into an execution specification, executed by a bounded runtime, and compiled into artifacts for humans.**
