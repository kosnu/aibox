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

## Codex の設定

個人用の設定は [dotfiles](https://github.com/kosnu/dotfiles#codex-のセットアップ) で管理する。旧セットアップでこのリポジトリをホームから参照している場合は、[移行手順](https://github.com/kosnu/dotfiles#aibox-からの移行)に従ってリンク先を切り替える。
