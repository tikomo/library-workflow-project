---
name: project-workflow
description: 図書館プロジェクトの開発・保守依頼を受け、管理IssueやIssueなしのTASKを調査、準備、修正、検証、PR、再開へ案内する。作業対象と今回進める範囲を判断するときに使う。
---

# 図書館プロジェクトの進行

管理側の [AGENTS.md](../../../AGENTS.md) と [移行状況](../../../docs/workflow-migration.md) を確認する。ここでの手順は試行中。依頼が限定されていれば、その工程だけを行う。説明や例に登場する操作を実行許可と解釈しない。

## 入口

1. **目的と終了点**を捉える。調査や提案だけなら[調査](playbooks/investigation.md)へ。「待って」「自分で試す」や再開依頼は[引き継ぎ](playbooks/resume.md)へ。「PRの確認」「マージ後の整理」は[完了確認](playbooks/completion.md)へ。単独の影響調査や振り返りは該当スキルだけを使う。調査と修正の両方を依頼された場合は、調査結果を修正に引き継ぐ。
2. **対象**を「管理のみ」「アプリのみ」「両方」「要確認」に分ける。管理は `tikomo/library-workflow-project` の資料・スキル・生成ツール、アプリは `tikomo/library-workflow-app` の実装・実行テスト。参照する場所、変更する場所、管理記録の保存先を別々に示す。管理だけならアプリの準備を省く。対象不明なら資料から絞り込み、変更に必要な点だけ質問する。
3. **識別子**は案件として進めるときに確認する。アプリの初回cloneだけなら[作業場所の準備](../prepare-issue-worktree/SKILL.md)へ直接進み、採番やブランチ作成はしない。管理Issueは `tikomo/library-workflow-project#番号` とURLを使い、取得できない内容を補わない。新規Issueは案の確認を経て依頼範囲内で作成。Issueなしは `TASK-001` 形式。既存番号・同じ目的の作業メモ・ブランチ・PRを照合し、再開できるものを重複作成しない。採番元が未決定の間は候補とし、ローカルの最大値だけで確定しない。既に指定された番号でも別件に使用中なら止める。
4. **種別**を目的で選び、該当の手順だけを読む。誤動作は[fix](playbooks/fix.md)、新しい振る舞いは[feature](playbooks/feature.md)、緊急対応は[hotfix](playbooks/hotfix.md)、資料や運用手順のみなら[documentation](playbooks/documentation.md)。見た目だけの変更など分類が曖昧なら候補を説明する。種別からブランチ名や配置を自動決定しない。

## 変更を進めるとき

- **計画** — 識別子・対象・終了点・完了条件を短く共有する。管理側への記録を含む依頼なら、合意した場所に[作業メモ](references/work-note.md)を作る。例は `fix/task-001/README.md`。番号・保存先が未確定なら会話で案を示し、確定が必要な操作だけ保留する。アプリだけの修正依頼で管理側に無断で書かない。
- **設計と影響** — 不明な要件には [reframe-requirements](../reframe-requirements/SKILL.md)、設計判断には [architect-design-review](../architect-design-review/SKILL.md) を使う。[impact-analysis](../impact-analysis/SKILL.md) で実装前に影響と確認方法を整理する。軽微な修正は作業メモに要点をまとめてよい。
- **作業場所** — コードはbareからも読める。アプリの編集・実行環境が必要になったら [prepare-issue-worktree](../prepare-issue-worktree/SKILL.md) を使う。準備までの依頼はここで終了。管理側は管理側のブランチ・差分を別に確認する。
- **実装と検証** — 対象の差分だけを作り、変更前の想定と実際の影響を照合する。必要に応じて [manual-testing](../manual-testing/SKILL.md) でケースを設計し、[verify-library-app](../verify-library-app/SKILL.md) で画面を確認する。実施結果・未実施・失敗を分ける。
- **終了** — [完了確認](playbooks/completion.md) に従い依頼範囲で止める。継続的に改善できる点は [reflect](../reflect/SKILL.md) で提案する。コミット、push、PR、マージ、スキル編集の許可を前工程から推定しない。

各区切りで「識別子／対象／確認済み／未確認・保留／次の一手」を簡潔に伝える。作業メモの更新が範囲内なら同じ内容を記録する。
