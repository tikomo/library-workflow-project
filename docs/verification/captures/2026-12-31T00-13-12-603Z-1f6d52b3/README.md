# 画面確認結果

結果 成功、画像 17 枚

実行日時 2026-12-31T00:13:20.135Z

データは実行ごとに作成したテスト専用SQLiteを使用。

ブラウザー画面は 1280×900 で取得。

## 実施した画面

- [ログイン](01-login.png)
- [一般ユーザーのダッシュボード](02-user-dashboard.png)
- [一般ユーザーの蔵書検索](03-user-books.png)
- [貸出後の蔵書検索](04-user-borrowed.png)
- [貸出中のダッシュボード](05-user-loan.png)
- [返却後のダッシュボード](06-user-returned.png)
- [一般ユーザーのメッセージ履歴](07-user-messages.png)
- [管理者のダッシュボード](08-admin-dashboard.png)
- [蔵書マスター管理](09-admin-books.png)
- [本の登録ダイアログ](10-book-create.png)
- [本の編集ダイアログ](11-book-edit.png)
- [蔵書追加ダイアログ](12-copy-create.png)
- [貸出履歴ダイアログ](13-loan-history.png)
- [ユーザー管理](14-admin-users.png)
- [ユーザー登録ダイアログ](15-user-create.png)
- [ユーザー編集ダイアログ](16-user-edit.png)
- [管理者のメッセージ履歴](17-admin-messages.png)

## この実行で判断できないこと

- 画像と画面名の確認は、見た目の正しさ全体を自動で保証しない。
- 全入力パターン、期限通知の発生、管理データの編集・削除、複数ユーザーの同時操作は対象外。
- テスト専用DBは削除せず保持。サーバーのログは api.log と vite.log。
