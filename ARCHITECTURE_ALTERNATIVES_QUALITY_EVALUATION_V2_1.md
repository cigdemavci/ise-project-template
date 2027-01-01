# Architecture alternatives quality evaluation — v2.1 decision support — ise-project-template

Date: 2027-01-01 · Status: **provisional design evaluation / not an approved ADR**. Current quality model at [e54d658f975d](https://github.com/cigdemavci/ise-project-template/blob/e54d658f975d90e599b8e64b30f4ea5118080b27/QUALITY_MODEL.md). [Candidate design v2](ARCHITECTURE_ALTERNATIVES_V2.md) · [Quality model](QUALITY_MODEL.md) · [Code-gap evidence](ARCHITECTURE_CODE_GAP.md) · [Pattern analysis](PATTERN_USAGE_AND_OPPORTUNITIES.md).

## 1. Decision and comparison

**Recommended candidate: B — Repository-local CI template.**

Rationale (decisive ASRs): QA-01 (Compatibility / interoperability): Repo-local bootstrap matches template installation; QA-02 (Security / integrity, confidentiality or accountability): Local CI/risk/approval gate retains repository authority

B offers the smallest scope consistent with the existing project requirements, retaining direct mechanisms instead of unnecessary architectural commitments. For any C-favored criterion, borrow the relevant mechanism/role or revise B before approval; criteria cannot be waived by lower cost.

| Alternative | Design suitability for current project | Main strengths | Main weaknesses / blocking uncertainties | Decision |
|---|---|---|---|---|
| A — prior baseline | Observed source structure / partial evidence; design–code gap open | 19 source candidate files, 9 test candidate files; check_setup, classify_changes ve evaluate_approvals altyapısı var; aday ScaffoldGenerator tek süreçte CI approval/risk ayrımını yansıtmıyor. | Missing current matched test/quality evidence; no automatic carryover of old results | Preserve / reference |
| B — Repository-local CI template | Preferred for current scope | QA-01, QA-02, QA-04, QA-06; Template generator > setup verifier > risk classifier > approvals gate > evidence manifest | QA-03; no measured quality result | Propose B |
| C — Shared reusable workflow catalogue | Conditional alternative | QA-03; Repository event > pinned reusable workflow > project-local policy adapter > signed-off report | QA-01, QA-02, QA-04, QA-06; extra boundaries/compatibility and operational cost if deployed | Retain conditionally |


**When to reopen choice:** Only with multiple repos sharing controlled CI; keep repo-specific authority. If C uniquely satisfies a mandatory criterion on matched evidence, choose C instead of B.

## 2. Complete project quality-model comparison

Method: **B stronger / C stronger / Comparable** denotes expected design suitability for the particular criterion, not PASS or FAIL. Quality model targets below are transcribed from this project. A is the actual/pre-existing baseline, not assumed compliant; D is the distinct prior target where present. No equal weights, numeric utility score or compensating average assigned. Missing evidence = UNKNOWN. If any mandatory criterion fails, the candidate is not eligible; if unknown, decision remains provisional. 

| Criterion / quality characteristic | Scenario / evidence required | Proposed target / method | A (prior baseline) | B vs C expected fit and explanation | Verification status |
|---|---|---|---|---|---|
| QA-01 — Compatibility / interoperability | Instantiate a fresh fixture; expected control files resolve without external secret exposure. | Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN. | Sampled code / unverified | **B stronger** — Repo-local bootstrap matches template installation | A/B/C: UNKNOWN (not executed) |
| QA-02 — Security / integrity, confidentiality or accountability | Inject test deletion, candidate-controlled verification and missing approval; each blocks as configured. | Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN. | Sampled code / unverified | **B stronger** — Local CI/risk/approval gate retains repository authority | A/B/C: UNKNOWN (not executed) |
| QA-03 — Reliability / fault tolerance or reproducibility | Simulate local bypass and stale evidence; binding decision remains blocked or unknown. | Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN. | Sampled code / unverified | **C stronger** — Shared pinned workflows support reuse across repos, but ownership and evidence may drift | A/B/C: UNKNOWN (not executed) |
| QA-04 — Reliability / robustness | Exercise malformed, missing and unsupported input at actual module boundary; explicit rejection/UNKNOWN and no silent false success. | Count unhandled failures and unsupported favorable outcomes: 0 in approved fixture corpus. | Sampled code / unverified | **B stronger** — Fewer failure boundaries and easier explicit reject/UNKNOWN in setup verifier; C adds independent isolation but new handoff/timeout cases. | A/B/C: UNKNOWN (not executed) |
| QA-05 — Maintainability / analyzability and testability | Re-run the documented scenario on a clean versioned environment; record input hash/version, command, output and verdict. | 100% of evaluated scenarios have revision and result trace; reproducibility observed or agreed stochastic tolerance. | Sampled code / unverified | **Comparable / no clear advantage** — Both can retain revision/run manifest; B has fewer artifacts, C separates evidence per project-local policy adapter → signed-off report and needs parity. | A/B/C: UNKNOWN (not executed) |
| QA-06 — Performance efficiency / time and resource behavior | On a representative declared workload, record latency/runtime (including distribution when appropriate), memory and input size; compare baseline to candidate. | Baseline measured first; numerical budget/degradation tolerance owner-approved before gate; current limit TBD. | Sampled code / unverified | **B stronger** — Lower integration overhead expected for Repository-local CI template; C may improve workload-specific capacity if Only with multiple repos sharing controlled CI; keep repo-specific authority. | A/B/C: UNKNOWN (not executed) |

Source evidence for A: [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/src/example_module.py), [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/check_setup.py), [`scripts/classify_risk.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/classify_risk.py), [`scripts/check_approvals.py`](https://github.com/cigdemavci/ise-project-template/blob/b8e5d685b02ab69ee57d79b9909c3ca052c68c2c/scripts/check_approvals.py). 

## 3. Additional architecture trade-off lens (non-compensatory)

The prior quality-driven architecture extends the project model with seven factor chains; targets remain provisional and do not replace the model above.

| Factor | B tendency | C tendency | Design preference / evidence needed |
|---|---|---|---|
| Performance | Lower local handoff overhead expected; bottleneck unknown | Extra contracts, possible independent scheduling or verification; benefit unmeasured | B unless matched evidence shows C improvement. 30 synthetic event intake/routing operations; local p95 ≤500 ms excluding external CI execution, provider queue/time separately reported; relative budget ≤1.20× baseline |
| Scalability | Bounded local workload | More independent boundaries only if required; no assumed capacity | C if selection trigger and resource limits measured. Replay 1× and 10× event burst; every unique ID receives exactly one recorded classification or explicit rejection; record queue backlog |
| Reliability/recovery | Fewer interacting failure modes; local replay/restore | More isolation possible, more failure and recovery paths | Compare failure, integrity, replay and recovery; no measured RTO/RPO. 0 duplicate binding decisions or lost audit outcome in duplicate, reordered and failed-event scenarios; measure recovery lag |
| Maintainability | Small migration and actual module fit | Independent evolution if ownership different; extra contract versioning | B for small scope; C with ownership/evidence need. 0 undocumented contract breaks between stages; 100% changed critical handoffs retested |
| Security/safety | Smaller attack/data surface | Clearer role/trust separation if enforced; more interfaces | Mandatory authorization/no side effects and data minimization before trade-off. 0 gate bypass, unauthorized repo mutation or acceptance with stale proof in approved negative fixtures |
| Observability | Local scoped manifest/evidence | Correlated per-stage evidence with more storage/review | C where explicit independence/value; both need revision trace. 100% selected handoffs trace event ID, revision, stage, evidence and disposition; no restricted content in public reports |
| Cost/resource | Lower integration burden | Added adapter, review or deployment effort | B unless measurable quality gain warrants cost; 0 unapproved remote writes or paid model requests; track minutes, workflow runs and calls per unique event; owner-approved limit |

## 4. Selection gate and acceptance plan

1. Record owner-approved scenario and target thresholds at source revision; explicit applicability/N/A and required boundaries. For each quality row execute both feasible alternative slices with matched fixture and environment, preserve failure and evidence.
2. Test all mandatory scenarios first (including malformed, unknown, stale, denied and unavailable cases). Any failure or missing mandatory proof blocks final ADR and maturity promotion. Do not average security/safety against performance.
3. Compare latency/resource, complexity, traceability and recovery using the same scope and stage. Check rollback/replay integrity after failure; stateful operational scope requires approved recovery objectives and isolated restore evaluation. No live destructive operation.
4. If C is selected, verify its distinct boundary before remote deployment. If B cannot satisfy a C-favored mandatory criterion, incorporate the mechanism or choose C. Retain baseline A, alternative D where applicable, and change control.
5. Record accepted/rejected rationale and independent review, measured evidence references, owner approval and unresolved risks in a new ADR; until then **candidate only**.

**Limits:** Comparative judgments use current source samples and architectural descriptions, not new execution, measured results or verified conformance. Baseline quality scenarios remain unchanged; design preference is not architecture maturity.
