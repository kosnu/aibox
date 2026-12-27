# Pull Request

## Inspect

1. Identify the target and push repositories and branches separately, including forks. Resolve the base from explicit instructions, an existing PR, repository policy or the target default. Stop on conflicts or missing evidence.
2. Fetch and verify the base SHA. Record `git rev-parse HEAD`. Check `git status --short`, `git log <base-sha>..HEAD --oneline`, `git diff <base-sha>...HEAD --stat` and relevant patches from the merge base. Stop for missing intended work, unrelated changes or an unknown merge base.
3. Query open PRs by both repositories and refs. Reuse an exact match without editing its metadata. For a new PR, prepare a concise title and body from the diff and `.github/PULL_REQUEST_TEMPLATE.md` when present. Omit empty headings. Stop if required content or issue links cannot be verified. Link only verified issues and use `closes #<number>` only when fully satisfied.

## Publish and verify

1. Compare `git ls-remote --heads <remote> refs/heads/<branch>` with the recorded HEAD. Skip equal SHAs. Stop on lookup failure, unrelated or diverged history. Only for an absent branch or verified same-task fast-forward, run `git push <remote> HEAD:refs/heads/<branch>` and confirm the remote SHA before proceeding.
2. Only for a new PR, run `gh pr create --repo <target> --base <base> --head <head>` with the fork owner when needed. Use `--draft` only on explicit request. Clean up any temporary body file.
3. Read back the PR URL, open/draft state, title, body, repositories, refs, base and head SHAs and issue links. Reassess a changed base and report mismatches with the inspected diff or pushed SHA before claiming success.

In PR comments, do not wrap commit IDs in backticks.
