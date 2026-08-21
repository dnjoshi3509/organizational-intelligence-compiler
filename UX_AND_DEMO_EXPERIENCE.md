# Organizational Intelligence Compiler — V1 UX and Demo Experience Specification

**Version:** 1.0  
**Status:** Development Starting Point  
**Purpose:** Define the user experience, UI behavior, interaction model, demo flow, and visible system states for the V1 prototype.

---

# 1. Purpose

This document defines how users will experience and demonstrate the Organizational Intelligence Compiler V1 prototype.

It complements:

- `V1_SPECIFICATION.md` — what the system must build
- `GOLDEN_DATA.md` — canonical enterprise data and expected semantic outputs
- `DEMO_SCRIPT.md` — the narrative and sequence of the demonstration

This document answers:

> **What should the user see, click, inspect, compare, and understand while using the prototype?**

The UI is not a generic AI assistant.

It is a **visual demonstration of a compilation pipeline**.

The user should be able to see:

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

The UI itself should make this architecture understandable.

---

# 2. UX Thesis

The central user experience should communicate:

> **The organization is not placed into the agent's prompt. It is compiled into the context required for a particular intent.**

The user should experience the following progression:

```text
I can see the organization.
        ↓
I can state my request.
        ↓
I can select my intent.
        ↓
I can see context being compiled.
        ↓
I can see why each context item exists.
        ↓
I can see the execution specification.
        ↓
I can see the runtime execute within its boundaries.
        ↓
I can see structured work products.
        ↓
I can compile those results into human artifacts.
        ↓
I can change the organization.
        ↓
I can see the system recompile.
        ↓
I can see downstream behavior change.
```

This progression is more important than visual decoration.

---

# 3. UX Design Principles

## 3.1 Pipeline First

The primary navigation should be the compilation pipeline.

The user should always know:

- where they are
- what stage is executing
- what the input was
- what the output is
- what transformation occurred

---

## 3.2 Inspectability

Every major transformation must be inspectable.

The user must be able to inspect:

- Source organizational intelligence
- Request
- Intent
- Context Package
- Execution Specification
- Runtime result
- Work products
- Presentation artifacts

---

## 3.3 Explainability Through Provenance

The system must make it easy to answer:

> **Why is this item in the context?**

This is a primary feature, not a secondary debugging facility.

---

## 3.4 Avoid Chatbot UX

Do not make the main experience look like a conventional ChatGPT-style application.

Avoid a primary interaction such as:

> Ask your AI assistant...

Prefer:

> **Compile Context**

> **Compile Execution**

> **Execute**

> **Compile Artifacts**

The purpose is to make the compiler model visible.

---

## 3.5 Technical Detail on Demand

The default UX should be understandable to executives and architects.

Technical users must be able to drill into:

- YAML
- JSON
- IRs
- provenance
- compiler decisions
- runtime events
- diffs

Do not expose raw implementation terminology everywhere.

For example:

Display:

> **Compiled Context**

rather than:

> `ContextPackageIR`

But allow an advanced inspector to show the actual IR.

---

# 4. Primary User Types

V1 should support two modes of interaction.

## 4.1 Demo User

Audience:

- Executive
- Architect
- Technology leader
- AI practitioner
- Thought-leadership audience

Goal:

Understand the compiler concept quickly.

Needs:

- Simple controls
- Visual pipeline
- Clear before/after
- Intent comparison
- Change propagation
- Minimal technical noise

---

## 4.2 Technical Explorer

Audience:

- Developer
- Solution architect
- AI engineer
- Data engineer

Goal:

Inspect how the prototype actually works.

Needs:

- Source YAML
- IR JSON
- Provenance
- Compiler steps
- Runtime events
- Traceability
- Diffs
- Reproducibility

---

# 5. Application Modes

The application should support:

## Demo Mode

Optimized for presentation.

Characteristics:

- Guided workflow
- Large pipeline visualization
- Minimal controls
- Clear stage transitions
- "Next" / "Continue" controls
- Intent comparison
- Change propagation

## Explorer Mode

Optimized for technical inspection.

Characteristics:

- Full navigation
- Raw source inspection
- JSON/IR inspection
- Provenance
- Runtime event logs
- Diffs
- Run history

Both modes use the same underlying implementation.

---

# 6. Overall Application Layout

Recommended layout:

```text
┌─────────────────────────────────────────────────────────────┐
│ ORGANIZATIONAL INTELLIGENCE COMPILER                        │
│                                                             │
│ Enterprise: ACME                         Run: #0007         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ ENTERPRISE → CONTEXT → EXECUTION → RUNTIME → PRESENTATION  │
│     ●           ●           ○          ○            ○       │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│                    CURRENT STAGE                             │
│                                                             │
│                  Context Compiler                            │
│                                                             │
│                    [Stage Content]                           │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│ [Source] [Context] [Trace] [JSON] [Events] [Artifacts]      │
└─────────────────────────────────────────────────────────────┘
```

The top pipeline is persistent.

The current stage is visually emphasized.

---

# 7. Persistent Navigation

Explorer Mode should expose:

```text
Enterprise
Requests
Compilation Runs
Context
Execution
Results
Artifacts
Compare
Trace
Changes
```

Demo Mode should simplify this to:

```text
Enterprise
Request
Compile
Compare
Change
```

---

# 8. Stage 1 — Enterprise Intelligence

## Purpose

Establish the source information from which context will be compiled.

## Screen

Title:

> **Enterprise Intelligence**

Subtitle:

> The source organizational model used by the compilers.

Display summary cards:

```text
People          5
Teams           3
Systems         3
Capabilities    6
Policies        3
Decision Rights 3
```

---

## 8.1 Entity Explorer

Allow the user to select:

- People
- Teams
- Systems
- Capabilities
- Policies
- Decision Rights

Selecting an entity shows its details.

Example:

```text
Salesforce
────────────────────────────

Type
Source System

Owner
CRM Platform Team

Capabilities
CRM
Data Integration

Used by
ACME Analytics Account
```

---

## 8.2 Relationship View

For a selected entity, display relevant relationships.

Example:

```text
Salesforce
     │
     ├── owned_by → CRM Platform Team
     │
     ├── provides → Data Integration
     │
     └── used_by → ACME
```

This does not need to be a graphical graph visualization in V1.

A structured relationship tree/list is sufficient.

---

## 8.3 Source View

Allow advanced users to inspect:

- `ontology.yaml`
- `organization.yaml`
- `policies.yaml`

The source view is read-only unless the Change Experiment is active.

---

# 9. Stage 2 — Request and Intent

## Purpose

Define the task that will be compiled.

Display:

```text
Request

┌────────────────────────────────────────────────────────────┐
│ Add Salesforce data to the analytics platform. We need an  │
│ impact assessment and an estimate.                         │
└────────────────────────────────────────────────────────────┘
```

Provide:

### Intent

```text
○ Execute
○ Decide
○ Explain
```

The selected intent must be visually prominent.

---

## 9.1 Intent Descriptions

When the user selects an intent, show its purpose.

### Execute

> What needs to happen to execute this change?

### Decide

> Should this change be approved?

### Explain

> How should this change be explained to a client or stakeholder?

---

## 9.2 Primary Action

Button:

> **Compile Context**

Do not call the LLM.

The Context Compiler must run deterministically.

---

# 10. Stage 3 — Context Compiler

This is one of the most important screens.

## Purpose

Make the transformation from enterprise intelligence to context visible.

Use a three-column layout.

```text
┌─────────────────┬─────────────────────┬────────────────────┐
│ SOURCE          │ COMPILATION         │ COMPILED CONTEXT   │
├─────────────────┼─────────────────────┼────────────────────┤
│ Organization    │ Resolve entities    │ Salesforce         │
│                 │         ↓           │ CRM Platform Team  │
│ Policies        │ Relationships       │ Data Integration   │
│                 │         ↓             │ Architecture      │
│ Decision Rights │ Apply policies      │ Security           │
│                 │         ↓             │ Missing Data Vol. │
│                 │ Intent shaping      │ Refresh Frequency │
│                 │         ↓             │ SLA                │
│                 │ Provenance           │                    │
└─────────────────┴─────────────────────┴────────────────────┘
```

---

# 11. Context Compiler Progress

During compilation, show stages:

```text
✓ Resolve entities
✓ Traverse relationships
✓ Identify capabilities
✓ Identify owners
✓ Identify policies
✓ Identify decision rights
✓ Identify dependencies
✓ Detect missing information
✓ Detect conflicts
✓ Shape for intent
✓ Generate provenance
✓ Produce context package
```

The progress can be simulated or driven by actual compiler events.

Do not imply an LLM is performing these steps.

---

# 12. Compiled Context View

The user should be able to switch between:

```text
Summary
Structured View
JSON
Trace
```

## Summary

Human-readable view.

## Structured View

Sections such as:

```text
Objective
Entities
Owners
Capabilities
Policies
Decision Rights
Dependencies
Missing Information
Escalations
```

## JSON

Show the actual canonical `ContextPackageIR`.

## Trace

Show provenance.

---

# 13. "Why Is This Here?" Interaction

This is a mandatory V1 feature.

Every significant context item should be clickable.

Example:

```text
Architecture Review Required
```

Clicking it opens:

```text
WHY IS THIS HERE?

Context Item
Architecture Review Required

Source
pol.production_data_change

Relationship
applies_to

Target
production_data_pipeline

Reason
Production data pipeline changes require
architecture review.

Intent
EXECUTE
```

The user should be able to navigate from:

```text
Context Item
     ↓
Source Entity
     ↓
Relationship
     ↓
Policy
```

This feature demonstrates that context is **compiled and traceable**, not merely retrieved.

---

# 14. Stage 4 — Execution Compiler

After Context Compilation, show:

> **Compile Execution**

The transition should visibly communicate:

```text
Compiled Context
       ↓
Execution Compiler
       ↓
Execution Specification
```

---

# 15. Execution Specification View

Display the compiled execution contract.

Sections:

### Agent Role

Example:

> Change Assessment Agent

### Objective

> Assess and route the change.

### Instructions

Show concise execution instructions.

### Required Inputs

List required inputs.

### Allowed Actions

```text
✓ create_assessment
✓ route_to_team
✓ request_information
```

### Prohibited Actions

```text
🔒 approve_production_change
```

### Escalation Rules

```text
Missing required information
Unknown owner
Policy conflict
Prohibited action
```

### Success Criteria

Show the conditions for successful execution.

---

# 16. Execution Specification Inspector

Allow advanced users to inspect:

```text
ExecutionSpecIR JSON
```

The UI should clearly distinguish:

```text
Human-readable execution specification
```

from:

```text
Canonical IR
```

---

# 17. Stage 5 — Runtime

Primary button:

> **Execute**

The runtime should show a timeline.

Example:

```text
09:31:04  Context received
09:31:04  Execution specification loaded
09:31:05  Request classified
09:31:05  Owner identified
09:31:05  Policies evaluated
09:31:06  Missing information detected
09:31:06  Assessment created
09:31:06  Escalation required
```

For Stub Mode, timestamps can be synthetic.

For OpenAI Mode, actual runtime timestamps may be used.

---

# 18. Runtime Result

Display a summary card:

```text
CLASSIFICATION
Production Data Pipeline

OWNER
CRM Platform Team

REQUIRED REVIEWS
Architecture
Security

STATUS
INFORMATION REQUIRED

NEXT ACTION
Request missing data characteristics
```

Also show:

- assigned team
- assigned owner
- required approvals
- missing information
- uncertainty
- escalation status
- action log

---

# 19. Runtime Boundary Visualization

The UI should make the runtime boundary explicit.

Display:

```text
Agent received:

✓ Context Package
✓ Execution Specification

Agent did NOT receive:

✗ Raw Ontology
✗ Complete Knowledge Graph
✗ Unfiltered Enterprise Data
```

This is valuable for explaining the architecture to technical audiences.

---

# 20. Stage 6 — Structured Work Products

Display:

```text
WORK PRODUCTS

✓ Requirements Brief
✓ Architecture / Impact Assessment
✓ Test Cases
✓ Test Results
✓ Decision Record
```

Each should be selectable.

Selecting one displays its structured representation.

Example:

```text
Requirements Brief

Requirement R-001
Salesforce data must be made available
to the Analytics Platform.

Source:
AssessmentResultIR

Upstream:
ExecutionSpecIR
ContextPackageIR
```

---

# 21. Stage 7 — Presentation Compiler

Button:

> **Compile Artifacts**

Show:

```text
Structured Work Products
          ↓
Presentation Compiler
          ↓
Human Artifacts
```

Provide selectable outputs:

```text
☑ Requirements
☑ Architecture
☑ Test Cases
☑ Test Results
☑ Decision Record
☑ Executive Summary
☑ Context Comparison
☑ Traceability
```

Primary action:

> **Generate**

---

# 22. Artifact Viewer

Use tabs:

```text
Requirements
Architecture
Tests
Decision
Executive Summary
Traceability
```

Allow:

- view
- copy
- download

V1 output formats:

- Markdown
- JSON
- HTML-style rendering

PDF/PowerPoint are future targets.

---

# 23. Presentation Compiler Traceability

The user should be able to trace an artifact back through the pipeline.

Example:

```text
Requirements Artifact
        ↓
Requirements Work Product
        ↓
Assessment Result
        ↓
Execution Specification
        ↓
Context Package
        ↓
Policy / System / Relationship
```

The artifact must not become a new source of truth.

---

# 24. Intent Comparison Experience

This is the primary Context Compiler demonstration.

Provide a prominent action:

> **Compare Intents**

The application should execute the same request against:

```text
Execute
Decide
Explain
```

using the same enterprise source snapshot.

---

# 25. Intent Comparison Screen

Show:

```text
                    SAME ENTERPRISE
                         +
                    SAME REQUEST
                         ↓
                  CONTEXT COMPILER
                         ↓

┌────────────────┬────────────────┬────────────────┐
│ EXECUTE        │ DECIDE         │ EXPLAIN        │
├────────────────┼────────────────┼────────────────┤
│ How?           │ Should we?     │ How do we tell │
│                │                │ the story?     │
│ Owners         │ Value          │ Audience       │
│ Actions        │ Risk           │ Benefits       │
│ Dependencies   │ Effort         │ Risks          │
│ Policies       │ Authority      │ Next Steps     │
└────────────────┴────────────────┴────────────────┘
```

---

# 26. Context Difference View

Provide a structured diff.

Example:

```text
EXECUTE CONTEXT              DECIDE CONTEXT
────────────────             ────────────────

Required Actions             Business Objective
Accountable Owners           Expected Value
Handoffs                     Risk
Prerequisites                Estimated Effort
Allowed Actions              Decision Owner
Escalations                  Approval Conditions
```

The exact differences should come from the actual compiled IRs.

Do not hard-code a fake comparison in the UI.

---

# 27. "Show Why" From Intent Comparison

A user should be able to select a field in either context and inspect why it was included.

Example:

```text
DECIDE → Decision Owner

Why?

Decision Right:
decision.executive_approval

Source Policy:
pol.approval_threshold

Reason:
Changes above the effort threshold require
executive approval.
```

This demonstrates intent-aware context construction.

---

# 28. Uncertainty and Escalation UX

When uncertainty exists, do not hide it.

Use a visible status:

> **ESCALATION REQUIRED**

Display:

```text
Reason
Unknown system

Missing Information
System identity
System owner

Recommended Action
Request clarification
```

For policy conflict:

```text
ESCALATION REQUIRED

Reason
Policy conflict

Conflicting policies
Policy A
Policy B

Recommended Action
Route to policy owner
```

The UI must never present fabricated certainty.

---

# 29. Organizational Change Experience

This is the second major proof demonstration.

Provide a dedicated area:

> **Change Organizational Intelligence**

The user should be able to edit a small number of demonstration facts.

Example:

```text
Salesforce Owner

Current:
CRM Platform Team

Change to:
Customer Data Team
```

The change should be clearly identified as a demonstration mutation.

---

# 30. Stale Artifact State

After changing organizational intelligence, the UI should show:

> **Organizational intelligence changed. Existing compiled artifacts are stale.**

The user should see:

```text
Source
● Changed

Context
⚠ Stale

Execution
⚠ Stale

Results
⚠ Stale

Artifacts
⚠ Stale
```

This is an important conceptual feature.

---

# 31. Recompile Experience

Button:

> **Recompile**

After clicking:

```text
SOURCE CHANGED
      ↓
CONTEXT RECOMPILED
      ↓
EXECUTION RECOMPILED
      ↓
RUNTIME RE-EXECUTED
      ↓
WORK PRODUCTS REGENERATED
      ↓
ARTIFACTS RECOMPILED
```

The UI should show progress and completion.

---

# 32. Change Diff

Display before/after.

Example:

```diff
Source
- Salesforce owner: CRM Platform Team
+ Salesforce owner: Customer Data Team

Context
- owner = CRM Platform Team
+ owner = Customer Data Team

Execution
- route_to = CRM Platform Team
+ route_to = Customer Data Team

Runtime
- assigned_team = CRM Platform Team
+ assigned_team = Customer Data Team

Presentation
- Owner: CRM Platform Team
+ Owner: Customer Data Team
```

This should be generated from actual run outputs.

---

# 33. Policy Change Experience

Also support a policy mutation.

Example:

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

After recompilation, the new security requirement must appear throughout the pipeline.

---

# 34. Compilation Run

Every complete execution should create a run.

Example:

```text
Run #0007
```

A run should contain:

```text
Source Snapshot
Request
Intent
RequestIR
Context Package
Execution Specification
Runtime Result
Work Products
Presentation Artifacts
Trace
```

Each run must have:

```text
run_id
source_snapshot_id
```

---

# 35. Run History

Explorer Mode should provide:

```text
Compilation Runs

#0007  Execute  Baseline      Complete
#0006  Decide   Baseline      Complete
#0005  Explain  Baseline      Complete
#0004  Execute  Owner Change  Complete
#0003  Execute  Policy Change Complete
```

Selecting a run opens the complete pipeline.

This makes the experiment reproducible.

---

# 36. Demo Mode Navigation

Demo Mode should guide the presenter through:

```text
1. Enterprise
2. Request
3. Execute
4. Context
5. Execution
6. Runtime
7. Work Products
8. Presentation
9. Compare Intents
10. Change Organization
11. Recompile
12. Diff
```

Each stage should have:

- short explanation
- current state
- primary action
- optional technical inspection

---

# 37. Demo Mode Controls

Recommended controls:

```text
[Back]
[Next]
[Compile]
[Execute]
[Compare]
[Change Organization]
[Recompile]
[Reset Demo]
```

Do not overwhelm the presenter with developer controls.

---

# 38. Explorer Mode Controls

Recommended controls:

```text
[Source]
[IR]
[JSON]
[Trace]
[Events]
[Diff]
[Artifacts]
[Run History]
```

---

# 39. Reset Demo

Provide:

> **Reset Demo**

This must restore the baseline ACME fixture and remove demonstration mutations.

It should return the application to:

```text
Salesforce owner = CRM Platform Team
```

and clear stale/changed states.

---

# 40. Error and Empty States

The UI must handle:

### Unknown Entity

Show:

> Entity could not be resolved.

Do not invent a value.

### Missing Required Information

Show:

> Information required before execution can be completed.

### Policy Conflict

Show:

> Conflicting organizational policies detected.

### Invalid Runtime Output

Show:

> Runtime produced invalid structured output.

Do not silently convert invalid output to success.

### Missing API Key

If OpenAI mode is selected without a key:

> OpenAI runtime is not configured. Switch to Stub Mode or configure the API key.

---

# 41. Visual State Model

The pipeline should visually communicate state.

Recommended conceptual states:

```text
○ Not Run
● Current
✓ Complete
⚠ Stale
✗ Failed
```

Example after source modification:

```text
Enterprise       ✓
Context          ⚠ Stale
Execution        ⚠ Stale
Runtime          ⚠ Stale
Presentation     ⚠ Stale
```

After recompilation:

```text
Enterprise       ✓
Context          ✓
Execution        ✓
Runtime          ✓
Presentation     ✓
```

---

# 42. UI Feature Priorities

## Must Have

| Feature | Priority | Purpose |
|---|---:|---|
| Enterprise explorer | Must | Make organizational intelligence tangible |
| Request entry | Must | Starting point |
| Intent selector | Must | Core Context Compiler demonstration |
| Context compiler visualization | Must | Show transformation |
| Context JSON inspector | Must | Technical credibility |
| Context provenance | Must | Explain why context exists |
| Intent comparison | Must | Central thesis |
| Execution specification viewer | Must | Show second compiler |
| Runtime timeline | Must | Make execution observable |
| Work product viewer | Must | Show usable outcome |
| Presentation compiler | Must | Show third compiler |
| Artifact viewer | Must | Human-facing outcome |
| Change/diff view | Must | Prove propagation |
| Stub runtime | Must | Deterministic demonstration |
| Unknown entity escalation | Must | Demonstrate safe uncertainty |

## Should Have

| Feature | Priority | Purpose |
|---|---:|---|
| Policy conflict | Should | Demonstrate governance |
| Run history | Should | Reproducibility |
| Export artifacts | Should | Make output tangible |
| Demo Mode | Should | Presentation usability |
| Explorer Mode | Should | Technical inspection |
| Runtime boundary view | Should | Clarify agent boundaries |

## Later

- OpenAI runtime enhancements
- PDF generation
- PowerPoint generation
- Graph visualization
- Persistent database
- Authentication
- External integrations

---

# 43. Technical UX Rules

The UI must not bypass the compiler architecture.

The following are prohibited:

1. UI directly reading enterprise data and constructing prompts.
2. UI directly calling the LLM with raw enterprise data.
3. UI creating an execution plan independently of the Execution Compiler.
4. UI generating presentation artifacts from raw enterprise data.
5. Hard-coded fake results for the intent comparison.
6. Hard-coded fake change diffs.

All displayed results must originate from the actual pipeline.

---

# 44. Data Flow Rule

The intended data flow is:

```text
UI
 │
 ▼
Request
 │
 ▼
RequestIR
 │
 ▼
Context Compiler
 │
 ▼
ContextPackageIR
 │
 ▼
Execution Compiler
 │
 ▼
ExecutionSpecIR
 │
 ▼
Runtime
 │
 ▼
AssessmentResultIR
 │
 ▼
WorkProductIR
 │
 ▼
Presentation Compiler
 │
 ▼
Artifacts
 │
 ▼
UI
```

The UI is an observer/controller of this pipeline.

It is not a replacement for it.

---

# 45. Accessibility and Readability

V1 does not need sophisticated design-system work.

However:

- Use readable typography.
- Use clear section headings.
- Avoid dense walls of JSON in the primary view.
- Use expandable technical sections.
- Use clear status indicators.
- Ensure important warnings are visible.
- Keep technical details available without forcing them into the executive path.

---

# 46. Responsive Behavior

V1 is primarily a desktop demonstration.

The application should work comfortably at approximately:

```text
1280 × 720
1920 × 1080
```

The three-column compiler view may collapse vertically on smaller screens.

No mobile-specific design is required for V1.

---

# 47. Demonstration Story

The UI should support this narrative:

## Act 1 — The Organization

> "Here is what ACME knows about itself."

## Act 2 — The Request

> "Here is what someone wants to accomplish."

## Act 3 — The Context Compiler

> "The system determines what information matters for this intent."

## Act 4 — Intent Changes Context

> "The enterprise and request remain the same, but the intent changes. Therefore the context changes."

## Act 5 — Execution Compiler

> "The compiled context becomes an executable specification."

## Act 6 — Runtime

> "The agent executes within explicit boundaries."

## Act 7 — Presentation Compiler

> "The resulting structured intelligence becomes human artifacts."

## Act 8 — Organizational Change

> "Now change the organization."

## Act 9 — Recompilation

> "We do not rewrite the agent. We recompile."

## Act 10 — Proof

> "The change propagates through context, execution, runtime, and presentation."

---

# 48. The Most Important UX Moments

The implementation should optimize for these five moments.

## Moment 1 — "This is the organization"

User sees:

```text
Salesforce
→ CRM Platform Team
```

and understands that organizational knowledge is explicit.

## Moment 2 — "The context is different"

User switches:

```text
Execute → Decide
```

and immediately sees materially different contexts.

## Moment 3 — "Why is that information here?"

User clicks a context item and sees its provenance.

## Moment 4 — "The agent is bounded"

User sees allowed/prohibited actions and escalation rules.

## Moment 5 — "I changed the organization and the system changed"

User changes Salesforce ownership and sees the entire downstream pipeline update.

These moments are more important than visual polish.

---

# 49. Final UX Acceptance Criteria

The UX is acceptable when a new user can understand the following without reading the source code:

1. What the organizational intelligence contains.
2. What the request is.
3. What the selected intent is.
4. What the Context Compiler produced.
5. Why important context items were included.
6. What the Execution Compiler produced.
7. What the runtime executed.
8. What work products were created.
9. What the Presentation Compiler produced.
10. Why Execute, Decide, and Explain contexts differ.
11. What happens when organizational intelligence changes.
12. That agent code did not need to change for organizational changes to propagate.

---

# 50. Definition of UX Done

The UX is complete when the final demonstration can be performed entirely through the application and the presenter can move from:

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

and then perform:

```text
Compare Intents
```

and:

```text
Change Organization
      ↓
Recompile
      ↓
Show Diff
```

without manually editing generated outputs or simulating results outside the application.

---

# 51. Final Product Experience

The finished prototype should feel less like:

> "Here is an AI chatbot."

and more like:

> **"Here is a small compiler system that turns organizational intelligence into executable and human-consumable intelligence."**

The UI should make the compilation process visible.

The user should leave the demonstration understanding:

> **Enterprise Intelligence is the source. Context is compiled for intent. Execution is compiled from context. Agents are runtimes. Human artifacts are presentation targets. When the organization changes, the system can recompile rather than requiring the agent to be rewritten.**
