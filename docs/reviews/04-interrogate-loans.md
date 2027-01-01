# 貸出・返却のレビュー結果

## 実施方法と範囲

pstackの[interrogate](https://github.com/cursor/plugins/blob/main/pstack/skills/interrogate/SKILL.md)を参考に、貸出・返却と関連する権限・期限通知を調べた。実行して裏付けられた指摘だけを記載する。元のスキルが想定する複数モデルのレビューではなく、Codexの複数エージェントによる確認である。各指摘の再実行を行い、修正はしていない。外部MCPは使っていない。

## 確認できた問題：貸出と利用停止が重なると不整合になる

管理者が蔵書を利用停止する操作と、利用者が同じ蔵書を借りる操作が重なったとき、両方が成功し、利用停止済みの蔵書に未返却の貸出が残る順序がある。初版の仮実装では「貸出中は利用停止できない」としている。

`LoanService.Borrow` は蔵書が有効か確認した後に貸出を保存する。`BooksController.DeactivateCopy` は貸出中でないことを確認した後に蔵書を停止する。この二つの確認と更新が重なると、互いの操作が完了する前の状態を見てしまう。

### 再現方法と結果

メモリ上のSQLiteを用意し、実際の `LoanService.Borrow` と `BooksController.DeactivateCopy` を使用した。EF Coreのインターセプターで、貸出側の有効確認が終わり、貸出レコードを挿入する直前に利用停止を実行した。実際のHTTPリクエストを同時に送ったテストではなく、起こりうる処理順序を制御した再現である。

2026-12-30の確認環境では、以下の一時プロジェクトを2回実行し、同じ結果を得た。このパスは確認環境内の作業用ファイルであり、リポジトリには含まれていない。公開用にローカルパスを一般化している。

```powershell
$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
dotnet run --project '［当時の検証用フォルダー］\Probe.csproj' --no-restore -p:BuildProjectReferences=false -p:UseSharedCompilation=false
```

```text
DeactivateCopy result=NoContentResult
Borrow result=Success
Copy active=False; active loans=1
```

期待する状態は、両操作のうち少なくとも一方が失敗し、利用停止済みと未返却の貸出が両立しないことである。実際の利用データは使っていない。

**現時点の扱い**：学習用アプリでは重要視せず、対応の要否と優先度は後で判断する。貸出中に今後の貸出を停止する予約フラグを設ける案も、将来の業務ルールの候補として挙がった。ただし、今回の同時操作の不整合を防ぐには、フラグの確認と貸出・停止の更新が重なる場合も別途考慮する必要がある。いずれも採用は決まっていない。

再現に使用した `Program.cs`：

```csharp
using System.Data.Common;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Diagnostics;
using server.Application;
using server.Controllers;
using server.Infrastructure;

await using var conn = new SqliteConnection("Data Source=:memory:");
await conn.OpenAsync();
var options = new DbContextOptionsBuilder<LibraryDb>().UseSqlite(conn).Options;
await using (var setup = new LibraryDb(options)) await setup.Database.EnsureCreatedAsync();
await using var adminDb = new LibraryDb(options);
var interceptor = new Interleave(async () => {
    var result = await new BooksController(adminDb).DeactivateCopy(1);
    Console.WriteLine($"DeactivateCopy result={result.GetType().Name}");
});
var borrowOptions = new DbContextOptionsBuilder<LibraryDb>()
    .UseSqlite(conn).AddInterceptors(interceptor).Options;
await using var borrowerDb = new LibraryDb(borrowOptions);
Console.WriteLine($"Borrow result={await new LoanService(borrowerDb).Borrow(1, 2, new DateOnly(2026, 12, 30))}");
await using var check = new LibraryDb(options);
Console.WriteLine($"Copy active={(await check.Copies.FindAsync(1))!.Active}; active loans={await check.Loans.CountAsync(l => l.BookCopyId == 1 && l.ReturnedAt == null)}");

class Interleave(Func<Task> action) : DbCommandInterceptor {
    bool used;
    public override async ValueTask<InterceptionResult<DbDataReader>> ReaderExecutingAsync(
        DbCommand command, CommandEventData data, InterceptionResult<DbDataReader> result,
        CancellationToken token = default) {
        if (!used && command.CommandText.Contains("INSERT INTO \"Loans\"")) {
            used = true;
            await action();
        }
        return result;
    }
}
```

このコードは、サーバープロジェクトを参照する.NETコンソールプロジェクトから実行する。

## 今回の確認の限界

- 認証・認可のHTTP確認は、サンドボックスでASP.NET Coreの認証用キーを保存できず、ログイン前に停止した。アプリの不具合かどうかは判断していない。
- 期限通知を含むブラウザー確認は、ログイン時にサーバーへ接続できず完了していない。再現できなかった候補は確認済みの指摘に含めていない。
- 通知を表示中に別の操作結果が表示された後のクリア挙動について、コード上の調査候補がある。実行による再現はできておらず、不具合かどうかは未確認。
- 既存のサーバーテスト3件は、ビルド済みの成果物を `dotnet test tests/Server.Tests/Server.Tests.csproj --no-build --no-restore` で実行し、3件とも成功した。通常ビルドは起動中のサーバー実行ファイルがロックされていたため完了していない。
- ここに挙げたもの以外に問題がないことを保証するレビューではない。同時操作をどの範囲まで学習対象に含めるかは未決定であり、対応するかは別途検討する。
