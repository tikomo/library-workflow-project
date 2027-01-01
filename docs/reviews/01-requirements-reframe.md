# 要件定義書チェック：reframeを応用した試行

対象：[要件定義書](../requirements/requirements.md)。レビュー時点の内容を読んだ記録。アプリは未実装。要件定義書は変更していない。

方法：[pstackのreframe](https://github.com/cursor/plugins/blob/main/pstack/skills/reframe/SKILL.md)を参考に、要件の明確化に焦点を当てた[試作スキル](../../.agents/skills/reframe-requirements/SKILL.md)をこのセッションで読み、適用した。これはオリジナルのままの実行や公式移植ではない。

## 確認できた方向

学習用の図書館アプリ。一般ユーザーは蔵書を探し、自分で借り、ダッシュボードから返す。管理者は本とユーザーを管理し、貸出状況と履歴を見る。ほかの一般ユーザーにも、貸出中の本を誰が借りているか表示する。予約は対象外。通知の期限確認や履歴も扱う。

## 設計に進む前に話すとよい点

以下は、抜けていること自体が誤りという意味ではない。要件書は細部を後回しにする方針なので、実装の形や確認方法に影響する未決定事項として挙げる。

### 1. 同じ本を複数冊持てるか

要件書「業務ルールとして検討すること」は同一タイトルの複数冊を未決定としている。一冊だけの想定なら「本」と「貸し出す一冊」を同じものとして扱える。複数冊を扱うなら、同じタイトルでも1冊ずつ貸出中・返却済みを区別する必要がある。どちらも可能だが、データ構造と一覧表示が変わるため、基本設計で先に決めたい。

### 2. 同じ本を同時に借りようとした場合

要件書「蔵書の検索・一覧」は利用者が自分で借りるとしている。一冊しかない本を2人がほぼ同時に選ぶ場合、片方が先に借りた後、もう片方へ何を知らせるかは未定。例として「先に貸出が確定した方だけ成功し、もう一方には借りられなかった理由を表示する」が考えられる。実現方法や厳密な同時操作の対応範囲は基本設計で検討する。

### 3. 貸出者の表示と履歴の範囲

要件書は他の一般ユーザーに**現在誰が借りているか**を表示すると決めている。一方、過去の貸出履歴は管理者が確認する想定で、一般ユーザーが過去の利用者まで見るとは決まっていない。表示名として何を使うかも未定。現在の貸出者を見せるという意図を保ちつつ、一般ユーザーには過去履歴を見せるかどうかを区別したい。

### 4. 通知は「表示を消す」と「履歴を消す」で意味が違う

要件書「ログイン後の画面構成と編集方法」は通知のクリアを求める一方、クリア後の履歴は未定。例えば、ユーザーが期限超過の通知を閉じた後、履歴からも消えるのか、履歴には残るのかで実装と確認方法が変わる。通知の表示内容は一般ユーザー本人のものに限る方針だが、管理者が他人の通知を閲覧するかも未定。

### 5. 期限確認の実行条件と重複

要件書は定期実行と手動実行を候補とし、通知の重複や停止中の扱いを未定としている。例として、同じ期限超過を午前0時とテスト用手動実行の両方で検出したときに、通知を1件にするか複数件にするか。またアプリ停止中に予定時刻を過ぎた場合、次の起動時に検出するか。これらは通知の期待結果を決める際に必要。貸出期間の日数などは後でよい。

### 6. 表の直接編集は対象を選ぶ

要件書はダイアログ編集と表上編集の両方を試したい一方、表編集の対象は未定。例えば貸出履歴の日付を自由に変更すると、履歴が「実際に起きたこと」と異なる可能性がある。学習用として編集してもよいが、履歴の意味を決めたうえで、どの画面のどの項目を表で編集するか選ぶとよい。

## 後でよい点

検索項目、見た目の細部、貸出期間を何日とするか、履歴表示をダイアログにするか、テストをどこまで自動化するかは、現在の合意を覆さず基本設計・実装時に決められる。予約や商用向け認証を追加する必要もない。

## 用語で整理する

用語は今回のアプリを考えるためのもの。リンク先の実製品の機能をそのまま実装するという意味ではない。

| 用語 | このアプリとの関係 | 確認した例 |
| --- | --- | --- |
| 貸出（loan / checkout） | 利用者が本を借りた記録。 | [OCLC：貸出方針](https://help-nl.oclc.org/Library_Management/WorldShare_Circulation/Group_aware_for_consortia/Circulation_policies_for_group_aware_libraries) |
| 返却（check-in） | 貸出中の本を返却済みにする操作。 | [OCLC：貸出・返却時の通知](https://help-nl.oclc.org/Library_Management/WorldShare_Circulation/Group_aware_for_consortia/Circulation_policies_for_group_aware_libraries) |
| 貸出期間（loan period） | 貸出日から返却期限を決めるための期間。 | [OCLC：貸出方針](https://help-nl.oclc.org/Library_Management/WorldShare_Circulation/Group_aware_for_consortia/Circulation_policies_for_group_aware_libraries) |
| 期限超過通知（overdue notification） | 期限を過ぎた利用者に知らせるもの。 | [OCLC：期限超過通知](https://help-nl.oclc.org/Library_Management/WorldShare_Circulation/Group_aware_for_consortia/Circulation_policies_for_group_aware_libraries) |
| 利用者種別（patron type） | 管理者・一般ユーザーのような区別を考える手がかり。ただし図書館利用者の区分とアプリ権限は同じとは限らない。 | [OCLC：利用者種別方針](https://help-nl.oclc.org/Library_Management/WorldShare_Circulation/OCLC_Service_Configuration_WMS_Circulation/Patron_Type_Policy/Patron_Type_Policy) |
| 機能要件 | 本を借りる、返すなど、アプリがすること。 | [Microsoft：要件の種類](https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/process-focused-solution-define-requirements) |
| 非機能要件 | 使いやすさや安全性など、機能をどう提供するかに関わる条件。 | [Microsoft：要件の種類](https://learn.microsoft.com/en-us/dynamics365/guidance/implementation-guide/process-focused-solution-define-requirements) |
| 受け入れ条件（acceptance criteria） | 「期限切れの未返却本があると通知が表示される」など、期待どおりか判断する条件。 | [Microsoft：テストの用語](https://learn.microsoft.com/en-us/azure/well-architected/design-guides/testing) |
| 再試行と重複排除 | 期限チェックが再実行されたときの通知重複を考えるための概念。 | [Microsoft：Scheduler Agent Supervisor](https://learn.microsoft.com/en-us/azure/architecture/patterns/scheduler-agent-supervisor) |

## 別の分野から考える

1. **図書館の貸出管理**：OCLCの貸出方針にも貸出期間・利用者・期限超過通知が登場する。ただし実際の図書館には、この学習アプリで扱わない窓口業務や制度もある。［[OCLC](https://help-nl.oclc.org/Library_Management/WorldShare_Circulation/Group_aware_for_consortia/Circulation_policies_for_group_aware_libraries)］
2. **定期処理の再試行**：処理の失敗や再実行、重複排除を考える観点は期限確認に役立つ。ただし本格的な分散システム向けの仕組みをこの小さなアプリに導入する必要はない。［[Microsoft](https://learn.microsoft.com/en-us/azure/architecture/patterns/scheduler-agent-supervisor)］
3. **受け入れテスト**：利用者の操作と期待結果を結び付ける考え方は「借りる→一覧に表示→返す→履歴に残る」の確認に役立つ。ただし現時点で全シナリオを自動化する必要はない。［[Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/design-guides/testing)］

## 要件の捉え直し

図書館の本を題材に、管理者と利用者の権限、貸出・返却の状態、履歴と通知を扱う学習用Webアプリ。利用者は自分で借りて返し、現在の貸出者をほかの利用者にも表示する。予約は扱わない。複数冊の管理、通知の詳細、表編集の対象などはこれから相談する。

このレビューは文書から考えられる確認点であり、抜け漏れがすべてなくなった証明ではない。アプリやスキルの自動起動を実行して検証したものでもない。
