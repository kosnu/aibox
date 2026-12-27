# Issue

1. Follow the repository's template-selection policy and choose the best match in `.github/ISSUE_TEMPLATE/` when present.
2. Discover projects if placement matters. Auto-select only a sole project. Ask for the missing choice if templates or required projects remain ambiguous.
3. Draft a concise title and body from the request. Remove frontmatter and empty placeholders. Ask for missing required facts instead of inventing scope, acceptance criteria or implementation choices.
4. Require explicit approval of the exact title and body. If missing, show both with this line: `この内容で作成する。承認する場合は「作成」と返す。`
5. After approval such as `作成`, run `gh issue create --title "..." --body "..."`. Include `--project` only for a verified project.
6. Read back the created issue by URL. Compare title, body, requested labels and project placement to the approved content. Report its URL and any mismatch. Never create a second issue to repair a mismatch.
