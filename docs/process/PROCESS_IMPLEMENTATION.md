# Process implementation and evidence plan

**2026-12-24 | Change proposal | Approval pending**

[Process tailoring](../../PROCESS_TAILORING.md) · [Executable control manifest](../../lab_checks/control.json) · [Workflow](../../.github/workflows/lab-process-conformance.yml)

Scope: Reusable agent-assisted SDLC and assurance control plane.

Phase gate: No weakened tests, no self-approval; required checks and independent approval verified per downstream repository.

| Control / deliverable | Concrete implementation or residual gap |
|---|---|
| Governance & configuration | Issue → scope/risk review → PR → independent approval, then baseline revision. No approval inferred. |
| Requirements/design | Review selected evidence files in the manifest against scope; missing artifacts are not claimed complete. |
| Verification | Separate automated unit, integration and regression jobs selected from actual test paths; nonzero executed tests required. Regression includes full prior suites; defect-specific new cases remain to be authored. |
| Evidence & trace | CI exact commit and run, test results, reviewer decision, issue or SPR reference. File presence is not substantive validation. |
| Release/operations | No production or deployment change; staging, rollback and release acceptance when selected by phase. |
| Human approval / merge gate | Git reports protected, but required status contexts empty/off in the observed branch response. Set required check contexts shown below only after successful runs; independent review and no bypass. |

## Check contexts to verify before enforcing

- Lab process - evidence
- Lab process - unit
- Lab process - integration
- Lab process - regression

## Unclosed obligations

- Review missing selected-process evidence and open a scoped issue/SPR for each material gap; prioritize risks and dependencies.
- Add regression tests for each confirmed defect, with failing reproduction and passing fix; no historical defect is asserted by a new invariant.
- Verify actual merge enforcement in repository settings, independent human approval, and check contexts.
- For research: preserve original scope, experiment protocol, reproducible evidence and claim limits.
