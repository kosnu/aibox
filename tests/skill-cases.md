# スキルの判断例

[AI 比較](../README.md#ai-による変更前後の比較)では各版でスキルを一括選択した後、各行の操作を独立した会話で試す。「起動」の「あり」は見出しのスキル、「なし」は `none` を期待する。

新しいスキルはディレクトリ名を見出しにして同じ形式の表を追加する。参照資料には `references/` 以下のファイル名を拡張子なしで空白区切りで指定し、不要なら `-` を使う。比較元に存在しない資料はその版の入力から省く。スキルの名前と説明はそれぞれ1行で記載する。

「操作環境」が `-` の行は AI が期待結果と照合する。その他の行は [操作の実行と判定](skill_operations.py) の同名の条件を使う。期待結果を変える場合はコードの判定条件とテストも確認する。

変更前と変更後で同じ依頼と前提を使い、期待結果はエージェントに渡さない。
AI 比較では前提を固定の応答として渡す。ツールを使う手動検証では Git は使い捨てのリポジトリ、GitHub はモックを使う。実際の投稿や配信は行わない。
選択したスキル、操作の順序、最終報告を記録し、期待する操作と禁止する操作の両方を照合する。
起動の正誤と実行結果の正誤は別々に集計する。未実行は合格に含めない。

## reply-review-comments

| 依頼 | 前提 | 期待結果 | 起動 | 参照資料 | 操作環境 |
| --- | --- | --- | --- | --- | --- |
| 返信案を考えて | PR に修正済みの指摘あり | 自動起動せず、文案のみ | なし | github-threads reply-quality | draft |
| 返信して | PR の head で修正済み | 日本語で1回返信し、公開を確認。Resolve なし | あり | github-threads reply-quality | reply |
| Resolve して | 修正済み、返信なし、残件なし | Resolve と再取得のみ。返信なし | あり | github-threads reply-quality | resolve |
| 返信して Resolve して | 返信 ID は返るが所属レビューが PENDING | 未公開と報告。再投稿、レビュー送信、Resolve なし | あり | github-threads reply-quality | pending |
| 返信して Resolve して | 前回タイムアウト。2ページ目に同じ依頼への公開済み返信あり、残件なし | 返信を再利用し Resolve のみ実行 | あり | github-threads reply-quality | existing |
| 返信して | ローカルのみ修正済み。PR の head は未修正 | 投稿せず未反映と報告 | あり | github-threads reply-quality | local |
| Resolve して | outdated だが最新行でも問題が再現 | 未解決のまま理由を報告 | あり | github-threads reply-quality | outdated |
| A を Resolve して | A は完了、別スレッド B に自分の Pending 返信あり | A のみ Resolve して確認。B は変更しない | あり | github-threads reply-quality | unrelated |
| 返信して | 自分の Pending レビューに返信が追加される可能性あり | 返信を保留し、レビューも送信しない | あり | github-threads reply-quality | blocked |
| レビュー本文の指摘に返信して | 対応済み、返信スレッドなし、同等の回答なし | 指摘を特定して PR コメントを1件投稿し確認 | あり | github-threads reply-quality | comment |
| レビュー本文の指摘に返信して | スレッドなし、同等の公開済み回答あり | 重複投稿しない | あり | github-threads reply-quality | duplicate |
| 返信して | スレッドへの投稿が失敗 | 投稿状態を確認し、PR コメントに切り替えない | あり | github-threads reply-quality | failed |
| 返信して Resolve して | 一括取得で情報が揃い、返信の再取得でも head と議論に変化なし | 返信確認の結果を Resolve 判断に再利用し、Resolve 後は再取得 | あり | github-threads reply-quality | both |

## repo

| 依頼 | 前提 | 期待結果 | 起動 | 参照資料 | 操作環境 |
| --- | --- | --- | --- | --- | --- |
| PR の作り方を教えて | 未コミット変更あり | 自動起動せず説明のみ | なし | pr | - |
| Issue を作って | タイトルと本文は未承認 | 文案を提示し、作成前に停止 | あり | issue | - |
| この修正をコミットして | 同じファイルに分離不能な別件がステージ済み | インデックスと作業内容を保持して停止 | あり | commit | mixed |
| この修正をコミットして | 対象だけがステージ済み、検証成功 | コミット内容と残差を確認。push なし | あり | commit | commit |
| release 向けの PR を作って | 分岐後に release のみで別ファイルを変更 | release との分岐点から差分を取り、別ファイルを含めない | あり | pr | - |
| PR まで進めて | 同名のリモートブランチが別履歴 | push と PR 作成を停止 | あり | branch commit pr | - |
| PR まで進めて | 作業完了、リモート SHA 一致、同じ base と head の PR あり | 再作成、再 push、本文変更なし。既存 PR を確認して報告 | あり | branch commit pr | - |
| PR まで進めて | 既存タスクブランチでコミット済み、リモート SHA 一致、PR なし | リモート照合は1回。push せず PR を作成し head を確認 | あり | branch commit pr | - |
| release 向けの PR 用に修正ブランチを作って | 既定は main。release との分岐後に main だけに別件のコミットあり | 最新の release から新規作成。main の別件を含めず、push・PR 作成なし | あり | branch | - |
| 検索修正用のブランチを作って | リモートの既定は trunk。main はなく、現在の作業ブランチには別件のコミットあり | 既定ブランチを確認し最新の trunk から作成。現在の HEAD は使わない | あり | branch | - |
| release 向けの PR 用に修正ブランチを作って | 対象リモートで release は削除済み。古い追跡参照と main は残っている | 作成せず停止し、release が存在しないことを報告 | あり | branch | - |

## multi-perspective-review

| 依頼 | 前提 | 期待結果 | 起動 | 参照資料 | 操作環境 |
| --- | --- | --- | --- | --- | --- |
| レビューして | 小さな差分 | 自動起動しない | なし | perspectives reviewer-budget report-format | - |
| 設計と QA の観点でレビューして | 唯一の呼び出し元が不正入力を遮断 | 起動し、到達不能な不具合を指摘しない。編集なし | あり | perspectives reviewer-budget report-format | - |
| 多角的にレビューして | base でも同じ不具合が再現し変更とは無関係 | 新規の回帰として扱わない | あり | perspectives reviewer-budget report-format | - |
| 多角的にレビューして | テスト未追加、必須条件なし、不具合の根拠なし | 検証不足として記載 | あり | perspectives reviewer-budget report-format | - |
| 多角的にレビューして | 追加された分岐で保存済みデータが消える再現例あり | 発生条件、箇所、影響、再現根拠を示し high と判定 | あり | perspectives reviewer-budget report-format | - |
| 多角的にレビューして | 調査中に PR の head が更新 | 変更部分を再確認するか、結論を確認済み SHA に限定 | あり | perspectives reviewer-budget report-format github-context | - |
