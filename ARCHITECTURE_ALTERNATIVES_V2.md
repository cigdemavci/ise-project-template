# Architecture alternatives — v2.0 (candidate) — ise-project-template

**Version:** 2.0-candidate · **Date:** 2027-01-01 · **Status:** proposed / not implemented or approved. Supersession: none. Existing [architecture views](ARCHITECTURE_VIEWS.md), [code gap](ARCHITECTURE_CODE_GAP.md), [patterns](PATTERN_USAGE_AND_OPPORTUNITIES.md), [quality model](QUALITY_MODEL.md) and [quality-driven design](QUALITY_DRIVEN_ARCHITECTURE.md) retained. 
**Baseline:** [source revision `b8e5d685b02a`](https://github.com/cigdemavci/ise-project-template/tree/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c) · **Gap orientation:** Kod önde — as-built eksik.

## 1. Architecture decision drivers

- Scope and current evidence: 19 kaynak adayı; `src/example_module.py`, `scripts/check_setup.py`, `scripts/classify_risk.py`, `scripts/check_approvals.py`.
- Observed mechanisms (not verified pattern conformance): DT23: check_setup/classify_risk/check_approvals ayrı script; DT18: evaluate_approvals
- Current gap: check_setup, classify_changes ve evaluate_approvals altyapısı var; aday ScaffoldGenerator tek süreçte CI approval/risk ayrımını yansıtmıyor.
- Pattern-driven opportunity: CI onayı, risk ve artifact manifest; agent workflow ancak agent rolü varsa.
- Actor: ProjectOwner; core responsibility: generateScaffold; no unapproved scope/deployment or side effect.

## 2. Alternative B — Repository-local CI template

**Strategy:** retain and refine the smallest executable scope (or build its first vertical slice), with candidate logical decomposition.

```mermaid
flowchart LR
    N0["Template generator"]
    N1["setup verifier"]
    N2["risk classifier"]
    N3["approvals gate"]
    N4["evidence manifest"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N1 -. invalid or unknown .-> X["Explicit blocked or unavailable"]
    X --> R["Scoped evidence / review record"]
    N4 --> R
```

| Responsibility / component | Boundary and migration note |
|---|---|
| Template generator | Accept only scoped ProjectParameters; explicit input/schema validation. |
| setup verifier | Pass versioned data to risk classifier; isolate errors and do not bypass validation. |
| risk classifier | Pass versioned data to approvals gate; isolate errors and do not bypass validation. |
| approvals gate | Pass versioned data to evidence manifest; isolate errors and do not bypass validation. |
| evidence manifest | Return GeneratedScaffold with status, rationale and GenerationManifest reference; no unapproved external action. |

- Pattern candidates or existing mechanisms to strengthen: [DT23 Modular Boundaries / Değişimi kapsülleme](https://docs.google.com/document/d/1hAjnrkXDN83bqnRV-EYSn1MT95XjR_e4tEUNcM3WIrQ/edit#heading=h.5dg4mhrrdb8d); [DT18 Policy Enforcement / Politikayı uygulatma](https://docs.google.com/document/d/1hAjnrkXDN83bqnRV-EYSn1MT95XjR_e4tEUNcM3WIrQ/edit#heading=h.jt3o8z2k5dvc); [AP-15 Human-Governed Engineering Workflow](https://github.com/cigdemavci/agentic-pattern-library/blob/main/patterns/architecture/AP-15-human-governed-engineering-workflow/README.md); [DP-23 Evidence-Based Acceptance](https://github.com/cigdemavci/agentic-pattern-library/blob/main/patterns/design/DP-23-evidence-based-acceptance/README.md); [DT29 Append-Only Provenance / Karar kökenini koruma](https://docs.google.com/document/d/1hAjnrkXDN83bqnRV-EYSn1MT95XjR_e4tEUNcM3WIrQ/edit#heading=h.vh5d6b3detbt).
- Change from existing code: Mevcut modüller ve gözlemlenen işlevleri koru; Script/CI ve approval sözleşmelerini gerçek workflow grafiğine yerleştir; template bootstrap e2e.
- Expected benefit: lower change and operational cost; explicit local contracts / evidence, simpler testing. Limit: shared failure/resource boundary and possibly limited concurrency; no new SLA inferred.

## 3. Alternative C — Shared reusable workflow catalogue

**Strategy:** separate the specific responsibility or execution/verification boundary that B cannot independently satisfy, without automatically introducing microservices or real-world control.

```mermaid
flowchart LR
    N0["Repository event"]
    N1["pinned reusable workflow"]
    N2["project-local policy adapter"]
    N3["signed-off report"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N1 -. invalid or unknown .-> X["Explicit blocked or unavailable"]
    X --> R["Scoped evidence / review record"]
    N3 --> R
```

| Responsibility / component | Interface / separation |
|---|---|
| Repository event | Own scoped input handoff and versioned identity, reject missing authority. |
| pinned reusable workflow | Handoff to project-local policy adapter using typed/versioned contract; record failure or unknown with correlation. |
| project-local policy adapter | Handoff to signed-off report using typed/versioned contract; record failure or unknown with correlation. |
| signed-off report | Expose only scoped output and evidence; no implied external execution. |

- Pattern candidates: [AP-15 Human-Governed Engineering Workflow](https://github.com/cigdemavci/agentic-pattern-library/blob/main/patterns/architecture/AP-15-human-governed-engineering-workflow/README.md); [DP-23 Evidence-Based Acceptance](https://github.com/cigdemavci/agentic-pattern-library/blob/main/patterns/design/DP-23-evidence-based-acceptance/README.md); [DT29 Append-Only Provenance / Karar kökenini koruma](https://docs.google.com/document/d/1hAjnrkXDN83bqnRV-EYSn1MT95XjR_e4tEUNcM3WIrQ/edit#heading=h.vh5d6b3detbt); [DT23 Modular Boundaries / Değişimi kapsülleme](https://docs.google.com/document/d/1hAjnrkXDN83bqnRV-EYSn1MT95XjR_e4tEUNcM3WIrQ/edit#heading=h.5dg4mhrrdb8d); [DT24 Adapters / Teknoloji bağımlılığını sınırda tutma](https://docs.google.com/document/d/1hAjnrkXDN83bqnRV-EYSn1MT95XjR_e4tEUNcM3WIrQ/edit#heading=h.aouoev8y6rtb).
- Change: create the C boundary alongside existing B-equivalent behavior; compare outputs and failure behavior on matched cases. As a local alternative, use separately testable modules/artifacts rather than inventing a network.
- Selection trigger: Only with multiple repos sharing controlled CI; keep repo-specific authority.
- Main trade-off: extra adapter, build/verification or duplicated artifact-management cost; measure parity and maintenance overhead.

## 4. Interface and data contracts (candidate)

ProjectParameters (schemaVersion, inputId, scope, sourceRevision and domain-specific payload) → GeneratedScaffold (status, reason, sourceRevision, inputId, domain result or explicit UNKNOWN) → GenerationManifest (runId, revision, decision/evidence references; no raw sensitive values). Existing actual DTOs take precedence; names are candidate roles.

Boundary rules:
- Validate `ProjectParameters` before invoking `ScaffoldGenerator` or its replacement; invalid/unknown is explicit.
- Keep domain rules and `TemplateValidator` review/constraint decisions distinguishable; no bypass in B or C.
- Existing source symbols and actual field names are authoritative until a reviewed contract migration. C messages are idempotent **if** replay or retries are in scope; do not infer remote delivery from local state.
- No new external network, control plane, paid provider or sensitive source is assumed.
- Run/input ve revision manifestini kaydet; failure sonrası aynı immutable config üzerinden güvenli replay veya explicit UNKNOWN. Checkpoint yalnız uzun koşum/rollback gereksinimi gösterilirse; restore testi ile hash, scope ve çıktı bütünlüğü doğrulansın.

## 5. Quality attribute scenario comparison

| Existing ASR chain | Requirement | Acceptance scenario (same project) | Verification |
|---|---|---|---|
| QA-01 compatibility | Bootstrap repeatable project controls, CI and owners from the template | Instantiate a fresh fixture; expected control files resolve without external secret exposure. | B ve C aynı fixture ile; domain çıktı eşdeğerliği; sonuçlar henüz yok. |
| QA-02 security | Enforce protected tests, trusted verifier and risk-based approvals | Inject test deletion, candidate-controlled verification and missing approval; each blocks as configured. | B ve C aynı fixture ile; hata/unknown ve sınır davranışı; sonuçlar henüz yok. |
| QA-03 reliability | Collect revision-bound CI evidence without letting a local hook substitute binding controls | Simulate local bypass and stale evidence; binding decision remains blocked or unknown. | B ve C aynı fixture ile; evidence/revision ve yan etki kontrolü; sonuçlar henüz yok. |

| Quality factor | B expected design tendency | C expected design tendency | Evidence required (no measurements yet) |
|---|---|---|---|
| Performance | Lower boundary overhead; local bottleneck may remain | Extra adapter/verification overhead; isolate hot paths if useful. | 30 synthetic event intake/routing operations; local p95 ≤500 ms excluding external CI execution, provider queue/time separately reported; relative budget ≤1.20× baseline |
| Scalability | Limited to local approved fixture/resource bounds | May improve package/content or data maintenance, not necessarily runtime scaling. | Replay 1× and 10× event burst; every unique ID receives exactly one recorded classification or explicit rejection; record queue backlog |
| Reliability | Fewer failure modes; explicit blocked/unknown | Isolation and replay possible with new failure modes; verify safe degradation and restore | 0 duplicate binding decisions or lost audit outcome in duplicate, reordered and failed-event scenarios; measure recovery lag |
| Maintainability | Minimal migration, explicit module seams | More contracts and versioning; better independent evolution if real ownership | 0 undocumented contract breaks between stages; 100% changed critical handoffs retested |
| Security | Smallest trust surface | Additional boundaries must not enlarge unapproved authority. | 0 gate bypass, unauthorized repo mutation or acceptance with stale proof in approved negative fixtures |
| Observability | Local run evidence | Correlated per-stage trace increases coverage and storage burden | 100% selected handoffs trace event ID, revision, stage, evidence and disposition; no restricted content in public reports |
| Cost | Lower operational overhead | Extra design/test/build cost; no required hosted service. | 0 unapproved remote writes or paid model requests; track minutes, workflow runs and calls per unique event; owner-approved limit |

## 6. Decision and migration

| Option | Decision |
|---|---|
| A — prior baseline | Preserve for regression reference; do not treat candidate UML as as-built implementation. |
| B — Repository-local CI template | **Recommended for first implementation/validation**, not yet selected by owner. |
| C — Shared reusable workflow catalogue | Keep as an explicit alternative with trigger; compare against B on the same fixtures and approved quality targets. |


1. Freeze source revision and approved requirements; capture input/output fixture and current test baseline if executable.
2. Build B extension/first slice in a separate change set; independently confirm component/contract links and run the 3 ASRs above plus negative cases.
3. Prototype C's unique boundary, compare B/C on same workload and authority limits; measure resource cost and recovery, reject if no material benefit.
4. Record selected architecture ADR with qualitative trade-offs and measured quality results; update UML/ICD and tests only after review.
5. Retain rollback path to prior source and confirmed artifacts; no destructive migration or automatic deployment.

**Not claimed:** this is alternative architecture derivation, not code, deployment, diagram render check, conformance certification or maturity promotion. Candidate component names are not existing class assertions. Proposed budgets referenced from quality model are provisional until baseline owner approval.
