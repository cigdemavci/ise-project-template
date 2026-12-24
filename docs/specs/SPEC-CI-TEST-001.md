# SPEC-CI-TEST-001 — Required test suites and automatic regression

Status: proposed, 2026-12-24. High-risk CI change; independent CODEOWNERS and human review required. Tracks #29.

## Requirements
- CI-01: PRs targeting main and pushes to main run independently named unit, integration and regression jobs; run all nightly at 03:17 UTC and on manual dispatch. No deploy or external service call is implied.
- CI-02: Each suite has an explicit nonempty executable test directory (`tests/unit`, `tests/integration`, `tests/regression`); missing/empty/all-skipped/failing tests fail the check. Existing test baseline remains separately executed. No fabricated tests, weakened assertions or generic success placeholders.
- CI-03: Regression cases trace a fixed defect or frozen accepted requirement/benchmark; record reproducible inputs, seed, expected outcome, failure reproduction and independent review. Include negative and boundary cases.
- CI-04: Apply repository branch protection/ruleset to require actual observed status check names for all three suites and existing assurance checks, strict branch freshness, human review and CODEOWNERS, no routine bypass. Review before enforcement; verify blocked merge on failing test and allowed merge only when all requirements pass.
- CI-05: Read-only token, no secret inheritance or real student/patient data, no protected test modifications without authorized review, no new dependency without approval. Existing requirements may be installed where necessary; pin/lock reproducibility separately.
- CI-06: Existing template safeguards remain intact. Caller uses immutable reusable-workflow commit. If required runner doesn't match an existing component, fail and tailor explicitly; conceptual projects keep adoption issues pending until implementation.
- CI-07: Stage and release deployment require separate reviewed environment and rollback policy; do not deploy automatically in this change.

## Assurance / defeaters
Claim: tests cannot report green merely because absent. Evidence: local isolated synthetic checks verified missing, empty, all-skipped and failing unittest fixtures block; passing fixture succeeds; YAML parsed and Python blocks compile. Defeaters: tests may not represent requirements; missing suite causes rollout red by design; pytest/actual GitHub runtime, cross-repo caller, exact check names and branch settings must be validated independently. Workflow edits themselves require protected review. No approval or full CI pass claimed.

## Rollout order
1. Review this spec and reusable workflow; observe CI for caller on each project.
2. Review and implement separately scoped test authoring tasks; preserve existing locked tests and baseline.
3. Enable required check contexts on main, exact names observed from Actions, keep existing rules, verify protections and record evidence.
4. Review CD/staging separately.
