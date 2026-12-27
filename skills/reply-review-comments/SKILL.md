---
name: reply-review-comments
description: Post replies to addressed GitHub PR feedback or resolve completed review threads on explicit request. Exclude inspection, drafts and code fixes alone.
---

# Reply Review Comments

Authorize replies and resolution independently per item. Naming the skill alone grants neither. Never push or submit a pending review.

1. Identify the explicit PR or unique current-branch PR. Use [GitHub threads](references/github-threads.md) for reads, writes and verification. Stop if the PR is uncertain.
2. Check requested feedback (default: recently addressed, unresolved items) against the remote head, including outdated discussions. A moved line or local-only fix is insufficient.
3. Apply [reply quality](references/reply-quality.md). Process items sequentially. If asked to reply, reuse an equivalent published answer covering the latest request or post once. Resolve only when requested and complete. Resolve alone requires no new reply.
4. After any failed or timed-out write, always re-fetch the affected thread or PR comments before reporting or stopping. If verification fails, report the outcome as unverified. Never retry or resolve while uncertain. Skip conflicting or ambiguous items and continue independent work.
5. Report published, resolved, pending, unverified and skipped items with links and reasons.
