# 学習用アプリの起動と確認

このアプリは学習用の試作です。固定パスワードを使い、ログインはDevelopment環境に限定しています。インターネットへの公開や実運用には使わないでください。

## 使用するもの

- .NET 10、Node.js 24、npm、VS Code。Dev Containerの設定も用意しています。
- ASP.NET Core、Entity Framework CoreとSQLite、Swagger UI。
- Webix、Webix Jet、TypeScript、Vite。今回のWebix npmパッケージはGPL版です。プロジェクトの公開・再利用条件を検討する際は[Webixの配布条件](https://docs.webix.com/desktop__install.html)を確認してください。商用版を利用する場合は別途ライセンスと設定が必要です。

## 初回セットアップ

リポジトリのルートから実行します。最初のデータベースは、既存のデータを引き継がない新しい開発用ファイルで作成してください。既存DBへのマイグレーションは変更内容を確認してから適用します。

```powershell
dotnet tool restore
dotnet restore server/server.csproj
dotnet tool run dotnet-ef database update --project server
cd client
npm ci
```

デフォルトのSQLiteファイルは `server/library.db` に作られ、Gitには含めません。作り直しや削除は、保存したデータの扱いを確認してから行ってください。Dev Containerではワークスペースに置かれるため、通常のコンテナ再作成でもワークスペースと一緒に残ります。

VS CodeのDev Containers拡張を使う場合は、リポジトリをコンテナで開くと必要なSDKとNode.jsを用意します。設定は作成済みですが、この環境ではコンテナでの起動確認はまだ行っていません。初回はコンテナ内でも上記のマイグレーションを実行します。

## 起動

ルートでサーバーを起動します。

```powershell
dotnet run --project server/server.csproj --launch-profile http
```

別のターミナルでフロントを起動します。

```powershell
cd client
npm run dev
```

[http://localhost:5173](http://localhost:5173) を開きます。ViteからAPIへ通信します。Swagger UIは [http://localhost:5294/swagger](http://localhost:5294/swagger) です。

| ログイン名 | 役割 | 固定パスワード |
| --- | --- | --- |
| admin | 管理者 | library |
| user | 一般 | library |
| user2 | 一般 | library |

初期データには2タイトルと3冊の蔵書があります。一般ユーザーが検索から借り、ダッシュボードから返却します。管理者は蔵書・ユーザーの登録編集、蔵書ごとの利用停止、本の貸出履歴を利用できます。蔵書一覧のISBNはダブルクリックで直接編集できます。本とユーザーの登録・編集はダイアログでも行えます。

## 期限通知のテスト

一覧では現在日で期限を判定します。通知は起動時と日付が変わるタイミングで作成します。管理者のダッシュボードから基準日を指定し、手動でも通知を作成できます。ログイン後、期限通知を確認し、メッセージ欄からクリアできます。履歴には残ります。

**手動実行は、実行中アプリのDBに通知を書き込みます。** 未来日を使うと、通常の通知が後日作られなくなる場合があります。試験用の別DBを用意し、テスト中はサーバーの接続先をそのDBに切り替えてください。以下はPowerShellでの例です。別のパスに新しいDBを作る例で、既存DBの上書きや削除は行いません。

```powershell
$env:ConnectionStrings__Library = "Data Source=library-test.db"
dotnet tool run dotnet-ef database update --project server
dotnet run --project server/server.csproj --launch-profile http
```

テスト用DBにも初期ユーザーと蔵書が入ります。通常用に戻すときはサーバーを停止し、別ターミナルを使うか、この環境変数の設定を解除してから起動します。テスト用ファイルの削除は自動では行いません。

## 自動テストと構成

```powershell
dotnet test tests/Server.Tests/Server.Tests.csproj
cd client
npm run build
```

テストはメモリ上のSQLiteで、同じ蔵書の重複貸出、本人以外の返却、期限通知の境界と重複防止を確認します。ブラウザー全体を対象とする自動テストではありません。

ブラウザーで主要画面を開いて画像を保存する場合は、clientで npm run verify:ui を実行します。WindowsではGoogle Chrome、macOS・LinuxではPlaywrightのChromiumを使います。Chromiumがない環境では client で npx playwright install chromium を実行してください。確認用のAPIとViteは実行ごとに空きポートで起動し、一時フォルダーに作ったSQLiteを使います。確認で生成されたDBや画像は削除せず残します。詳細と未確認の範囲は[確認項目](../verification/test-cases.md)と[動作確認スキル](../../.agents/skills/verify-library-app/SKILL.md)を参照してください。

- `client/src/views` は画面、`services` はログイン状態、`repositories` はAPI通信、`models` は型、`resources` と `styles` は文言・スタイル、`common` は共通UI。
- `server/Api` はHTTPの受付と入出力、`Application` は貸出や期限確認の処理、`Domain` はデータ、`Infrastructure` はSQLiteとマイグレーション。

今回の仮実装では、本と蔵書を分け、貸出期間を14日、返却期限当日は期限内、停止済みユーザーのログインは禁止としています。利用停止は貸出中の蔵書・利用者にはできません。メッセージ履歴への保存は期限通知が対象です。これらの選択は[判断一覧](../project-status.md)から見直せます。
