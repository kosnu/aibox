# Commit

Create narrowly scoped commits with Japanese messages.

Stop if there is no in-scope work or required verification fails. If the split is unsafe, stop before staging and present the recommended boundaries. Read full generated, lockfile or vendored diffs only on explicit request.

## Steps

1. Inspect `git status --short`.
2. Compare `git diff --cached --name-status` with `git diff --name-status` and account for untracked files. Inspect both staged and unstaged hunks for affected source files, including partially staged paths.
3. Decide independent commit boundaries before staging. Keep unrelated staged work isolated and intact. Never reset or stash it implicitly.
4. Run required verification from `AGENTS.md` when applicable.
5. Stage explicit paths or selected hunks only. Avoid whole-file staging for mixed edits.
6. Check `git diff --cached --name-status` and the staged patch for affected source files against the intended scope. Check whitespace with `git diff --cached --check`.
7. Stop if verification changed the intended patch or the staged content includes unexplained edits.
8. Commit with separate `-m` flags for subject, body, and trailer.
9. Show `git log -1 --pretty=format:"%h: %s"`. Check the resulting commit with `git show --stat HEAD` and confirm the expected remainder with `git status --short`.

## Message Format

```text
{type}: {message in Japanese}

{description in Japanese}

Co-Authored-By: Codex <codex@openai.com>
```

Types: `feat`, `fix`, `chore`, `refactor`, `test`, `docs`.
