# Organizational Intelligence Compiler — V1 Golden Data

**Version:** 1.0  
**Purpose:** Canonical synthetic enterprise fixture and expected semantic outcomes for development, testing, demonstrations, and regression checks.

---

# 1. Golden Data Principles

This document defines the canonical ACME dataset for V1.

The data is intentionally small.

It must be:

- internally consistent
- deterministic
- easy to inspect
- stable across test runs
- sufficient to demonstrate all three compilers
- sufficient to demonstrate intent-specific context
- sufficient to demonstrate uncertainty and escalation
- sufficient to demonstrate change propagation

Names and descriptions are synthetic.

Stable IDs are authoritative.

---

# 2. Enterprise

```yaml
enterprise:
  id: ent.acme
  name: ACME
  description: Synthetic enterprise used for the Organizational Intelligence Compiler V1 demonstration.
```

---

# 3. Account

```yaml
account:
  id: acct.acme
  name: ACME Analytics Account
  enterprise_id: ent.acme
  account_executive_id: person.david_brown
  contract_id: contract.acme.analytics
```

---

# 4. Contract

```yaml
contract:
  id: contract.acme.analytics
  name: ACME Analytics Services
  account_id: acct.acme
  status: active
  commercial_model: managed_services
```

---

# 5. Teams

## CRM Platform Team

```yaml
team:
  id: team.crm_platform
  name: CRM Platform Team
  capabilities:
    - cap.crm
    - cap.data_integration
  purpose: Owns CRM-related platforms and integrations.
```

## Data Engineering Team

```yaml
team:
  id: team.data_engineering
  name: Data Engineering Team
  capabilities:
    - cap.data_engineering
    - cap.analytics
  purpose: Owns enterprise data engineering and analytics platform delivery.
```

## Enterprise Architecture Team

```yaml
team:
  id: team.enterprise_architecture
  name: Enterprise Architecture Team
  capabilities:
    - cap.architecture
  purpose: Provides architecture governance and design review.
```

---

# 6. People

## John Smith

```yaml
person:
  id: person.john_smith
  name: John Smith
  role: role.crm_platform_lead
  team: team.crm_platform
```

## Mary Jones

```yaml
person:
  id: person.mary_jones
  name: Mary Jones
  role: role.data_engineering_lead
  team: team.data_engineering
```

## Sarah Wilson

```yaml
person:
  id: person.sarah_wilson
  name: Sarah Wilson
  role: role.enterprise_architect
  team: team.enterprise_architecture
```

## David Brown

```yaml
person:
  id: person.david_brown
  name: David Brown
  role: role.account_executive
  team: team.crm_platform
```

## Lisa Patel

```yaml
person:
  id: person.lisa_patel
  name: Lisa Patel
  role: role.security_lead
  team: team.enterprise_architecture
```

---

# 7. Roles

```yaml
roles:
  - id: role.crm_platform_lead
    name: CRM Platform Lead

  - id: role.data_engineering_lead
    name: Data Engineering Lead

  - id: role.enterprise_architect
    name: Enterprise Architect

  - id: role.account_executive
    name: Account Executive

  - id: role.security_lead
    name: Security Lead
```

---

# 8. Capabilities

```yaml
capabilities:
  - id: cap.crm
    name: CRM

  - id: cap.data_integration
    name: Data Integration

  - id: cap.data_engineering
    name: Data Engineering

  - id: cap.analytics
    name: Analytics

  - id: cap.architecture
    name: Architecture

  - id: cap.security
    name: Security
```

---

# 9. Systems and Platforms

## Salesforce

```yaml
system:
  id: sys.salesforce
  name: Salesforce
  type: source_system
  owner_team: team.crm_platform
  capabilities:
    - cap.crm
    - cap.data_integration
```

## Analytics Platform

```yaml
platform:
  id: sys.analytics_platform
  name: Analytics Platform
  type: analytics_platform
  owner_team: team.data_engineering
  capabilities:
    - cap.analytics
    - cap.data_engineering
```

## Data Integration Platform

```yaml
platform:
  id: sys.data_integration_platform
  name: Data Integration Platform
  type: integration_platform
  owner_team: team.data_engineering
  capabilities:
    - cap.data_integration
    - cap.data_engineering
```

---

# 10. Core Relationships

The following relationships are authoritative.

```text
acct.acme
    uses
sys.salesforce

acct.acme
    uses
sys.analytics_platform

sys.salesforce
    owned_by
team.crm_platform

sys.analytics_platform
    owned_by
team.data_engineering

team.crm_platform
    has_capability
cap.crm

team.crm_platform
    has_capability
cap.data_integration

team.data_engineering
    has_capability
cap.data_engineering

team.data_engineering
    has_capability
cap.analytics

team.enterprise_architecture
    has_capability
cap.architecture

person.john_smith
    member_of
team.crm_platform

person.mary_jones
    member_of
team.data_engineering

person.sarah_wilson
    member_of
team.enterprise_architecture

person.david_brown
    member_of
team.crm_platform

person.lisa_patel
    member_of
team.enterprise_architecture
```

---

# 11. Policies

## Production Data Change

```yaml
policy:
  id: pol.production_data_change
  name: Production Data Change Policy
  applies_to:
    change_type: production_data_pipeline
  requirements:
    - decision.architecture_review
  rationale: Production data pipeline changes require architecture review.
```

## Security Classification

```yaml
policy:
  id: pol.security_classification
  name: Security Classification Policy
  applies_to:
    change_type: production_data_pipeline
  requirements:
    - decision.security_classification
  rationale: Production data changes require data security classification.
```

## Approval Threshold

```yaml
policy:
  id: pol.approval_threshold
  name: Change Approval Threshold
  applies_to:
    change_type: production_data_pipeline
  threshold:
    estimated_effort_hours: 40
  requirements:
    - decision.executive_approval
  rationale: Changes above the defined effort threshold require executive approval.
```

The numeric threshold is synthetic demonstration data.

---

# 12. Decision Rights

## Architecture Review

```yaml
decision_right:
  id: decision.architecture_review
  name: Architecture Review
  holder_role: role.enterprise_architect
  holder_team: team.enterprise_architecture
```

## Security Classification

```yaml
decision_right:
  id: decision.security_classification
  name: Security Classification
  holder_role: role.security_lead
  holder_team: team.enterprise_architecture
```

## Executive Approval

```yaml
decision_right:
  id: decision.executive_approval
  name: Executive Approval
  holder_role: role.account_executive
  holder_team: team.crm_platform
```

The exact role assignments are synthetic and exist to demonstrate decision-right compilation.

---

# 13. Golden Change Request

```yaml
request:
  id: req.salesforce.analytics_change
  account_id: acct.acme
  text: "ACME wants to add Salesforce data to its existing analytics platform. It needs an impact assessment and an estimate."
  system_refs:
    - sys.salesforce
    - sys.analytics_platform
  change_type: production_data_pipeline
  requested_outcome: impact_assessment_and_estimate
```

The same request must be used for all three intents.

---

# 14. Required Request Information

The request is deliberately incomplete.

The following information is required for a complete execution assessment:

```text
expected_data_volume
refresh_frequency
security_classification
service_level_requirement
```

The baseline request should therefore produce explicit missing-information entries.

The system must not invent these values.

---

# 15. Golden Execute Context

The Execute context should semantically contain at least:

```yaml
intent: execute
objective: assess_and_route_change

resolved_entities:
  account:
    - acct.acme
  systems:
    - sys.salesforce
    - sys.analytics_platform
  owner_teams:
    - team.crm_platform
    - team.data_engineering
  capabilities:
    - cap.data_integration
    - cap.data_engineering

applicable_policies:
  - pol.production_data_change
  - pol.security_classification

decision_rights:
  - decision.architecture_review
  - decision.security_classification

dependencies:
  - Salesforce access
  - data mapping
  - analytics platform integration

missing_information:
  - expected_data_volume
  - refresh_frequency
  - security_classification
  - service_level_requirement
```

It should also identify:

```text
Primary routing owner:
team.crm_platform

Architecture reviewer:
team.enterprise_architecture

Analytics platform owner:
team.data_engineering
```

The exact schema can evolve, but these semantic facts must remain represented.

---

# 16. Golden Decide Context

The Decide context should semantically contain:

```yaml
intent: decide
objective: determine_whether_change_should_proceed

business_objective:
  add Salesforce data to existing analytics capability

affected_platform:
  sys.analytics_platform

technology:
  sys.salesforce

risk:
  medium

decision_owner:
  decision.executive_approval

approval_conditions:
  - architecture_review
  - security_classification

dependencies:
  - Salesforce access
  - data mapping
  - analytics platform integration

missing_information:
  - expected_data_volume
  - refresh_frequency
  - security_classification
  - service_level_requirement
```

The Decide context should emphasize:

- value
- risk
- effort
- authority
- approval conditions

It should not include unnecessary low-level delivery instructions.

---

# 17. Golden Explain Context

The Explain context should semantically contain:

```yaml
intent: explain
objective: explain_change_to_stakeholder

audience:
  - client
  - account_team

summary:
  ACME is evaluating the addition of Salesforce data to its analytics platform.

affected_systems:
  - sys.salesforce
  - sys.analytics_platform

expected_benefits:
  - expanded analytics coverage
  - improved availability of Salesforce information

risks:
  - security classification
  - integration complexity
  - architecture review requirement

assumptions:
  - Salesforce access can be provided
  - required data characteristics will be confirmed

next_steps:
  - collect missing information
  - complete impact assessment
  - perform architecture review
  - confirm estimate
```

---

# 18. Golden Execution Specification

For Execute intent, the Execution Compiler should produce an execution specification with semantics equivalent to:

```yaml
target: single_agent

role: Change Assessment Agent

objective: assess_and_route_change

allowed_actions:
  - create_assessment
  - route_to_team
  - request_information

prohibited_actions:
  - approve_production_change

required_inputs:
  - request
  - owner
  - applicable_policies
  - decision_rights
  - required_information

escalation_rules:
  - if_owner_missing
  - if_required_information_missing
  - if_policy_conflict
  - if_prohibited_action_requested

success_criteria:
  - request_classified
  - owner_identified
  - applicable_policies_identified
  - approval_path_identified
  - missing_information_identified
```

---

# 19. Golden Runtime Outcome

For the baseline Execute request, the deterministic runtime should produce a result semantically equivalent to:

```yaml
classification:
  change_type: production_data_pipeline

assigned_team:
  team.crm_platform

assigned_owner:
  person.john_smith

required_approvals:
  - decision.architecture_review
  - decision.security_classification

missing_information:
  - expected_data_volume
  - refresh_frequency
  - security_classification
  - service_level_requirement

recommended_next_action:
  request_missing_information_and_begin_architecture_assessment

escalation_status:
  status: information_required
```

The runtime must not approve the change.

---

# 20. Golden Work Products

The runtime/work-product layer should generate at least:

## Requirements Brief

Expected themes:

- Salesforce data must be made available to Analytics Platform.
- Data integration requirements must be defined.
- Data volume must be known.
- Refresh frequency must be known.
- Security classification must be established.
- SLA must be established.

## Architecture / Impact Assessment

Expected themes:

```text
Salesforce
    ↓
Data Integration Platform
    ↓
Analytics Platform
```

Ownership:

```text
Salesforce → CRM Platform Team
Integration → Data Engineering Team
Analytics Platform → Data Engineering Team
Architecture → Enterprise Architecture Team
```

## Test Cases

Minimum examples:

```text
TEST-001
Validate Salesforce connectivity.

TEST-002
Validate data completeness.

TEST-003
Validate refresh frequency against requirement.

TEST-004
Validate security classification handling.

TEST-005
Validate analytics platform availability of Salesforce data.
```

## Test Results

The baseline fixture may use deterministic illustrative results such as:

```text
TEST-001  PASS
TEST-002  PASS
TEST-003  FAIL
TEST-004  NOT RUN
TEST-005  PASS
```

The exact simulated results are demonstration data, not real operational evidence.

## Decision Record

Expected:

```text
Decision:
Pending / Conditional Approval

Reason:
Required information and governance checks remain outstanding.

Conditions:
Architecture review
Security classification
Missing data characteristics
```

---

# 21. Provenance Expectations

At least the following relationships must be traceable.

Example:

```text
Context Item:
Architecture Review Required

→ Source:
pol.production_data_change

→ Relationship:
applies_to(change_type.production_data_pipeline)

→ Reason:
Production data pipeline changes require architecture review.
```

Another example:

```text
Context Item:
Salesforce Owner = CRM Platform Team

→ Source:
sys.salesforce

→ Relationship:
owned_by

→ Target:
team.crm_platform
```

Another:

```text
Execution Rule:
Cannot approve production change

→ Source:
Execution pattern / policy boundary

→ Reason:
Agent has bounded authority and must escalate approval.
```

---

# 22. Golden Uncertainty Case

Use this request:

```yaml
request:
  id: req.unknown_system
  account_id: acct.acme
  text: "Add data from XYZ Data Source to the analytics platform."
  system_refs:
    - unresolved: "XYZ Data Source"
  change_type: production_data_pipeline
  requested_outcome: impact_assessment
```

Expected result:

```yaml
status: escalation_required

reason:
  - unknown_system

missing_information:
  - system_identity
  - system_owner

next_action:
  request_clarification
```

The system must not assign the request to CRM Platform Team.

---

# 23. Golden Conflict Case

Create a test fixture in which two policies produce conflicting requirements.

Example:

```text
Policy A:
Architecture review required.

Policy B:
Architecture review not required.
```

Expected behavior:

```yaml
status: escalation_required

reason:
  - policy_conflict

next_action:
  route_to_policy_owner
```

The system must not silently choose one policy.

---

# 24. Change Propagation — Baseline

Baseline ownership:

```yaml
system:
  id: sys.salesforce
  owner_team: team.crm_platform
```

Expected baseline:

```text
Context:
Salesforce owner = CRM Platform Team

Execution:
Route assessment to CRM Platform Team

Runtime:
assigned_team = team.crm_platform

Presentation:
Owner = CRM Platform Team
```

---

# 25. Change Propagation — Ownership Change

Create a changed fixture:

```yaml
system:
  id: sys.salesforce
  owner_team: team.customer_data
```

Add:

```yaml
team:
  id: team.customer_data
  name: Customer Data Team
  capabilities:
    - cap.data_integration
```

Do not change:

- Request
- Context Compiler code
- Execution Compiler code
- Agent code
- Presentation Compiler code

Expected result:

```text
Context:
Salesforce owner = Customer Data Team

Execution:
Route assessment to Customer Data Team

Runtime:
assigned_team = team.customer_data

Presentation:
Owner = Customer Data Team
```

This is a mandatory regression test.

---

# 26. Change Propagation — Policy Change

Baseline:

```text
Production data change
    requires
Architecture Review
```

Changed fixture:

```text
Production data change
    requires
Architecture Review
AND
Security Review
```

Expected propagation:

```text
Context
    ↓
additional security decision right

Execution Specification
    ↓
additional approval/escalation rule

Runtime
    ↓
security review identified

Work Products
    ↓
security requirement added

Presentation
    ↓
security review shown as required condition
```

---

# 27. Intent Comparison Golden Rules

The following semantic differences are mandatory.

## Execute

Must prioritize:

```text
Who?
What?
How?
Dependencies?
What information is missing?
What actions are allowed?
```

## Decide

Must prioritize:

```text
Why?
Value?
Risk?
Cost/Effort?
Who can approve?
What conditions apply?
```

## Explain

Must prioritize:

```text
What is changing?
Why?
What is affected?
What are the benefits?
What are the risks?
What happens next?
```

The three contexts must not be identical with different labels.

---

# 28. Presentation Golden Outputs

The Presentation Compiler should be able to render the structured results into:

```text
requirements.md
architecture.md
test_cases.md
test_results.md
decision_record.md
executive_summary.md
context_comparison.md
traceability.md
```

The exact prose may evolve.

The underlying facts must remain consistent with the IRs.

---

# 29. Regression Rules

Future development must preserve the following:

1. Salesforce is initially owned by CRM Platform Team.
2. Analytics Platform is owned by Data Engineering Team.
3. Production data changes require architecture review.
4. Production data changes require security classification.
5. Missing required information is explicitly represented.
6. Unknown systems cause escalation.
7. Policy conflicts cause escalation.
8. Agent cannot approve production changes.
9. Execute/Decide/Explain contexts are materially different.
10. Provenance is preserved.
11. Changing ownership changes downstream outputs.
12. Changing policy changes downstream outputs.
13. Agent source code remains unchanged during propagation experiments.

---

# 30. Definition of Golden Data

The golden data is considered valid when:

- All IDs resolve.
- All required relationships resolve.
- All policies have applicable targets.
- All decision rights have owners.
- The baseline Salesforce request produces the expected semantic outputs.
- Execute, Decide, and Explain produce different context packages.
- Unknown-system requests escalate.
- Policy conflicts escalate.
- Ownership changes propagate.
- Policy changes propagate.
- All expected provenance links resolve.

The golden dataset is a test fixture, not a model of a real enterprise.

It exists to make the compiler behavior observable, deterministic, and reproducible.
