---
name: repo
description: Create GitHub issues, branches, commits, or PRs when requested, including end-to-end shipping. Exclude explanations, text-only drafts, ordinary implementation and read-only review.
---

# Repo Workflow

## Mode Selection

Infer the authorized scope from `$ARGUMENTS` and the request. Read only the selected references. Questions, inspections and wording requests grant no writes.

- [issue](references/issue.md) — Draft and create one GitHub issue.
- [branch](references/branch.md) — Create and switch to a task branch.
- [commit](references/commit.md) — Stage and commit locally.
- [pr](references/pr.md) — Push and open or verify a PR. Push alone never authorizes PR creation.
- `ship` — Run branch, commit and pr in order, keeping an existing task branch. Finish at the verified PR unless more was requested.

For ship, run issue first only when explicitly requested and no existing issue satisfies the request. Otherwise use a verified related issue or derive the topic and PR from the request and diff. Never require a placeholder issue.

Reuse verified state and prior approvals. Skip completed steps. Preserve mode-specific approvals. Otherwise ask only if scope, authorization or target remains unclear after inspection. Complete authorized work, verify results and report gaps. Read back uncertain writes before retrying.

## Remote Handling

Use an explicit GitHub target even without a remote. Otherwise prefer the current branch's configured remote, then `origin`, then the only configured remote. Resolve the push destination separately in the same order only when needed. Never change remotes without a request.

Branch and commit can run locally. During ship, complete safe local steps before reporting the first blocked remote step.

## Commands

Run each command separately and inspect its result. Never combine commands with shell operators, subshells or command substitution. Keep narrow approval prefixes such as `git fetch origin main`, `git switch`, `git add`, `git commit -m`, `git push` and `gh api`.

Prefer `gh api graphql` for related objects or multiple fields. Use narrow `gh` reads for simple lookups and explicit write commands such as `gh issue create` or `gh pr create` unless GraphQL is required.

## Subagents

Do not use subagents by default.

Use a lower-cost subagent only for a bounded read-only reduction stage when a large diff, CI history, or review history can be reduced enough to replace equivalent main-agent reading. Routine diff inspection, commit splitting, PR title/body judgment, issue close decisions, and all git or GitHub side effects stay with the main agent.

Give the subagent one question, explicit input and ownership boundaries, and this compact result shape:

```text
question
findings[]
evidence[{path_or_url, line_or_id, reason}]
unresolved[]
stop_reason
```

Allow at most one retry for missing required evidence. The main agent verifies material evidence, does not repeat completed retrieval, and owns every final decision and write.
