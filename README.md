# skills

AI エージェント向けのスキル集です。

## スキル一覧

| スキル | できること | 依頼例 |
| --- | --- | --- |
| [multi-perspective-review](skills/multi-perspective-review/SKILL.md) | 複数の観点から変更を調べ、問題の発生条件と影響を示す | 「この差分を設計と QA の観点でレビューして」 |
| [repo](skills/repo/SKILL.md) | Issue・ブランチ・PR の作成、コミット | 「検索の修正だけをコミットして、release 向けに PR を作って」 |
| [reply-review-comments](skills/reply-review-comments/SKILL.md) | PR への修正反映を確認し、指摘への返信やスレッドの解決を行う | 「修正済みの指摘に返信して。スレッドは開いたままにして」 |

## 導入

[APM](https://microsoft.github.io/apm/getting-started/installation/) で `~/.agents/skills/` に導入します。GitHub の操作には認証済みの GitHub CLI（`gh`）を使います。

旧名やシンボリックリンクで導入済みの場合は[移行手順](docs/migration.md)を参照してください。

```sh
apm install -g 'kosnu/skills#main' --target agent-skills
```

## 更新

```sh
apm update -g kosnu/skills
```

## スキルを開発する方へ

[スキル本体](skills/) · [起動条件と操作の判断例](tests/skill-cases.md) · [テストと AI 評価の手順](tests/README.md)
