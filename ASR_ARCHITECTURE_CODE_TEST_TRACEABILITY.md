# ASR – Architecture – Code – Test traceability — ise-project-template

Date: 2027-01-01 · **Working traceability baseline / candidate links, not verification certification**.

- Source snapshot: [aac04f03dc13391339eb8a823b11ad42aac4e188](https://github.com/cigdemavci/ise-project-template/tree/aac04f03dc13391339eb8a823b11ad42aac4e188) · [maturity assessment](ARCHITECTURE_MATURITY_ASSESSMENT_V3.md) · [candidate architecture](ARCHITECTURE_ALTERNATIVES_V2.md) · [quality comparison](ARCHITECTURE_ALTERNATIVES_QUALITY_EVALUATION_V2_1.md)
- [Requirements or research charter](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/REQUIREMENTS.md) · [quality model](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/QUALITY_MODEL.md) · [coverage policy / portfolio register](https://github.com/cigdemavci/lab-project-maturity-assessment/blob/main/13_ASR_ARCHITECTURE_CODE_TEST_TRACEABILITY_REGISTER.md)
- Current scope: AML2 aday (mevcut kapsam); selected design **B (candidate)**, component chain Template generator → setup verifier → risk classifier → approvals gate → evidence manifest. Keep previous baseline A and D where applicable separate from candidate B/C.
- Existing code candidates 19; existing test file candidates 9; new wave-1 scenarios 0; unique linked test-file paths 9.
- Source-role evidence is bounded and prior recovered-source observation; symbolic matches are tentative and file-only references explicitly unresolved.
- Source gap: check_setup, classify_changes ve evaluate_approvals altyapısı var; aday ScaffoldGenerator tek süreçte CI approval/risk ayrımını yansıtmıyor.

## 1. Coverage baseline and initial target

| Metric | Initial target (each project, no portfolio averaging) | Current reported state |
|---|---|---|
| Structural line coverage | ≥80% of owned executable production source, per applicable language | UNKNOWN — no instrumented baseline read or run in this round |
| Structural branch coverage | ≥80% per applicable instrumented language; justified reviewed N/A only if genuinely inapplicable | UNKNOWN — measure independently |
| ASR test-link planning coverage | ≥80% of applicable ASRs: at least 5/6 when all applicable (eventual complete trace) | 4/6 (66.7%) candidate or partial evidence links; NOT confirmed coverage |
| ASR verified response coverage | ≥80% initial progress goal; mandatory criteria must ALL be PASS for acceptance, including critical security/safety | UNKNOWN — no full accepted ASR measurement in current evidence |
| Critical mandatory ASR verification | 100%; no compensating average, no known FAIL or UNKNOWN for acceptance | UNKNOWN; review mandatory applicability and targets |

**No promotion:** 80% is an engineering progress threshold, not automatic release approval, AML4/5, or permission to omit mandatory requirements. Use ceil(0.8 × applicable ASRs); N/A only with rationale/reviewer. Current candidate count is not code coverage, tested coverage or independently confirmed test-to-ASR coverage. Status profile: GAP=2; CANDIDATE_EXISTING=4.

## 2. Complete ASR traceability matrix

| ASR / requirement | Target architecture (candidate role) | Observed code trace (candidate) | Test trace / execution evidence | Required verification / gap |
| --- | --- | --- | --- | --- |
| QA-01 — REQ-ISE-PROJECT-TEMPLATE-01; Compatibility / interoperability; Standard | ProjectParameters → ScaffoldGenerator → GeneratedScaffold · B candidate (not approved) | [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/src/example_module.py); [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/scripts/check_setup.py) (file-only; exact responsible symbol UNKNOWN) | No plausible named test matched in scanned scope; requires link/review or new test | AT-QA-01-01: Instantiate a fresh fixture; expected control files resolve without external secret exposure. → Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN.; current full ASR verification UNKNOWN. |
| QA-02 — REQ-ISE-PROJECT-TEMPLATE-02; Security / integrity, confidentiality or accountability; Critical-candidate | ProjectParameters → TemplateValidator → GenerationManifest · B candidate (not approved) | [`scripts/check_approvals.py :: evaluate_approvals`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/scripts/check_approvals.py) (symbol/theme match; review semantic mapping) | [`test_fails_closed_on_missing_path`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/tests/unit/test_assurance_scripts.py#L155) — CANDIDATE_EXISTING (bounded name/body static match; matching hints: miss); [`test_missing_status_check_rule_is_error`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/tests/unit/test_stochastic_eval_and_setup_check.py#L95) — CANDIDATE_EXISTING (bounded name/body static match; matching hints: miss); [`test_missing_codeowners_is_error`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/tests/unit/test_stochastic_eval_and_setup_check.py#L109) — CANDIDATE_EXISTING (bounded name/body static match; matching hints: miss) | AT-QA-02-01: Inject test deletion, candidate-controlled verification and missing approval; each blocks as configured. → Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN.; current full ASR verification UNKNOWN. |
| QA-03 — REQ-ISE-PROJECT-TEMPLATE-03; Reliability / fault tolerance or reproducibility; Standard | ScaffoldGenerator → TemplateValidator → GeneratedScaffold · B candidate (not approved) | [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/src/example_module.py); [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/scripts/check_setup.py) (file-only; exact responsible symbol UNKNOWN) | [`test_blocks_path_traversal_bypass`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/tests/unit/test_assurance_scripts.py#L159) — CANDIDATE_EXISTING (bounded name/body static match; matching hints: bypas, block); [`test_blocks_nested_env_read`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/tests/unit/test_assurance_scripts.py#L95) — CANDIDATE_EXISTING (bounded name/body static match; matching hints: block, local, decision); [`test_blocks_locked_test_write_with_relative_path`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/tests/unit/test_assurance_scripts.py#L82) — CANDIDATE_EXISTING (bounded name/body static match; matching hints: block, decision) | AT-QA-03-01: Simulate local bypass and stale evidence; binding decision remains blocked or unknown. → Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN.; current full ASR verification UNKNOWN. |
| QA-04 — REQ-ISE-PROJECT-TEMPLATE-04; Reliability / robustness; Standard | ProjectParameters → TemplateValidator → GeneratedScaffold · B candidate (not approved) | [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/src/example_module.py); [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/scripts/check_setup.py) (file-only; exact responsible symbol UNKNOWN) | [`test_rejects_negative_probability`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/tests/negative/test_negative_example.py#L12) — CANDIDATE_EXISTING (bounded name/body static match; matching hints: reject); [`test_rejects_non_positive_k`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/tests/negative/test_negative_example.py#L16) — CANDIDATE_EXISTING (bounded name/body static match; matching hints: reject); [`test_fails_closed_on_invalid_json`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/tests/unit/test_assurance_scripts.py#L121) — CANDIDATE_EXISTING (bounded name/body static match; matching hints: invalid) | AT-QA-04-01: Exercise malformed, missing and unsupported input at actual module boundary; explicit rejection/UNKNOWN and no silent false success. → Count unhandled failures and unsupported favorable outcomes: 0 in approved fixture corpus.; current full ASR verification UNKNOWN. |
| QA-05 — REQ-ISE-PROJECT-TEMPLATE-05; Maintainability / analyzability and testability; Standard | ScaffoldGenerator → GenerationManifest · B candidate (not approved) | [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/src/example_module.py); [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/scripts/check_setup.py) (file-only; exact responsible symbol UNKNOWN) | [`test_pinned_mcp_server_with_matching_hash_passes`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/tests/unit/test_d5_mcp_and_ecss_ssot.py#L34) — CANDIDATE_EXISTING (bounded name/body static match; matching hints: hash, version, command) | AT-QA-05-01: Re-run the documented scenario on a clean versioned environment; record input hash/version, command, output and verdict. → 100% of evaluated scenarios have revision and result trace; reproducibility observed or agreed stochastic tolerance.; current full ASR verification UNKNOWN. |
| QA-06 — Derived quality objective; owner sets target; Performance efficiency / time and resource behavior; Standard | ScaffoldGenerator → GeneratedScaffold → GenerationManifest · B candidate (not approved) | [`src/example_module.py`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/src/example_module.py); [`scripts/check_setup.py`](https://github.com/cigdemavci/ise-project-template/blob/aac04f03dc13391339eb8a823b11ad42aac4e188/scripts/check_setup.py) (file-only; exact responsible symbol UNKNOWN) | No plausible named test matched in scanned scope; requires link/review or new test | AT-QA-06-01: On a representative declared workload, record latency/runtime (including distribution when appropriate), memory and input size; compare baseline to candidate. → Baseline measured first; numerical budget/degradation tolerance owner-approved before gate; current limit TBD.; current full ASR verification UNKNOWN. |

Status vocabulary: CANDIDATE_EXISTING = test name/body matched the scenario (first 250 lines sampled), no executed verdict asserted; PASS/FAIL_SUBSCENARIO = previous wave-1 observed test verdict, does not certify entire ASR; BLOCKED/NOT_RUN = authored but not run; GAP = no plausible test link from bounded scan; DESIGN_ONLY = implementation not detected. Multiple links may have mixed statuses. FAIL_SUBSCENARIO takes precedence in row summary. Candidate matches require engineering review; a missing tentative match is not proof no test exists. All full ASRs are UNKNOWN until evidence and target are approved.

## 3. ASR test completion backlog — executable test definitions to review

### AT-QA-01-01 — Compatibility / interoperability

- Requirement/criterion: REQ-ISE-PROJECT-TEMPLATE-01 / QA-01. Stimulus: Instantiate a fresh fixture; expected control files resolve without external secret exposure.
- Oracle/response measure: Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN.
- Fixture: independently defined expected result(s) for the stated scenario; retain input, seed/configuration, source + architecture revisions. Include nominal and relevant boundary/negative cases; for analysis-only or human criteria use appropriate reviewed evidence rather than an artificial unit assertion.
- Current evidence: GAP; file-only source pointer. Write and execute this scenario (after implementation/approved applicability where needed).
- Exit: approved target met with raw artifact, independent review; failure or missing evidence cannot certify the full ASR.

### AT-QA-02-01 — Security / integrity, confidentiality or accountability

- Requirement/criterion: REQ-ISE-PROJECT-TEMPLATE-02 / QA-02. Stimulus: Inject test deletion, candidate-controlled verification and missing approval; each blocks as configured.
- Oracle/response measure: Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN.
- Fixture: independently defined expected result(s) for the stated scenario; retain input, seed/configuration, source + architecture revisions. Include nominal and relevant boundary/negative cases; for analysis-only or human criteria use appropriate reviewed evidence rather than an artificial unit assertion.
- Current evidence: CANDIDATE_EXISTING; tentative symbol match. Review linked tests against full oracle, extend where subscenario or static sample is insufficient.
- Exit: approved target met with raw artifact, independent review; failure or missing evidence cannot certify the full ASR.

### AT-QA-03-01 — Reliability / fault tolerance or reproducibility

- Requirement/criterion: REQ-ISE-PROJECT-TEMPLATE-03 / QA-03. Stimulus: Simulate local bypass and stale evidence; binding decision remains blocked or unknown.
- Oracle/response measure: Every mandatory fixture meets the stated expected outcome; violations = 0; absent evidence = UNKNOWN.
- Fixture: independently defined expected result(s) for the stated scenario; retain input, seed/configuration, source + architecture revisions. Include nominal and relevant boundary/negative cases; for analysis-only or human criteria use appropriate reviewed evidence rather than an artificial unit assertion.
- Current evidence: CANDIDATE_EXISTING; file-only source pointer. Review linked tests against full oracle, extend where subscenario or static sample is insufficient.
- Exit: approved target met with raw artifact, independent review; failure or missing evidence cannot certify the full ASR.

### AT-QA-04-01 — Reliability / robustness

- Requirement/criterion: REQ-ISE-PROJECT-TEMPLATE-04 / QA-04. Stimulus: Exercise malformed, missing and unsupported input at actual module boundary; explicit rejection/UNKNOWN and no silent false success.
- Oracle/response measure: Count unhandled failures and unsupported favorable outcomes: 0 in approved fixture corpus.
- Fixture: independently defined expected result(s) for the stated scenario; retain input, seed/configuration, source + architecture revisions. Include malformed, missing and unsupported inputs with explicit reject/UNKNOWN.
- Current evidence: CANDIDATE_EXISTING; file-only source pointer. Review linked tests against full oracle, extend where subscenario or static sample is insufficient.
- Exit: approved target met with raw artifact, independent review; failure or missing evidence cannot certify the full ASR.

### AT-QA-05-01 — Maintainability / analyzability and testability

- Requirement/criterion: REQ-ISE-PROJECT-TEMPLATE-05 / QA-05. Stimulus: Re-run the documented scenario on a clean versioned environment; record input hash/version, command, output and verdict.
- Oracle/response measure: 100% of evaluated scenarios have revision and result trace; reproducibility observed or agreed stochastic tolerance.
- Fixture: independently defined expected result(s) for the stated scenario; retain input, seed/configuration, source + architecture revisions. Repeat unchanged inputs in clean environment; compare artifacts and revision trace.
- Current evidence: CANDIDATE_EXISTING; file-only source pointer. Review linked tests against full oracle, extend where subscenario or static sample is insufficient.
- Exit: approved target met with raw artifact, independent review; failure or missing evidence cannot certify the full ASR.

### AT-QA-06-01 — Performance efficiency / time and resource behavior

- Requirement/criterion: Derived quality objective; owner sets target / QA-06. Stimulus: On a representative declared workload, record latency/runtime (including distribution when appropriate), memory and input size; compare baseline to candidate.
- Oracle/response measure: Baseline measured first; numerical budget/degradation tolerance owner-approved before gate; current limit TBD.
- Fixture: independently defined expected result(s) for the stated scenario; retain input, seed/configuration, source + architecture revisions. Measure representative workload at approved budget; no fabricated numeric threshold.
- Current evidence: GAP; file-only source pointer. Write and execute this scenario (after implementation/approved applicability where needed).
- Exit: approved target met with raw artifact, independent review; failure or missing evidence cannot certify the full ASR.

## 4. Measurement protocol

- **Python:** coverage.py: coverage run --branch -m pytest (or -m unittest discover -s tests for unittest); coverage json -o coverage-python.json. Configure source to the owned package(s) and measure unexecuted files; do not instrument dependencies.

- Freeze source/architecture and requirements SHA; list in-scope production files/modules and explicit reviewed exclusions (test code, generated/vendor code, build output; never exclude untested owned critical code). Use instrumentation of actual production modules; static checks and extracted VM functions do not demonstrate whole-program structural coverage.
- Compute line and branch separately: covered / coverable × 100 from raw instrumentation. Multi-language projects must meet 80% in each applicable language, not average. Report totals and numerator; no tool output / zero denominator = UNKNOWN (or independently justified N/A), never 100%.
- ASR link coverage = reviewed applicable ASRs with an actual trace to an adequate test/analysis plan divided by applicable ASRs. Verified ASR coverage = fully satisfied approved applicable ASRs divided by applicable ASRs. Record PASS/FAIL/UNKNOWN/N/A and evidence paths; links alone are not verification.
- Store reproducible command, environment, fixture, revision, report, target/actual, independent reviewer and open deviations. Run negative and boundary fixtures in addition to line/branch coverage; no reduction of failing assertions to meet 80%.
- Target register and evidence gate in central project. This MD does not alter source, write missing tests, run tests or change CI; next iteration fills/executes test gaps and captures instrumented reports.
