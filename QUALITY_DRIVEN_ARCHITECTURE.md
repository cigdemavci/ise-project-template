# ise-project-template — Quality-Driven Architecture Decision Matrix

Version: 0.1 · Date: 2027-01-01 · Status: candidate design decisions; independent owner approval pending.
Source baseline: cigdemavci/ise-project-template @ `9cbc6c884146612df71b36bcb95c49e021ec78f6`; scope: repository root.

## Method and input

Based on the supplied four-page teaching/research note, *Quality-Driven Software Architecture and Design Pattern Selection*, pp. 1–4. It establishes **Quality Factor → Quality Criteria → Target Values → Architectural Mechanisms → Architecture Style → Design Patterns**. This matrix completes that decision chain for the project, without treating the note's illustrative service throughput, autoscaling, uptime or utilization examples as universal requirements.

Inputs: [REQUIREMENTS.md](REQUIREMENTS.md) · [QUALITY_MODEL.md](QUALITY_MODEL.md) · current evidence leads: [README.md](README.md) · [src/example_module.py](src/example_module.py).

The prior static screening found source candidates; the mechanism/style below is a proposed fit for the stated scope, not a verified as-built classification.

## 1. Candidate architectural style and trade-off

- **Candidate:** Event-driven engineering workflow with separate orchestration, evidence and human-governance boundaries.
- **Alternative:** Single synchronous pipeline for small local scope vs independently deployed services if event backlog or isolation requires; trade-off simplicity and durability.
- **Decision principle:** choose the least complex style that meets the approved ASRs. Prefer modularity and explicit boundaries before introducing distributed components, a message broker, gateway, autoscaling or Kubernetes. Patterns describe responsibilities and obligations, not evidence of implementation; the selected technology is not a requirement unless justified.
- **Baseline workload:** use the project-specific scenarios QA-01–03 in the quality model, with a named and versioned fixture, machine/runtime version, data size, seeded inputs where applicable and test oracle. For a concept project, first establish the prototype and fixture. Any response-time target applies only to the specified type of local workload, not a remote provider or physical system. 1× means the documented reference fixture; define the actual cardinality before testing and stop at declared bounds. For baseline-relative performance targets, independently approve the measured baseline before applying the ratio. All numerical targets are proposals, not measurements.
- **Architectural decision gate:** consider relevant quality attributes and constraints before adopting the candidate; record trade-offs, alternatives, risks, owner and independent reviewer in ADR. For each selected mechanism, identify implementation component/interface and executable check on the actual revision.

## 2. Seven quality-factor decision chains

| ID | Quality factor | Criterion / measure | Proposed target and test context | Architectural mechanism | Candidate style | Pattern / tactic | Verified status |
|---|---|---|---|---|---|---|---|
| QF-01 | Performance | Event handoff latency and run overhead | 30 synthetic event intake/routing operations; local p95 ≤500 ms excluding external CI execution, provider queue/time separately reported; relative budget ≤1.20× baseline | Separate ingestion/classification and long-running jobs; bounded queues | Event-driven engineering workflow with separate orchestration, evidence and human-governance boundaries | Publish-Subscribe / Bounded Queue | UNKNOWN |
| QF-02 | Scalability | Event bursts and concurrency | Replay 1× and 10× event burst; every unique ID receives exactly one recorded classification or explicit rejection; record queue backlog | Idempotent event routing and bounded worker concurrency | Event-driven engineering workflow with separate orchestration, evidence and human-governance boundaries | Idempotent Receiver / Queue-Based Load Leveling | UNKNOWN |
| QF-03 | Availability / resilience | Retries and workflow recovery | 0 duplicate binding decisions or lost audit outcome in duplicate, reordered and failed-event scenarios; measure recovery lag | Durable event identity, retry only idempotent steps, explicit escalation | Event-driven engineering workflow with separate orchestration, evidence and human-governance boundaries | Retry / Timeout / Idempotent Receiver | UNKNOWN |
| QF-04 | Maintainability / modifiability | Workflow and policy coupling | 0 undocumented contract breaks between stages; 100% changed critical handoffs retested | Versioned workflow contracts and separated policy adapter | Event-driven engineering workflow with separate orchestration, evidence and human-governance boundaries | Pipes and Filters / Adapter | UNKNOWN |
| QF-05 | Security | Authority and evidence integrity | 0 gate bypass, unauthorized repo mutation or acceptance with stale proof in approved negative fixtures | Separate writer/reviewer identities; pin evidence to revision; scoped permissions | Event-driven engineering workflow with separate orchestration, evidence and human-governance boundaries | Policy Enforcement Point / Guarded Command | UNKNOWN |
| QF-06 | Observability | Event and evidence lineage | 100% selected handoffs trace event ID, revision, stage, evidence and disposition; no restricted content in public reports | Correlation IDs, append-only event trail | Event-driven engineering workflow with separate orchestration, evidence and human-governance boundaries | Structured Logging / Correlation Identifier | UNKNOWN |
| QF-07 | Cost efficiency | Workflow execution budget | 0 unapproved remote writes or paid model requests; track minutes, workflow runs and calls per unique event; owner-approved limit | Deduplicate events and narrow affected checks | Event-driven engineering workflow with separate orchestration, evidence and human-governance boundaries | Idempotent Receiver / Queue-Based Load Leveling | UNKNOWN |

## 3. Project-specific architecturally significant decision chains

These rows extend QA-01–03 in the existing project quality model; that model defines the requirement references. Complete requirement and architecture coverage still requires review. Where a domain-specific quality row conflicts with the generalized factor table, use the approved project-specific constraint and record an ADR; do not average conflicting obligations.

| Existing quality ID | Quality factor | Project-specific criterion | Target / acceptance scenario | Candidate architectural mechanism | Candidate architecture style | Design pattern / tactic | Verified status |
|---|---|---|---|---|---|---|---|
| QA-01 | compatibility | Bootstrap repeatable project controls, CI and owners from the template | Instantiate a fresh fixture; expected control files resolve without external secret exposure.. Target: all approved expected observations met; 0 violations in fixture set; 100% requirement links preserved where applicable. | versioned bootstrap and configuration templates | Event-driven engineering workflow with separate orchestration, evidence and human-governance boundaries | Template Method | UNKNOWN |
| QA-02 | security | Enforce protected tests, trusted verifier and risk-based approvals | Inject test deletion, candidate-controlled verification and missing approval; each blocks as configured.. Target: all approved expected observations met; 0 violations in fixture set; 100% requirement links preserved where applicable. | separate candidate/verification contexts plus approval policy | Event-driven engineering workflow with separate orchestration, evidence and human-governance boundaries | Protection Proxy / Policy Enforcement Point | UNKNOWN |
| QA-03 | reliability | Collect revision-bound CI evidence without letting a local hook substitute binding controls | Simulate local bypass and stale evidence; binding decision remains blocked or unknown.. Target: all approved expected observations met; 0 violations in fixture set; 100% requirement links preserved where applicable. | revision-bound evidence artifact and immutable gate | Event-driven engineering workflow with separate orchestration, evidence and human-governance boundaries | Guarded Command | UNKNOWN |

## 4. Verification and selection rationale

| Decision check | Method | Evidence needed | Gate |
|---|---|---|---|
| QF-01 performance | Benchmark named local workload and report distribution/host; separately measure long work and dependencies | Command, fixture ID, environment, timing and resource logs; approved absolute/relative target | No claim from file count or green CI alone |
| QF-02 scalability | Execute approved fixture growth/burst and verify invariants; record capacity/resource curve | Growth settings, runtime, memory and errors; justify applicability of horizontal scaling | No production-scale claim without matching environment |
| QF-03 resilience | Inject bounded failure and repeat/recover | Scenario, observed state transitions, errors, cleanup and any side effects | No silent success or corruption |
| QF-04 maintainability | Review actual dependency graph and changed critical scenarios | Design→source mapping, dependency rules and test report | Confirm architectural boundaries, not merely code style |
| QF-05 security | Negative authorization, input and scope scenarios | Approved threat/permission model, observed denied/allowed outcomes, redacted traces | 0 unauthorized actions in tested cases |
| QF-06 observability | Verify required trace fields and redaction | Run IDs, evidence links, sample logs and privacy checks | All required records traceable |
| QF-07 cost | Measure calls/time/resources and compare approved scope/budget | Resource or cost ledger; owner-approved cap where expenditure is possible | No unapproved spend/remote side effects |
| QA-01–03 | Execute project-specific scenario and quality-test oracle | Requirement ID, input, output, actual metric, threshold and independent reviewer | Required criteria pass, else FAIL/UNKNOWN |

For distributed designs only: review the need for request gateway, service replication, idempotent messaging, partitioning, distributed trace and transport/security policy based on actual network boundaries and failure model. For local designs: production uptime/auto-scaling, cross-service trace coverage and cloud cost are **not applicable unless deployment scope changes**; record justified N/A with reviewer. No 99.9% uptime, 50k req/s or 1M concurrent-user commitment is made solely from the source note.

## 5. Implementation mapping and maturity decision

- Mechanisms and patterns are candidates. Inspect the actual repository and map each selected mechanism to code paths and interfaces; an architectural diagram or pattern name is not proof.
- Record design alternatives and approval decision, including trade-offs when performance, resilience, security or cost goals conflict. Preserve human authorization and fail-closed conditions.
- Extend tests to verify quality attributes against the fixed target. UNKNOWN is the initial result, since no test was executed and no independent decision has been made in this change.
- Revisit or discard patterns unsupported by a measurable ASR. No maturity advancement until required architecture review, implementation-conformance and executed verification evidence exist.
