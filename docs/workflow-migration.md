# 新構成への引き継ぎ

状態：管理側に進行手順を追加した試行段階。新構成での一連の実作業は未検証。

- 引き継ぎ元：`library-app-maintenance-lab` の `develop`、コミット `83655829fd480fee8f7fbc9325570e79f4f59316`。
- 管理用：このリポジトリ。旧 `docs/`、旧 `.agents/skills/`、テスト資料の生成用スクリプトをコピー。旧資料は検討当時の記録を含む。
- アプリ用：`tikomo/library-workflow-app`。アプリ・実行テストのスナップショットから新しい履歴を始める。
- Issue・チケット別資料・アプリworktree・PRの対応付け、確定資料への反映、ブランチ命名、hotfix運用は今後検証・相談する。
- スキルは旧構成からの引き継ぎであり、複数リポジトリ構成での動作は未確認。アプリ対象worktreeを明示し、相対パスや成果物の保存先を確認してから利用する。
- GitHub MCPの利用は利用者の指示に従う。旧資料の「外部MCPは使わない」を新しい恒常方針としない。

## 今回決めた識別方法

- Issueがある作業は管理用リポジトリのIssue番号を目印にする。
- Issueを作らない作業は `TASK-001`、`TASK-002` のような連番を目印にする。
- 目印を管理資料・アプリ側のブランチ・worktree・PRの対応付けに使う。具体的な名称とリンクの管理方法はこれから試す。
- タスク番号の採番手順と、同時作業時の重複防止は未決定。番号の記載だけではGitHubのIssueとPRは自動的に関連付かない。

## 今回追加した試行手順

旧構成からの5スキルを残し、[進行役](../.agents/skills/project-workflow/SKILL.md)、[影響調査](../.agents/skills/impact-analysis/SKILL.md)、[振り返り](../.agents/skills/reflect/SKILL.md)を追加。worktree準備と動作確認の手順も管理側・アプリ側に分けて調整した。既存の運用案より [AGENTS.md](../AGENTS.md) とこの文書を先に確認する。

参考にしたのは [pstackの対象版](https://github.com/cursor/plugins/tree/6806285baa693aa11896f68bdb1b9d12d54ff779/pstack/skills) の `poteto-mode`、`blast-radius`、`reflect` の考え方。今回の手順はこのプロジェクト向けに作成しており、pstackの導入やCursorの利用を前提としない。

次回は [READMEの依頼例](../README.md) でスキルの認識、調査だけで止まること、管理のみの変更でアプリ準備を省くことを確認する。実案件では採番や基点を確認後、作業の中断・再開、検証結果の保管、PRと資料の対応付けまでを試す。
