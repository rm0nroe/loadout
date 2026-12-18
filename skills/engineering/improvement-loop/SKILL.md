---
name: improvement-loop
description: Iteratively improve a product, workflow or codebase one measurable capability at a time. Use when asked to identify gaps, implement improvements and recheck results across iterations.
---

# Improve one capability at a time

Establish the user’s objective, constraints, stopping condition and permitted actions. Use one running record in the conversation with the iteration, selected gap, baseline, result and remaining work. Identify the available evidence and the project’s own build, test and review commands from its instructions, configuration and existing workflows. Use supplied examples for planning when no workspace is available. No specific language, tracker, network service, persistent file or other skill is required.

1. **Research.** Inspect current behavior, user evidence and any relevant requirements. Distinguish observations from guesses. Rank gaps by user impact, confidence and effort. Choose one within scope. Record a reproducible baseline and what success means.
2. **Design.** Compare the smallest viable change with reuse, doing nothing and any materially different alternative. Consider failure modes, cost, maintenance and reversibility against the same success criteria.
3. **Challenge.** Make the strongest case against the preferred approach. Look for evidence it would break existing behavior or solve the wrong problem. Record the decision and trade-off inline. A single agent can do both passes. Delegate only when explicitly requested and supported.
4. **Plan.** Identify the exact changes, checks and recovery path. Honor existing authorization. If the user requested an assessment only, stop with the plan. If permissions, evidence or tooling are missing, report the boundary before any dependent change.
5. **Implement.** Change only the selected capability. Preserve unrelated work. Prefer existing conventions and dependencies. Update affected documentation when behavior changes.
6. **Validate.** Repeat the baseline check and compare observed results. Run the applicable regression checks defined by this project. For a non-code workflow, replay a representative example and an edge case. A proposed test is not a passing result. If validation fails, resolve it within scope or stop with the failing evidence. Never start another improvement on top of an unresolved failure.
7. **Decide.** Separate local validation from release. Commit, publish, merge, deploy or contact others only when authorized for that action. Refresh the evidence and re-rank remaining gaps. Continue only while another improvement materially advances the stated objective and fits the authorized scope and budget.

Stop when the target is met, no meaningful gap remains, a constraint blocks progress, the requested limit is reached or a pass makes no measurable progress. If no scope beyond exploration was given, return the highest-value next step. Do not expand the objective just to keep iterating.

Finish with the before and after evidence for each completed iteration, affected artifacts, failed or skipped checks, actual release state and any remaining decision.
