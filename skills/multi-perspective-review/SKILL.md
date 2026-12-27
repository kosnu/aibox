---
name: multi-perspective-review
description: Review an artifact when the user explicitly requests multi-perspective review, names this skill, or names multiple specialist viewpoints. Not for generic review requests.
---

# Multi Perspective Review

## Scope and coverage

Review the requested GitHub, Git or local artifact against the request or approved plan. Separate unrelated dirty and untracked work. Consult [GitHub context](references/github-context.md) for PRs and branches with PRs.

Choose [perspectives](references/perspectives.md) using the [risk budget](references/reviewer-budget.md). Delegate only when independence materially reduces risk, following the [reviewer contract](references/reviewer-contract.md).

## Main-agent checks

Regardless of delegation, inspect relevant evidence for:

- requested scope, behavior, claims, Issue criteria and prior feedback
- stale behavior, inconsistent representations, tests and local conventions
- edge cases and material performance, security, accessibility or migration risks

For each candidate identify the violated requirement, location, impact and reachable trigger. Try to disprove it with callers, guards, tests or a minimal reproduction. Compare diffs against the base to separate new or newly exposed failures from unrelated existing issues. Judge documents by their claims and requirements.

## Decision

The main agent verifies and deduplicates findings. Resolve disagreements by reproducible evidence. Drop refuted claims and distinguish unknowns from defects. Missing tests are a verification gap unless coverage is required.

Edit only when fixes were requested. Recheck the original failure and affected neighboring behavior. Obtain approval before expanding scope or behavior.

Use the [report format](references/report-format.md) for the final judgment.
