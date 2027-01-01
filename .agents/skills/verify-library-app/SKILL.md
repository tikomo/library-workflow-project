---
name: verify-library-app
description: 図書館アプリのブラウザー画面と主な操作を、独立したSQLiteとPlaywrightで確認し、画像と結果を残す。画面遷移や貸出・返却の確認を依頼されたときに使う。
---

# 図書館アプリの動作確認

[pstack create-verification-skill](https://github.com/cursor/plugins/blob/main/pstack/skills/create-verification-skill/SKILL.md) を参考にしたCodex用のプロジェクト固有スキル。[元のライセンス](LICENSE.pstack)。公式移植版ではない。

まず [確認項目](features/README.md) と [起動方法](../../../docs/implementation/getting-started.md) を読み、対象とする機能を把握する。スクリプトがカバーする範囲と未確認の範囲を区別する。

管理リポジトリではなく、対象アプリのworktreeを確認してから、以下のアプリのルートまたは `client` 内で実行する。依存関係の操作は利用者の安全ルールに従う。出力先の `docs/verification/captures/` はスクリプトが使うアプリworktree側の保存先であり、管理側への取り込みは別途確認する。

## 起動と操作

管理側の起動資料で「ルート」とある箇所はアプリ側を指す。対象worktreeの `git rev-parse --show-toplevel`、ブランチ、HEAD、未コミット差分、`client/package.json` のスクリプトを確認する。bare本体や管理側では実行しない。調査依頼なら必要な手順と未確認事項を返して止める。

依存関係の有無を先に確認する。初回の準備候補はclientで `npm ci`、アプリのルートで `dotnet restore server/server.csproj` と `dotnet tool restore`。既存の `node_modules` を削除し得る `npm ci` を機械的に繰り返さない。WindowsではGoogle Chrome、macOS/LinuxではPlaywrightのChromiumを使う。導入が必要なら変更範囲を伝え、許可された範囲でのみ準備する。

clientで npm run verify:ui を実行する。

スクリプトは実行ごとに新しい一時SQLiteと空きポートを使い、マイグレーションを適用して別のAPI・Viteを起動する。起動したプロセスだけ終了する。生成したDBやログ・画像は削除しない。開発用DBや既存プロセスを変更しない。固定ポートで別プロセスを停止したり、既存のDBを消して初期化したりしない。

起動できたことはログとヘルスチェックで確認する。画面を実際に操作して、画面名・権限・貸出と返却の結果・幅を検証し、ログ・画像・結果一覧を docs/verification/captures/ の実行別フォルダーへ残す。失敗時も可能な範囲で画像と結果を残す。新しい実行で以前の証拠を上書きしない。

## 報告

対象の管理IssueまたはTASK、アプリのコミットと差分の有無、実行コマンド、成功・失敗・未実施、実行別フォルダ名を対応付ける。管理メモの更新が依頼範囲に含まれる場合は確認結果を要約する。画像・ログ・DBは自動で転記・公開しない。ローカルのみの証拠はその旨を記し、worktree終了前に必要な保存先を相談する。

[確認項目](features/README.md) ごとの実施結果、保存先、失敗と未確認項目を伝える。画像を保存したことと、見た目が正しいと自動判定したことを混同しない。スクリプトは通知の発生条件、全入力パターン、同時操作、完全な見た目の正しさを保証しない。画面名が変わって動かない場合は実装を確認し、セレクターと確認項目を一緒に更新する。
