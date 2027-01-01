# Architecture views — ise-project-template

**Status:** candidate logical architecture / review baseline. Not an as-built or verified conformance claim.
**Source baseline:** [`429e511474bc`](https://github.com/cigdemavci/ise-project-template/tree/429e511474bccc2fa4778323079a7a1385b1a011) · portfolio class **A**.
**Scope:** ise-project-template; style: `workflow`. The diagrams specify a coherent candidate design for this assessment unit, not new implementation.
**Related:** [Requirements](REQUIREMENTS.md) · [Quality model](QUALITY_MODEL.md) · [Quality-driven architecture](QUALITY_DRIVEN_ARCHITECTURE.md).
**Existing explicit architecture evidence:** none identified by portfolio screening; validate before baselining.

## 1. Architectural scope and responsibilities

| Logical element | Responsibility |
|---|---|
| WorkflowTrigger | Accept ProjectParameters; return outcome without bypassing the admission contract. |
| TemplateValidator | Enforce protected tests, trusted verifier and risk-based approvals; reject or mark unknown if evidence is insufficient. |
| ScaffoldGenerator | Bootstrap repeatable project controls, CI and owners from the template. |
| GeneratedScaffold | Explicit result plus rationale or blocked/unknown outcome. |
| GenerationManifest | Collect revision-bound CI evidence without letting a local hook substitute binding controls; logical evidence record, not a claim of deployed persistence. |

## 2. Source observations (as-is)

Only declarations found in bounded source samples are listed here. Proposed diagram names are **not** asserted to exist as code classes; no implementation relationships are inferred from filenames. Samples are not a complete static or dynamic analysis.

| Source at baseline | Observed classes | Observed named functions / callable declarations |
|---|---|---|
| [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/429e511474bccc2fa4778323079a7a1385b1a011/src/example_module.py) | None in sample | `pass_power_k` |
| [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/429e511474bccc2fa4778323079a7a1385b1a011/scripts/check_setup.py) | None in sample | `_finding`, `_codeowners_handles`, `evaluate`, `has_errors`, `render_markdown`, `_get`, `main` |
| [`scripts/classify_risk.py`](https://github.com/cigdemavci/ise-project-template/blob/429e511474bccc2fa4778323079a7a1385b1a011/scripts/classify_risk.py) | None in sample | `max_risk`, `classify_changes`, `git_diff_data`, `validate_high_risk_pr_body`, `main` |
| [`scripts/check_approvals.py`](https://github.com/cigdemavci/ise-project-template/blob/429e511474bccc2fa4778323079a7a1385b1a011/scripts/check_approvals.py) | None in sample | `_effective_level`, `_valid_approvers`, `evaluate_approvals`, `_api`, `_paged`, `fetch_pr_context`, `main` |

### Observed source structure (bounded sample)

Nodes denote actual sampled files; arrows only denote import statements that match a sampled module name, not proved runtime calls. Isolated nodes are intentional.

```mermaid
flowchart LR
    M0["src/example_module.py"]
    M1["scripts/check_setup.py"]
    M2["scripts/classify_risk.py"]
    M3["scripts/check_approvals.py"]
```

## 3. Logical views (to-be, review required)

PlantUML sources are editable; embedded Mermaid equivalents are intended for GitHub preview. DFD is a distinct data-flow notation rather than UML. All interfaces below are conceptual, not externally published API contracts.

### Class view

[Editable source](architecture_views/uml/01_class.puml)

```mermaid
classDiagram
    class ProjectParameters {
      +String scope
      +String revision
    }
    class ProjectBaseline {
      +String identity
    }
    class WorkflowTrigger {
      +submit(input)
    }
    class TemplateValidator {
      +validate(input)
    }
    class ScaffoldGenerator {
      +generateScaffold(input)
    }
    class GeneratedScaffold {
      +String status
      +String rationale
    }
    class GenerationManifest {
      +String sourceRef
      +String runRef
    }
    WorkflowTrigger ..> ProjectParameters : accepts
    WorkflowTrigger --> TemplateValidator : checks
    WorkflowTrigger --> ScaffoldGenerator : invokes after admission
    ScaffoldGenerator ..> ProjectBaseline : operates on
    ScaffoldGenerator ..> GeneratedScaffold : produces
    GeneratedScaffold --> GenerationManifest : references
    TemplateValidator ..> GenerationManifest : rejection evidence
```

### Component view

[Editable source](architecture_views/uml/02_component.puml)

```mermaid
flowchart LR
    U["ProjectOwner"] --> A
    subgraph B["Workflow execution boundary"]
      A["WorkflowTrigger"] --> G["TemplateValidator"]
      G -->|admitted| E["ScaffoldGenerator"]
      E --> M["versioned bootstrap and configuration templates"]
      E --> X["separate candidate/verification contexts plus approval policy"]
      M --> O["GeneratedScaffold"]
      X --> O
      G -->|reject or unknown| O
      O --> T["revision-bound evidence artifact and immutable gate"]
      T --> R["GenerationManifest"]
    end
    O --> U
```

### Activity view

[Editable source](architecture_views/uml/03_activity.puml)

```mermaid
flowchart TD
    S([Start]) --> I["Receive ProjectParameters"]
    I --> V["TemplateValidator: Enforce protected tests, trusted verifier and risk-based approvals"]
    V --> Q{Admissible and sufficient?}
    Q -->|No or unknown| F["Reject or request missing evidence"]
    Q -->|Yes| C["generateScaffold: Bootstrap repeatable project controls, CI and owners from the template"]
    C --> H{"GeneratedScaffold satisfies constraints?"}
    H -->|No or unknown| F
    H -->|Yes| R["Collect revision-bound CI evidence without letting a local hook substitute binding controls"]
    R --> A{"Human review if action is proposed"}
    A -->|Not approved| F
    A -->|Approved or read-only| O["Return GeneratedScaffold"]
    F --> T["Record reason in GenerationManifest"]
    O --> T
    T --> Z([End])
```

### Data flow view (DFD, not UML)

[Editable source](architecture_views/uml/04_data_flow.puml)

```mermaid
flowchart LR
    U["External: ProjectOwner"] -->|ProjectParameters| P1(("1. Validate and normalize"))
    subgraph B["Workflow execution boundary"]
      P1 -->|Admitted ProjectParameters| P2(("2. generateScaffold"))
      P2 -->|ProjectBaseline state| P3(("3. Compose result"))
      P1 -->|Invalid or missing evidence| P3
      P2 -->|Decision inputs and version| D[("GenerationManifest (logical)")]
      P3 -->|Outcome and rationale| D
    end
    P3 -->|GeneratedScaffold or explicit error| U
```

### Sequence view

[Editable source](architecture_views/uml/05_sequence.puml)

```mermaid
sequenceDiagram
    actor U as ProjectOwner
    participant A as WorkflowTrigger
    participant G as TemplateValidator
    participant E as ScaffoldGenerator
    participant R as GenerationManifest
    U->>A: submit ProjectParameters
    A->>G: validate scope and constraints
    alt invalid or unknown
        G-->>A: reject with reason
        A->>R: record rejected outcome
        A-->>U: explicit error or review required
    else admitted
        G-->>A: admissible input
        A->>E: generateScaffold(input)
        E->>E: versioned bootstrap and configuration templates
        E->>E: separate candidate/verification contexts plus approval policy
        E-->>A: GeneratedScaffold and rationale
        opt proposed external action
            A-->>U: request human authorization
            U-->>A: decision or no authorization
        end
        A->>R: record outcome and source refs
        A-->>U: return result or blocked status
    end
```

## 4. Quality-to-view traceability and verification

| Quality chain (quality-driven architecture) | Mechanism / pattern | Relevant view | Acceptance evidence to obtain |
|---|---|---|---|
| QA-01: compatibility | versioned bootstrap and configuration templates / Template Method | Class / component / sequence | Instantiate a fresh fixture expected control files resolve without external secret exposure. |
| QA-02: security | separate candidate/verification contexts plus approval policy / Protection Proxy / Policy Enforcement Point | Activity / DFD / sequence | Inject test deletion, candidate-controlled verification and missing approval each blocks as configured. |
| QA-03: reliability | revision-bound evidence artifact and immutable gate / Guarded Command | Component / DFD / sequence | Simulate local bypass and stale evidence binding decision remains blocked or unknown. |

## 5. Conformance and open decisions

- Verify each candidate responsibility against real code and existing architecture records; record class/module and interface trace links with reviewed evidence.
- Check nominal, invalid, unknown and unavailable dependency scenarios. External side effects require explicit authorization; this document does not grant it.
- Confirm interface schemas, state ownership, failure behavior, quality targets and actual measured outcomes before approval.
- Source-based implementation conformance, diagram rendering and runtime/test execution are not established by this document. No maturity-level promotion is implied.
