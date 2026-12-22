# CR-OPS-001 — ISE Project Template v4.0 proposal

**Baseline:** main at 34f3c3c1a63a905276391e9f2d6fc64540e8c2aa (README v3.4 controls) → **v4.0 target**, not a released version. **Date:** 2026-12-22. **Scope:** documentation/specification only. Human review pending.

| Area | Before (observed) | Proposed change | Reference / status |
|---|---|---|---|
| CI | Existing unittest + assurance gates | Required project test adapters, evidence and zero-test fail-closed | [R01–R02](../specs/SPEC-OPS-001-integrated-delivery.md#requirement--process--acceptance-test-matrix); pending implementation |
| Build/artifact | No end-to-end promotion in inspected workflow | Build once, digest, SBOM, provenance | [R03](../specs/SPEC-OPS-001-integrated-delivery.md#requirement--process--acceptance-test-matrix); pending |
| Staging | No staged delivery in inspected workflow | Disposable isolated stage, digest match, smoke/E2E | R04; pending |
| Release/recovery | Existing assurance and incident policy | Risk-based human gate, same digest promotion, health check and rollback drill | R05–R07; pending |
| DevSecOps | Existing source scanners | Artifact/exception checks and fail-closed report | R06; pending |
| ML/LLM/AgentOps | Existing pass^k and harness concepts | Model/prompt/tool/dataset manifest and continuous evaluation | R08; pending |
| ResearchOps | Existing research cases | Preregistered experiment and reproducibility evidence | R09; pending |
| AIOps/adaptive SDLC | Research concept | Read-only RCA and assurance-constrained composition | R10–R11; pending |

## Deliverables and traceability

- [SPEC-OPS-001 draft](../specs/SPEC-OPS-001-integrated-delivery.md) — requirements, negative/positive acceptance tests, rollout increments, preliminary assurance argument.
- [Process catalogue v0.2 proposal PR #18](https://github.com/cigdemavci/processes/pull/18) — 12 Ops process definitions and change record.
- [Integrated Ops R&D report v1.0](https://github.com/cigdemavci/intelligent-sdlc/blob/main/docs/research/ISE_Lab_Integrated_Ops_RD_Report_v1.0.md) — literature, gaps, hypotheses and experimental design.

## Verification state

This PR introduces a reviewed-by-author documentation proposal only. Independent tests have not yet been authored/run, no GitHub environment feature has been verified for the specific target, no high-risk approval has been recorded, and no deployment/workflow/security code has been changed. Existing assurance policy is preserved. Future implementation requires separate high-risk spec acceptance, independent tests before code, GSN+defeater evidence, CODEOWNERS and per-repo enforcement verification; cannot claim v4.0 released or operational until then.
