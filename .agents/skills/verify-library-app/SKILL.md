---
name: verify-library-app
description: 図書館アプリのブラウザー画面と主な操作を、独立したSQLiteとPlaywrightで確認し、画像と結果を残す。画面遷移や貸出・返却の確認を依頼されたときに使う。
---

# 図書館アプリの動作確認

[pstack create-verification-skill](https://github.com/cursor/plugins/blob/main/pstack/skills/create-verification-skill/SKILL.md) を参考にしたCodex用のプロジェクト固有スキル。[元のライセンス](LICENSE.pstack)。公式移植版ではない。

まず [確認項目](features/README.md) と [起動方法](../../../docs/implementation/getting-started.md) を読み、対象とする機能を把握する。スクリプトがカバーする範囲と未確認の範囲を区別する。

管理リポジトリではなく、対象アプリのworktreeを確認してから、以下のアプリのルートまたは `client` 内で実行する。依存関係の操作は利用者の安全ルールに従う。出力先の `docs/verification/captures/` はスクリプトが使うアプリworktree側の保存先であり、管理側への取り込みは別途確認する。

## 起動と操作

clientで npm ci、ルートで dotnet restore server/server.csproj と dotnet tool restore を済ませる。WindowsではGoogle Chrome、macOS/LinuxではPlaywrightのChromiumを使う。Chromiumが未導入なら npx playwright install chromium で用意する。

clientで npm run verify:ui を実行する。

スクリプトは実行ごとに新しい一時SQLiteと空きポートを使い、マイグレーションを適用して別のAPI・Viteを起動する。起動したプロセスだけ終了する。生成したDBやログ・画像は削除しない。開発用DBや既存プロセスを変更しない。固定ポートで別プロセスを停止したり、既存のDBを消して初期化したりしない。

起動できたことはログとヘルスチェックで確認する。画面を実際に操作して、画面名・権限・貸出と返却の結果・幅を検証し、ログ・画像・結果一覧を docs/verification/captures/ の実行別フォルダーへ残す。失敗時も可能な範囲で画像と結果を残す。新しい実行で以前の証拠を上書きしない。

## 報告

[確認項目](features/README.md) ごとの実施結果、保存先、失敗と未確認項目を伝える。画像を保存したことと、見た目が正しいと自動判定したことを混同しない。スクリプトは通知の発生条件、全入力パターン、同時操作、完全な見た目の正しさを保証しない。画面名が変わって動かない場合は実装を確認し、セレクターと確認項目を一緒に更新する。
