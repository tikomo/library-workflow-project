---
name: prepare-issue-worktree
description: Prepare an isolated Git worktree for a requested issue or change in the library maintenance project, identifying the base branch and asking about unresolved naming or location choices.
---

# 作業用worktreeの準備

Issue対応や変更作業のため、管理用リポジトリのIssueと資料を確認し、対象アプリのGitデータから既存の作業を保護しながらブランチとworktreeを準備する。管理リポジトリとアプリのworktreeを取り違えない。プロジェクトの[運用案](../../../docs/development-workflow-draft.md)を確認する。命名や配置など未決定の候補を確定済みルールとして扱わない。

1. 指定されたIssueや変更内容を読み、目的と対象を短く整理する。Issueの参照が必要なら、この環境で利用可能な方法を使う。内容を取得できなければその旨を伝え、推測で補わない。GitHub MCPを使うかは利用者の指示に従う。
2. `git status --short --branch`、ブランチとworktreeの一覧を確認する。既存の未コミット・未追跡ファイルや別のworktreeを消したり上書きしたりしない。
3. 基点は対象リポジトリに存在するブランチを確認し、緊急修正など基点が明確でなければ相談する。リモートからの取得が必要なら利用可能な認証を使い、取得失敗時に古い状態を最新と断定しない。更新や競合を伴う場合は既存作業を保護する。
4. 作業目的に応じたブランチ名と、新しいworktreeの絶対パスを提案する。命名方式や配置が未決定なら利用者に確認する。既存のパスやブランチを再利用・上書きしない。Issue番号を使う場合は取得済みの番号を使う。
5. 指定された作業範囲で作成し、基点・ブランチ・パス・状態を検証して伝える。修正、プッシュ、PR作成は利用者の依頼範囲に応じて進める。破棄、削除、履歴の書き換え、強制プッシュなどは明示的な承認なしに行わない。

このスキルは作業環境の準備が対象。要件整理、影響調査、実装、テスト、PR本文は必要に応じて別途進める。準備が完了しただけでIssueの解決やテスト合格を意味しない。
