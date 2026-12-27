# 既存環境の移行

## APM で旧リポジトリ名を使っている場合

`apm deps list -g` の `Package` 列で、このスキル集の登録名を確認する。`kosnu/skills` で登録済みなら[更新手順](../README.md#更新)に進む。

旧名で登録されている場合だけ、次の `<旧パッケージ名>` を山括弧ごと一覧の登録名に置き換えて実行する。ローカルで編集したスキルは事前に退避する。

```sh
apm uninstall -g '<旧パッケージ名>'
apm install -g 'kosnu/skills#main' --target agent-skills
apm deps list -g
```

依存先が `kosnu/skills` になり、[スキル一覧](../README.md)の各ディレクトリが `~/.agents/skills/` にあることを確認する。

## シンボリックリンクを使っている場合

APM 導入前に `~/.agents/skills/` と `~/.codex/skills/` を確認する。旧セットアップやそれ以前の構成で作られたリンクが両方に残っていることがあり、同名スキルの重複や APM の衝突を引き起こす。

```sh
ls -la ~/.agents/skills ~/.codex/skills
```

各リンクの参照先を `readlink` で確認し、このリポジトリの旧配置先（`.agents/skills/` または `.codex/skills/`）を指すリンクだけを、ホーム内の別のバックアップディレクトリへ移動する。リンク切れの古いスキルも対象に含める。実ディレクトリや他のリポジトリへのリンクは移動しない。同名の実ディレクトリがある場合は内容と所有者を確認してから手動で退避する。ディレクトリ全体を削除したり、`--force` で上書きしたりしない。

```sh
readlink ~/.agents/skills/repo
mkdir -p ~/skill-links-backup/agents ~/skill-links-backup/codex
# 以下は参照先を確認したリンクについてのみ実行する例
mv ~/.agents/skills/repo ~/skill-links-backup/agents/
```

同じ要領で対象リンクを退避したら[導入コマンド](../README.md#導入)を実行し、`~/.agents/skills/` の各スキルがリンクではなくディレクトリであること、`~/.codex/skills/` に同名の旧リンクが残っていないことを確認する。必要ならバックアップしたリンクを元の場所に戻せるが、先に APM 管理の同名ディレクトリを退避する。
