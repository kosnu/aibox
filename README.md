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

[判断例](tests/skill-cases.md)で起動条件と操作範囲を確認する。スレッド取得と評価処理のテストは `python3 -B -m unittest discover -s tests` で実行できる。GitHub への接続は不要。

### AI による変更前後の比較

認証済みの Codex CLI と Python 3.10 以降を使う。リポジトリのルートで実行する。通常は変更したスキルだけを対象にすると、モデルの利用量を抑えられる。

```sh
python3 -B tests/evaluate_skills.py --changed --out /tmp/aibox-changed
python3 -B tests/evaluate_skills.py --skill repo --out /tmp/aibox-repo
python3 -B tests/evaluate_skills.py --case 12 --out /tmp/aibox-case12
python3 -B tests/evaluate_skills.py --base HEAD --out /tmp/aibox-comparison
```

- `--base` は比較元のローカル Git リビジョン（既定は `HEAD`）。比較先は未コミットの編集を含む作業ツリー。コミット後は比較元に変更前の SHA を指定する。
- 対象の指定は次のいずれかを使う。指定を省略すると全件を実行する。
  - `--changed` は判断例にある各スキルの `SKILL.md` と参照資料を比較し、差のあるスキルの全ケースを選ぶ。差がなければ AI を呼び出さない。スクリプトや判断例だけの変更は検出しない。説明文の変更が他のスキルの選択に影響しうる場合は全件で確認する。
  - `--skill` はスキル名、`--case` は判断例の先頭から数えた番号（1始まり）で選ぶ。同じオプションを繰り返して複数指定できる。
- 1件につき新旧の回答と別セッションでの採点の計3回、全27件で81回のモデル利用が発生する。`--model` の既定は `gpt-6.3-astra`、推論は low。`--jobs` は並列ケース数（既定2、最大4）。
- `--out` は未作成のディレクトリを指定する。中断後は同じコマンドに `--resume` を追加すると、入力・モデル・CLI バージョン・評価コードの一致を確認して未完了のケースを再実行する。
- `summary.txt` に選択と操作判断の正解数、悪化・改善・両版不合格の番号、トークン数を出力する。`results.csv` で回答と採点理由を確認できる。入力と評価コードは `inputs.json`、個別結果は番号別の JSON に残る。

版ごとにその版のカタログと指定資料、依頼と前提を Codex に渡し、読み取り専用の一時セッションで操作順を回答させる。回答時には正解を渡さない。選択はスキル名の一致で判定し、操作判断は版名を伏せた2回答を期待結果に照らして AI が採点する。提示順はケースごとに交替する。同一の操作列と報告に異なる合否が付いた場合は集計を止める。これは模擬判断の評価で、通常環境での自動起動や実際の GitHub 操作は測定しない。判定は試行によって変わるため、差が出たケースは回答も確認する。

総トークンは入力と出力の合計で、キャッシュ済み入力は内数。採点分は別に表示する。失敗して記録が完成しなかった試行は集計に含まれない。
