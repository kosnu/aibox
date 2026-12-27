# Branch

Create one concise ASCII branch. A remote is optional.

## Stop Before Creating

- No issue number or topic was provided, the worktree is clean, and no reasonable topic can be inferred after inspection.
- Branch creation fails for a reason other than an existing local or remote branch name.

## Steps

1. If `$ARGUMENTS` is a number, fetch the issue title with `gh api graphql` and derive the slug from that title. Use `gh issue view <number>` only as a narrow fallback.
2. If `$ARGUMENTS` is non-empty and not a number, derive the slug from that topic.
3. If no topic is provided, inspect `git status --short` and `git diff --stat`, then infer the slug from the changed area.
4. Generate a lowercase ASCII slug, hyphen-separated, 2-4 words.
5. Resolve the starting point before switching:
   - Use the requested start ref, otherwise the intended PR base. For forks, resolve the PR base in the target repository.
   - If unspecified, use the target's default branch. Check `git ls-remote --symref <remote> HEAD` or GitHub's `defaultBranchRef`. Do not assume `main`.
   - Fetch the chosen branch from the target and use its verified tip. If offline, use only a matching cached ref and report possible staleness. Stop if the target confirms the branch is missing or the base is uncertain.
   - With no remote or GitHub target, honor an explicit local ref or stop if missing. Otherwise prefer local `main`, then current `HEAD` and report that fallback.
6. First try `git switch -c <name> <base>` without checking existing branches.
7. If creation fails due to an existing name, inspect only that name:
   - `git branch --list <name>`
   - Check the selected remote with `git ls-remote --heads <remote> <name>` only when a remote is available.
8. Retry with the next concise suffix, such as `-2` or `-3`.
