# Organizational Intelligence Compiler — V1 Demo Script

**Version:** 1.0  
**Purpose:** Step-by-step demonstration of the V1 prototype and proof of the three compiler model.

---

# 1. Demonstration Objective

The demonstration must prove five things:

1. Organizational intelligence can be represented explicitly.
2. The same enterprise intelligence can produce different context packages for different intents.
3. Context can be compiled into an execution specification.
4. A bounded runtime can execute that specification and produce structured work products.
5. Human-facing artifacts can be produced by a separate Presentation Compiler.
6. Changing organizational intelligence changes downstream behavior without changing agent code.

The central message is:

> **The organization was not placed into the agent's prompt. It was compiled into the context required for a particular intent.**

---

# 2. Demonstration Scenario

Synthetic enterprise:

**ACME**

Request:

> ACME wants to add Salesforce data to its existing analytics platform. It needs an impact assessment and an estimate.

Use the same request for all intent demonstrations.

---

# 3. Demo Environment

The application should run locally.

Preferred runtime:

- Stub mode for the first complete demonstration.
- OpenAI mode only after the deterministic pipeline is proven.

The presenter should have:

- Repository open in Windsurf/IDE.
- Streamlit application running.
- Terminal available for CLI demonstrations.
- ACME source YAML visible.
- No external integrations required.

---

# 4. Demo 1 — Show Organizational Intelligence

## Presenter Action

Open the Organization panel.

Show:

- Ontology definitions
- People
- Teams
- Roles
- Systems
- Platforms
- Capabilities
- Policies
- Decision rights
- Relationships

Highlight:

```text
Salesforce
    owned_by
CRM Platform Team
```

and:

```text
Analytics Platform
    owned_by
Data Engineering Team
```

Also show:

- Production data change policy
- Security classification policy
- Architecture review
- Decision authority

## Expected Observation

The system has an explicit representation of the organization.

No LLM is required.

## Key Message

> **This is the source organizational intelligence. It is not yet task context.**

---

# 5. Demo 2 — Submit the Request

## Presenter Action

Enter:

> Add Salesforce data to the analytics platform. We need an impact assessment and estimate.

Select:

**Intent: Execute**

Click Run.

## Expected Pipeline

```text
Request
   ↓
RequestIR
   ↓
Context Compiler
```

## Key Message

> The request is interpreted against the organizational model rather than being sent directly to an agent with the entire enterprise context.

---

# 6. Demo 3 — Show the Context Compiler

## Presenter Action

Open the compilation view.

Show the stages:

```text
Resolve
   ↓
Traverse
   ↓
Policies
   ↓
Decision Rights
   ↓
Dependencies
   ↓
Missing Information
   ↓
Intent Shaping
   ↓
Provenance
```

## Expected Resolution

The compiler should discover:

```text
Salesforce
    ↓
owned_by
CRM Platform Team

CRM Platform Team
    ↓
has_capability
Data Integration
```

It should also identify:

- Analytics Platform
- Data Engineering Team
- Architecture Review
- Security Classification
- Required decision authority
- Required request information

## Key Message

> **The Context Compiler is performing a deterministic transformation from organizational intelligence to task-specific context.**

---

# 7. Demo 4 — Inspect Execute Context

Show the generated `ContextPackageIR`.

The context should emphasize:

- Owners
- Capabilities
- Required actions
- Dependencies
- Required information
- Policies
- Escalations
- Allowed/prohibited actions

Show provenance for at least one item.

Example:

```text
Architecture Review Required

Source:
pol.production_data_change

Path:
Policy → applies_to → production_data_pipeline

Reason:
Production data changes require architecture review.
```

## Key Message

> **The agent does not need the enterprise. It needs the context required to execute this particular intent.**

---

# 8. Demo 5 — Show the Execution Compiler

Take the Execute Context Package and compile it.

Show:

```text
Context Package
      ↓
Execution Compiler
      ↓
Execution Specification
```

Display:

- Agent role
- Objective
- Instructions
- Input requirements
- Allowed actions
- Prohibited actions
- Escalation rules
- Success criteria
- Output schema

Highlight:

```text
Allowed:
create_assessment
route_to_team
request_information

Prohibited:
approve_production_change
```

## Key Message

> **The Execution Compiler converts context into a bounded executable contract.**

---

# 9. Demo 6 — Execute the Runtime

Run in stub mode first.

The runtime receives only:

```text
ContextPackageIR
+
ExecutionSpecIR
```

It must not receive raw YAML.

## Expected Result

The runtime should determine:

- Request classification
- Assigned team
- Required approvals
- Missing information
- Next action
- Escalation state

For the baseline request, the expected owner/team should be:

**CRM Platform Team**

because Salesforce is owned by that team.

The runtime should identify required architecture review and security classification.

## Key Message

> **The agent is a runtime for the compiled execution specification, not the source of organizational knowledge.**

---

# 10. Demo 7 — Show Structured Work Products

Display the generated `WorkProductIR` objects.

At minimum:

1. Requirements Brief
2. Architecture / Impact Assessment
3. Test Cases
4. Test Results
5. Routing / Approval Decision Record

Show that these are structured data, not just text generated by a chat response.

## Key Message

> **Execution produces structured work products that can be consumed by other systems or compiled for humans.**

---

# 11. Demo 8 — Presentation Compiler

Open the Presentation Compiler section.

Show:

```text
Structured Work Products
          ↓
Presentation Compiler
          ↓
Human Artifacts
```

Generate:

- Requirements
- Architecture / Impact Assessment
- Test Case Report
- Test Results
- Decision Record
- Executive Summary
- Traceability View

Show the Markdown/HTML output.

## Key Message

> **Presentation is a compilation target. The human artifact is not the source of truth.**

---

# 12. Demo 9 — Same Request, Decide Intent

Reset to the original request.

Do not change:

- Enterprise
- Request
- Source data

Change only:

**Intent = Decide**

Run again.

## Expected Context

The context should now emphasize:

- Business objective
- Expected value
- Risk
- Effort/cost
- Decision authority
- Approval conditions
- Commercial implications
- Recommendation

It should not contain unnecessary delivery-level instructions.

## Key Message

> **Same enterprise. Same request. Different intent. Different context.**

---

# 13. Demo 10 — Same Request, Explain Intent

Reset again.

Change only:

**Intent = Explain**

Run.

## Expected Context

The context should emphasize:

- Audience
- Change description
- Affected systems
- Expected benefits
- Risks
- Assumptions
- Next steps
- Status

## Key Message

> **Context is not a static enterprise snapshot. It is an intent-specific projection of enterprise intelligence.**

---

# 14. Demo 11 — Side-by-Side Context Comparison

Display:

```text
EXECUTE              DECIDE              EXPLAIN
---------            --------            --------
Context A            Context B           Context C
```

Compare:

- Objective
- Relevant entities
- Policies
- Decision rights
- Dependencies
- Required information
- Actions
- Risks
- Audience

All three must retain traceability to the same enterprise source.

## Key Message

> **This is the primary proof of the Context Compiler.**

---

# 15. Demo 12 — Unknown Information

Use a request containing an unknown system, for example:

> Add data from XYZ Data Source to the analytics platform.

Run with Execute intent.

## Expected Behavior

The system must not invent an owner.

It should produce:

```text
Escalation Required

Reason:
Unknown system

Missing information:
System owner

Next action:
Request organizational clarification
```

## Key Message

> **A compiler must expose uncertainty rather than manufacture context.**

---

# 16. Demo 13 — Change Organizational Intelligence

Return to the baseline request.

Baseline:

```text
Salesforce
    owned_by
CRM Platform Team
```

Change the source YAML to:

```text
Salesforce
    owned_by
Customer Data Team
```

Do not modify:

- Agent code
- Execution Compiler
- Context Compiler
- Request
- Intent

Commit or snapshot the source change.

---

# 17. Demo 14 — Re-run the Same Request

Run:

```text
Same Request
+
Same Intent
+
Changed Organization
```

Expected result:

```text
Salesforce owner:
Customer Data Team
```

The downstream execution specification should now route to the changed owner/team.

Work products should reflect the changed owner.

Human artifacts should reflect the changed owner.

---

# 18. Demo 15 — Show the Propagation Diff

Display the before/after comparison:

```text
ORGANIZATION
     ↓
CONTEXT
     ↓
EXECUTION SPECIFICATION
     ↓
RUNTIME RESULT
     ↓
WORK PRODUCTS
     ↓
PRESENTATION
```

The UI should show the actual changed fields.

## Critical Observation

The agent source code is unchanged.

## Key Message

> **Change the organizational intelligence. Recompile. The behavior changes.**

---

# 19. Demo 16 — Change a Policy

Restore the ownership baseline if necessary.

Change a policy instead.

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
Architecture Review + Security Review
```

Run the same request.

## Expected Propagation

The additional policy should appear in:

- Context Package
- Execution Specification
- Runtime result
- Decision/approval artifact
- Presentation output

## Key Message

> **Policies are not static prompt instructions. They become executable constraints through compilation.**

---

# 20. Final Demo Summary

End the demonstration by showing the complete pipeline:

```text
                 ORGANIZATIONAL INTELLIGENCE
                           │
                           ▼
                  CONTEXT COMPILER
                           │
                           ▼
                   CONTEXT PACKAGE
                           │
                           ▼
                 EXECUTION COMPILER
                           │
                           ▼
                EXECUTION SPECIFICATION
                           │
                           ▼
                     AGENT RUNTIME
                           │
                           ▼
                 STRUCTURED WORK PRODUCTS
                           │
                           ▼
                PRESENTATION COMPILER
                           │
                           ▼
                    HUMAN ARTIFACTS
```

Then show the intent variation:

```text
Same Enterprise
Same Request
      │
      ├── Execute → Delivery Context
      ├── Decide  → Decision Context
      └── Explain → Communication Context
```

Then show the change propagation:

```text
Change Enterprise Intelligence
             ↓
       Recompile
             ↓
      Context changes
             ↓
 Execution specification changes
             ↓
      Runtime changes
             ↓
    Artifacts change
```

---

# 21. Closing Message

The final message of the demonstration should be:

> **The organization was not placed into the agent's prompt. It was compiled into the context required for a particular intent. That context was compiled into an execution specification, executed by a bounded runtime, and compiled into artifacts for humans. When the organizational intelligence changed, the behavior changed without rewriting the agent.**

This is the proof that the three compilers are real transformations rather than architectural labels.
