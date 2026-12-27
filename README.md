# aibox

AI エージェント向けの共通スキルを管理するリポジトリ。

## スキル

スキルのソースは `skills/` にある。[APM](https://microsoft.github.io/apm/getting-started/installation/) を使ってホームに導入する。

```sh
apm install -g 'kosnu/aibox#main' --target agent-skills
```

更新するときは次を実行し、変更内容を確認して適用する。

```sh
apm update -g kosnu/aibox
```

共有スキルは `~/.agents/skills/` に配置され、このディレクトリに対応するツールで利用できる。旧リンクからの移行は[移行手順](docs/migrate-skill-links.md)を参照。

## スキルの検証

[判断例](tests/skill-cases.md)で起動条件と操作範囲を確認する。スレッド取得処理のテストは `python3 -B -m unittest discover -s tests` で実行できる。GitHub への接続は不要。
