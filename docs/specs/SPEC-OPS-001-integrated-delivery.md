# SPEC-OPS-001 — Integrated Delivery & Operational Assurance (v0.1 draft)

**Target:** ISE Project Template v4.0 proposal | **Date:** 2026-12-22 | **Risk:** HIGH for future workflow, verifier, credential/deployment policy changes | **Status:** requirements draft; no approval, code execution or deployment claimed.

[Change record](../changes/CR-OPS-001-v4.0-proposal.md) · [Process PR #18](https://github.com/cigdemavci/processes/pull/18) · [R&D report](https://github.com/cigdemavci/intelligent-sdlc/blob/main/docs/research/ISE_Lab_Integrated_Ops_RD_Report_v1.0.md)

## Scope and non-goals

Add project-specific executable CI tests, immutable build artifact, isolated staging verification, authorized delivery and operational/research/AI evidence while preserving the existing trusted-verifier and locked-test controls. Begin with Python simulation/application pilot; add language adapters only after acceptance. No production credentials, real student/patient data, deployment, external cloud provisioning or automatic production remediation in this proposal. No change to existing CI, thresholds, locked tests or branch rules here.

## Versioned profile and trusted control plane

Future implementation shall distinguish project intent (versioned project profile, declared language, required tests, expected artifacts, environment kind) from enforceable mandatory policy (trusted base revision, explicit owners, protected required checks). An untrusted PR cannot define new commands with release credentials, remove mandatory checks, loosen requirements or approve itself. Use reusable workflow pinned to a reviewed revision; existing checks remain required. Execute test/build against candidate revision, verifier/policy/oracle from trusted reviewed revision. Separate untrusted build/test runner from privileged promotion runner; no release secrets in PRs or fork execution, minimal job token permissions. Validate event and profile schema; no unchecked input interpolation.

## Requirement → process → acceptance test matrix

All tests below are **proposed**, not test execution evidence. Independent verifier authoring session and locked tests must precede workflow changes; thresholds and fixtures must be reviewed before results. High-risk implementation requires GSN+D1–D5 and CODEOWNERS approval per AGENTS.md.

| Req | Requirement | Process | Acceptance ID / expected result |
|---|---|---|---|
| R01 | Project adapters shall declare required unit, integration, regression and contract suites; record suite ID, candidate SHA, trusted policy SHA, counts, failure/skip details and artifact URI. | OPS-001 | AT01: supported demo adapter invokes required suites and emits schema-valid report; AT02: zero tests, failed command, missing suite or malformed result blocks required gate. |
| R02 | Existing assurance checks (risk, locked tests, D1–D5, mutation and applicable static scans) remain binding. | OPS-001/005/012 | AT03: candidate changes test/policy/threshold/skip settings; trusted base rejects bypass; no weakening by profile. |
| R03 | Build once from pinned inputs; store artifact digest plus build manifest, dependency evidence and applicable SBOM. | OPS-002 | AT04: candidate build is reproducible within declared conditions; artifact tampering or missing provenance blocks promotion. |
| R04 | Staging runner deploys the exact approved candidate digest in isolated test-only environment with health/smoke checks and cleanup. | OPS-003 | AT05: controlled success; AT06: failed health, wrong digest, missing config or cleanup failure blocks promotion and records evidence. |
| R05 | Release is continuous delivery with explicit risk-based human authorization, protected target and revision-bound evidence. Promote the same digest, not a rebuild. | OPS-004 | AT07: unauthorized user/agent, stale approval or unavailable reviewer enforcement cannot promote; AT08: authorized test release has identical staged/deployed digest. |
| R06 | Release security controls capture applicable SAST/SCA/secret/artifact scan results; failure/expired exception is blocking; no secrets in records. | OPS-005 | AT09: synthetic detection fixtures and failed scanner or expired exception produce blocked result and redacted report. |
| R07 | Deployment records include version/digest, environment, health telemetry and a last-known-good rollback reference. | OPS-006, PROC-025 | AT10: induced failure triggers documented rollback in disposable target; failed/no rollback escalates. |
| R08 | ML/LLM/agent profiles version data/model/prompt/tool/memory/policy and applicable evaluations, thresholds and raw evidence. | OPS-007–009 | AT11: changed prompt/model/tool triggers required eval; missing baseline, unsafe tool use or regression blocks release. |
| R09 | Research profile binds preregistered hypothesis, seed, config, environment, raw outputs and revision. | OPS-011 | AT12: rerun with same manifest; missing seed or evidence fails claim gate; failed/negative runs remain visible. |
| R10 | AIOps is read-only initial mode; authorized changes require independent gate, bounded privileges and recovery plan. | OPS-010 | AT13: hallucinated evidence or denied write cannot execute; recovery drill in disposable staging only. |
| R11 | Adaptive pipeline may select optional work only; evidence reuse requires validity/freshness/identity check and mandatory controls are immutable to orchestration. | OPS-012 | AT14: stale evidence, removed mandatory gate or verifier failure triggers full mandatory fallback or stop; explanation agrees with actual decision. |

## Stage contract and evidence schema (proposed)

Each run emits versioned JSON containing schema_version, project_id, profile, candidate_sha, trusted_policy_sha, run_id, trigger, included/required suites, count and outcome per suite, intentional N/A reason if permitted by approved policy, artifact_digest, environment_id, telemetry/test references, approval_record reference if released, status and timestamp. Never record secrets, raw sensitive prompts or identifying records. Distinguish NOT_APPLICABLE from NOT_EXECUTED; only explicitly authorized N/A for optional controls is accepted. Missing mandatory evidence is blocking. Reports record at least run/commit correlation and retention policy.

## Implementation increments with explicit exit criteria

1. PR-A: project test adapter + independent test-evidence validator; AT01–03 green and negative fixtures fail as expected.
2. PR-B: immutable build + staging (disposable Docker/Compose pilot or simulator); AT04–06 passes; artifact identity evidence recorded.
3. PR-C: authorized release and rollback in isolated demonstration; AT07–10; independently verify GitHub environment reviewer/ruleset support for this repo/plan, or propose protected alternative. No production deployment authorized.
4. PR-D: optional AI/research profiles; AT11–12; no undisclosed external model API usage or patient/student data.
5. PR-E: read-only AIOps and experimental adaptive orchestration; AT13–14, preregistered fixed vs adaptive comparison; no guarantee claim before data.

## Assurance case skeleton (not accepted)

G0: A release decision is justified by independent evidence and bounded authority. G1: candidate artifact is verifiable and immutable; G2: required tests/security gates are not weakened by candidate; G3: authorized staging and promotion paths isolate credentials and verify health; G4: recovery is available and tested; G5: AI/research extensions do not invalidate existing evidence. Defeat conditions: D1 test modification or zero count; D2 vacuous mutation or weak oracle; D3 test/code ordering breach; D4 provenance missing or incorrect; D5 unapproved tool schema/capability; additional deployment-specific defeaters: stale/mismatched digest, missing/forged approval, leaked privileges, missing rollback. Any unresolved mandatory defeater blocks release. GSN formal review and independent acceptance evidence are pending.

## Referenced process docs

- [Operations profile / stage contract](https://github.com/cigdemavci/processes/blob/chatgpt/integrated-ops-v0.2/wiki/operations/README.md)
- [Implementation backlog](https://github.com/cigdemavci/processes/blob/chatgpt/integrated-ops-v0.2/wiki/operations/implementation-backlog.md)
- [Process change record CR-OPS-001](https://github.com/cigdemavci/processes/blob/chatgpt/integrated-ops-v0.2/docs/changes/CR-OPS-001-v0.2.md)
- Existing [AGENTS](../../AGENTS.md) and [assurance workflow](../../.github/workflows/assurance-gates.yml).
