---
name: prepare-issue-worktree
description: 図書館アプリのIssue・TASK用にbareリポジトリと既存のworktreeを確認し、指定範囲で作業ブランチとworktreeを準備する。管理資料だけの修正には不要。
---

# 作業用worktreeの準備

管理用リポジトリの [移行状況](../../../docs/workflow-migration.md) を先に読む。[旧運用案](../../../docs/development-workflow-draft.md) の例を新構成のルールと扱わない。調査・提案だけなら作成やfetchを行わない。

1. 指定されたIssueや変更内容を読み、目的と対象を短く整理する。Issueの参照が必要なら、この環境で利用可能な方法を使う。内容を取得できなければその旨を伝え、推測で補わない。GitHub MCPを使うかは利用者の指示に従う。
2. 管理側で `git status --short --branch` を確認する。次の[アプリ側の確認](#アプリ側の確認)で対象を区別する。既存の未コミット・未追跡ファイルや別のworktreeを消したり上書きしたりしない。
3. 起点とPRの宛先を確認する。緊急修正など基点が明確でなければ相談する。選んだブランチのGitHub上のSHAとローカルの参照を比較する。未同期・取得失敗時に古い状態を最新と断定しない。
4. 作業目的に応じたブランチ名と、新しいworktreeの絶対パスを提案する。命名方式や配置が未決定なら利用者に確認する。既存のパスやブランチを再利用・上書きしない。Issue番号を使う場合は取得済みの番号を使う。
5. 指定された作業範囲で作成し、基点・ブランチ・パス・状態を検証して伝える。修正、プッシュ、PR作成は利用者の依頼範囲に応じて進める。破棄、削除、履歴の書き換え、強制プッシュなどは明示的な承認なしに行わない。

このスキルは作業環境の準備が対象。要件整理、影響調査、実装、テスト、PR本文は必要に応じて別途進める。準備が完了しただけでIssueの解決やテスト合格を意味しない。

## アプリ側の確認

管理側の隣の `git-data/library-workflow-app.git` は配置例。`$appGit` には既存のアプリのGitデータまたは作業場所を指定し、リモートが `tikomo/library-workflow-app` を指すことを認証情報を出力せず確認する。不在ならclone先を提案し、許可された場合だけ新規パスへbare cloneする。既存の別リポジトリや空でないディレクトリを流用しない。

cloneだけの依頼では、確認済みの新規パスに `git clone --bare https://github.com/tikomo/library-workflow-app.git $appGit` を使用する。すでに同じアプリがある場合は再取得せず、下の状態確認と報告までで止める。既存の何かを削除して作り直さない。

```powershell
git -C $appGit rev-parse --is-bare-repository
git -C $appGit worktree list --porcelain
git -C $appGit for-each-ref --format="%(refname) %(objectname)" refs/heads refs/remotes
git -C $appGit config --get-all remote.origin.fetch
```

- bare本体に `status` を使わない。一覧の `bare` 以外の実在する作業場所ごとに `git --no-optional-locks -C $worktree status --short --branch` を確認する。見つからない場所は報告し、自動整理しない。
- bare clone直後はfetch設定や `origin/develop` がない場合がある。上の `config --get-all` は設定がないと出力なしで終了コード1を返す。作業用の基点は、GitHub MCPなど許可された読み取りで確認した対象SHAを `git -C $appGit rev-parse --verify "$baseSha^{commit}"` で照合する。オブジェクトがない場合は必要な取得方法を提示し、許可された範囲だけ取得して再照合する。ローカルブランチの強制更新や設定変更は不要。
- 作成が依頼されており、番号・名前・新規パス・基点が確認できた場合のみ `git -C $appGit worktree add -b $branch $worktree $baseSha` を使う。作成後は一覧、新しい場所の `HEAD` とブランチ、`status` を照合する。途中失敗時は一覧・パス・ブランチの実在を再確認し、削除や強制再試行をしない。前回作成済みの作業の再開は[引き継ぎ](../project-workflow/playbooks/resume.md)へ。
