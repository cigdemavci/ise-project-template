# Q80 / SPAMR tool qualification assessment V1 — ise-project-template

2027-01-01 · **Evidence baseline** `b7530780f51326b88d0c29abd4a8b98c03d9520c` (main). [Q80 SPAMR plan](https://github.com/cigdemavci/lab-project-maturity-assessment/blob/main/16_Q80_SPAMR_PRE_COMPLETION_ASSURANCE_PLAN.md) · [portfolio register](https://github.com/cigdemavci/lab-project-maturity-assessment/blob/main/18_Q80_TOOL_QUALIFICATION_PORTFOLIO_REGISTER.md) · [upstream defects](https://github.com/cigdemavci/lab-project-maturity-assessment/blob/main/17_Q80_SPAMR_TOOL_DEFECT_INTELLIGENCE_REGISTER.md).

**Scope:** Implementation observed. Sources: fresh Git tree and 184 fetched manifest/config/README documents portfolio-wide; previous selected code SHA compared with current Git tree (all 109 unchanged). Direct declarations do not prove resolved installation; local environment separate from deployment; no full GitHub CI log capture or transitive SBOM. Workflow tags, README claims and ranges not exact versions. Test fixture results are narrow shared local evidence, not per-project full pipeline qualification or permission to release.

## 1. Tool and version inventory

| Tool / dependency | Version / selector | Evidence class | Revision-pinned evidence |
|---|---|---|---|
| ci-runner | ubuntu-latest | runner label; runner image not resolved | [.github/workflows/assurance-gates.yml:26](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/assurance-gates.yml#L26) |
| actions/checkout | v4 | floating reference; CI action or reused workflow | [.github/workflows/assurance-gates.yml:29](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/assurance-gates.yml#L29) |
| actions/setup-python | v5 | floating reference; CI action or reused workflow | [.github/workflows/assurance-gates.yml:34](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/assurance-gates.yml#L34) |
| python | 3.12 | CI version selector; not exact observed execution | [.github/workflows/assurance-gates.yml:36](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/assurance-gates.yml#L36) |
| actions/upload-artifact | v4 | floating reference; CI action or reused workflow | [.github/workflows/assurance-gates.yml:195](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/assurance-gates.yml#L195) |
| ruff | ==0.17.6 | exact declared; CI command | [.github/workflows/assurance-gates.yml:216](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/assurance-gates.yml#L216) |
| semgrep | ==1.188.0 | exact declared; CI command | [.github/workflows/assurance-gates.yml:216](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/assurance-gates.yml#L216) |
| pip | UNPINNED | command/invocation;  | [.github/workflows/assurance-gates.yml:216](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/assurance-gates.yml#L216) |
| ruff | UNPINNED | command/invocation; CI command | [.github/workflows/assurance-gates.yml:219](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/assurance-gates.yml#L219) |
| ci-runner | ubuntu-latest | runner label; runner image not resolved | [.github/workflows/reusable-assurance-gates.yml:54](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/reusable-assurance-gates.yml#L54) |
| actions/checkout | v4 | floating reference; CI action or reused workflow | [.github/workflows/reusable-assurance-gates.yml:57](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/reusable-assurance-gates.yml#L57) |
| actions/setup-python | v5 | floating reference; CI action or reused workflow | [.github/workflows/reusable-assurance-gates.yml:70](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/reusable-assurance-gates.yml#L70) |
| python | DYNAMIC | CI version selector; not exact observed execution | [.github/workflows/reusable-assurance-gates.yml:72](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/reusable-assurance-gates.yml#L72) |
| actions/upload-artifact | v4 | floating reference; CI action or reused workflow | [.github/workflows/reusable-assurance-gates.yml:222](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/reusable-assurance-gates.yml#L222) |
| ci-runner | ubuntu-latest | runner label; runner image not resolved | [.github/workflows/scheduled-audits.yml:24](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/scheduled-audits.yml#L24) |
| actions/checkout | v4 | floating reference; CI action or reused workflow | [.github/workflows/scheduled-audits.yml:26](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/scheduled-audits.yml#L26) |
| actions/setup-python | v5 | floating reference; CI action or reused workflow | [.github/workflows/scheduled-audits.yml:29](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/scheduled-audits.yml#L29) |
| python | 3.12 | CI version selector; not exact observed execution | [.github/workflows/scheduled-audits.yml:31](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/scheduled-audits.yml#L31) |
| ci-runner | ubuntu-latest | runner label; runner image not resolved | [.github/workflows/approval-gate.yml:31](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/approval-gate.yml#L31) |
| actions/checkout | v4 | floating reference; CI action or reused workflow | [.github/workflows/approval-gate.yml:34](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/approval-gate.yml#L34) |
| actions/setup-python | v5 | floating reference; CI action or reused workflow | [.github/workflows/approval-gate.yml:40](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/approval-gate.yml#L40) |
| python | 3.12 | CI version selector; not exact observed execution | [.github/workflows/approval-gate.yml:42](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/approval-gate.yml#L42) |
| ci-runner | ubuntu-latest | runner label; runner image not resolved | [.github/workflows/setup-check.yml:21](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/setup-check.yml#L21) |
| actions/checkout | v4 | floating reference; CI action or reused workflow | [.github/workflows/setup-check.yml:23](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/setup-check.yml#L23) |
| actions/setup-python | v5 | floating reference; CI action or reused workflow | [.github/workflows/setup-check.yml:24](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/setup-check.yml#L24) |
| python | 3.12 | CI version selector; not exact observed execution | [.github/workflows/setup-check.yml:26](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/.github/workflows/setup-check.yml#L26) |
| python | 3.12.16 (local V2/qualification execution) | local observed; V2 suite runner; not target CI pin | [tests/test_architecture_contracts_v2.py](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/tests/test_architecture_contracts_v2.py) |
| unittest | CPython 3.12.16 (local V2/qualification execution) | local observed; actual V2 runner | [tests/test_architecture_contracts_v2.py](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/tests/test_architecture_contracts_v2.py) |
| unittest | UNKNOWN (test source candidate) | test source candidate;  | [tests/unit/test_egs_cc_profile.py](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/tests/unit/test_egs_cc_profile.py) |
| pytest | UNKNOWN (test source candidate) | test source candidate;  | [tests/unit/test_week2_and_research_scripts.py](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/tests/unit/test_week2_and_research_scripts.py) |
| git | 2.56.1 (local qualification only) | development tool; GitHub tree inventory exact commit; no production Git pin | [ASR_ARCHITECTURE_CODE_TEST_TRACEABILITY.md](https://github.com/cigdemavci/ise-project-template/blob/b7530780f51326b88d0c29abd4a8b98c03d9520c/ASR_ARCHITECTURE_CODE_TEST_TRACEABILITY.md) |

## 2. Known defect and limitation applicability

| Tool | Published record | Local / declared version relation, feature and qualification disposition |
|---|---|---|
| actions/checkout | [TBUG-028](https://github.com/actions/checkout/issues/2401) | v4 SHA 34e1148 reported wrong checkout, not independently reproduced; actual v4 tag resolution unknown; check expected repo + HEAD; review exact resolved version, execution mode and feature before applicability decision |
| actions/setup-python | [TLIM-029](https://github.com/actions/setup-python/issues/813) | v5.0.0/macOS Python>=3.11 cache report; not proof for Linux; verify environment and cache; review exact resolved version, execution mode and feature before applicability decision |
| python | [TBUG-018](https://github.com/python/cpython/issues/136442) | unittest setup exception classification; exact local 3.12.16 confirmed, other runtime selectors unresolved; review exact resolved version, execution mode and feature before applicability decision |
| ruff | [TBUG-002](https://github.com/astral-sh/ruff/issues/14772) | 0.8.1 reported; pinned 0.17.6/0.16.9 not proven affected; actual rule-specific regression required; review exact resolved version, execution mode and feature before applicability decision |
| semgrep | [TBUG-007](https://github.com/semgrep/semgrep/issues/10984) | 1.120.1 regex sink modeling report; pinned 1.188.0 version differs, rule pack qualification needed; review exact resolved version, execution mode and feature before applicability decision |
| unittest | [TBUG-018](https://github.com/python/cpython/issues/136442) | TQ-UT-02 FAIL on local 3.12.16; setup error not false PASS but no-tests exit 5 must not be whitelisted; local V2 runner exposure to exit-code classification; project issue not established |
| pytest | [TBUG-017](https://github.com/pytest-dev/pytest/issues/13986) | subtest summary double count; version not established, not proven for declared pin; review exact resolved version, execution mode and feature before applicability decision |
| pytest | [TBUG-024](https://github.com/pytest-dev/pytest/releases/tag/9.2.0) | 9.2.0 config path incompatible-change fix; exact pin 9.2.0 requires test config validation; review exact resolved version, execution mode and feature before applicability decision |
| git | [TBUG-023](https://github.com/git/git/blob/master/Documentation/RelNotes/2.37.0.adoc) | historical pathspec bug fixed in 2.37; local 2.56.1 not known affected by this record; review exact resolved version, execution mode and feature before applicability decision |

Other tools/dependencies not covered by the screened public records remain UNKNOWN, not free of defects or vulnerabilities. Exact CVE/advisory version and transitive reachability scan still required where applicable. Public report does not establish a local SPR/NCR.

## 3. Qualification execution evidence

| Tool / observed local version | Control ID | Local verdict | Evidence scope and portability |
|---|---|---|---|
| ci-runner | — | NOT_RUN / UNKNOWN | No executed fixture in this environment; obtain exact version and test selected feature/config |
| actions/checkout | — | NOT_RUN / UNKNOWN | No executed fixture in this environment; obtain exact version and test selected feature/config |
| actions/setup-python | — | NOT_RUN / UNKNOWN | No executed fixture in this environment; obtain exact version and test selected feature/config |
| python / 3.12.16 | TQ-PY-01 | PASS | syntax compiler only; same local V2 environment evidence, not target CI |
| actions/upload-artifact | — | NOT_RUN / UNKNOWN | No executed fixture in this environment; obtain exact version and test selected feature/config |
| ruff / not available | TQ-UNAVAILABLE | BLOCKED | not N/A; no qualification result; local candidate only, target version/config not qualified |
| semgrep / not available | TQ-UNAVAILABLE | BLOCKED | not N/A; no qualification result; local candidate only, target version/config not qualified |
| pip / 26.3 | TQ-PIP-01 | PASS | metadata lookup, not vulnerability scan; local candidate only, target version/config not qualified |
| pip / 26.3 | TQ-PIP-02 | PASS | actual pip metadata CLI; no package installation; local candidate only, target version/config not qualified |
| unittest / CPython 3.12.16 | TQ-UT-01 | PASS | assertion pass/fail; same local V2 environment evidence, not target CI |
| unittest / CPython 3.12.16 | TQ-UT-02 | FAIL | CPython #136442; classification flaw, not false PASS by itself; same local V2 environment evidence, not target CI |
| unittest / CPython 3.12.16 | TQ-UT-03 | PASS | zero collection; same local V2 environment evidence, not target CI |
| pytest / not available | TQ-UNAVAILABLE | BLOCKED | not N/A; no qualification result; local candidate only, target version/config not qualified |
| git / 2.56.1 | TQ-GIT-01 | PASS | local diff/tree path oracle, no remote operations; local candidate only, target version/config not qualified |

## 4. Completion recommendation

**HOLD / NOT FULLY QUALIFIED**. Mandatory gating tooling requires exact resolved versions, tool/config qualification and independent review; local PASS is narrow control evidence only. Local shared probes: 6 PASS, 3 BLOCKED, 1 FAIL. No configured coverage gate changed, no product test or issue closed. For blocked/unknown tool versions resolve per-project lock, CI run provenance, OS/browser/JDK build; reproduce relevant defect patterns and positive/negative/error controls, capture raw report and independent review. For local confirmed limitations, apply compensating control or pin independently validated fixed release; record impact and rerun affected measurements. See [execution log and harness](https://github.com/cigdemavci/lab-project-maturity-assessment/blob/main/tool_qualification/qualification_results.json).
