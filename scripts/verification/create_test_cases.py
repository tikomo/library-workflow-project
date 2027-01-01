"""Create the initial YAML from the reviewed Markdown. Never replaces a file."""
from pathlib import Path
import re
import sys
import yaml
from screen_layout import SCREEN_DEFAULTS

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/verification/manual-test-cases.md'
DEST = ROOT / 'docs/verification/manual-test-cases.yaml'

LABELS = {
    'L': 'ログイン画面表示|一般ユーザーログイン|管理者ログイン|存在しないログイン名|誤ったパスワード|空欄のログイン|停止ユーザーのログイン',
    'C': '一般ユーザーのメニュー|管理者のメニュー|メニュー切替|ログアウト|再読み込み|通知なし表示|共通欄から通知クリア|複数通知のクリア|通知なしのクリア|入力エラー表示',
    'D': '貸出なしの一覧|貸出中の本の表示|他ユーザーの貸出非表示|本の返却|未選択で返却|複数貸出から1冊返却|期限当日の状態|期限翌日の状態',
    'B': '検索画面の表示|空欄検索|タイトル検索|著者検索|管理番号検索|検索結果なし|本の貸出|未選択で貸出|貸出者の表示|貸出中の本を借りる|複数冊の貸出|停止蔵書の非表示',
    'M': '管理画面の表示|本の登録画面|本の登録|本の必須入力|管理番号の重複|本の登録を閉じる|未選択で本を編集|本の編集|編集時の管理番号|ISBNの表編集|未選択で蔵書追加|蔵書追加|蔵書追加の入力エラー|貸出履歴なし|返却後の貸出履歴|未返却の貸出履歴|蔵書の利用停止|貸出中の蔵書を停止|期限超過の絞り込み|蔵書の検索|貸出と利用停止の同時操作',
    'U': 'ユーザー一覧|ユーザー登録画面|ユーザーの登録|ユーザーの必須入力|ログイン名の重複|ユーザー登録を閉じる|未選択で編集|表示名の変更|ユーザーの利用停止|貸出中ユーザーを停止|自分自身の停止|自分自身の権限変更|ユーザーの役割変更',
    'N': '通知なしの履歴|利用者別の通知|履歴から通知クリア|未選択で通知クリア|クリア済みの再クリア|期限当日の通知|期限翌日の通知|通知の重複防止|返却済み本の通知|基準日の入力形式|別メッセージ表示中のクリア',
    'X': '役割をまたぐ貸出情報|返却後の再貸出|役割別メニューの比較|画面幅|サーバー接続失敗|管理機能への直接アクセス',
}

GROUPS = {
    'L': [(1, '画面表示'), (7, 'ログイン')],
    'C': [(3, 'メニュー'), (5, 'ログアウト・継続'), (9, 'メッセージ'), (10, 'エラー表示')],
    'D': [(3, '貸出一覧'), (6, '返却'), (8, '期限表示')],
    'B': [(1, '画面表示'), (6, '検索'), (11, '貸出'), (12, '利用停止')],
    'M': [(1, '画面表示'), (6, '本の登録'), (10, '本の編集'), (13, '蔵書追加'), (16, '貸出履歴'), (18, '利用停止'), (20, '検索'), (21, '同時操作')],
    'U': [(1, '一覧'), (6, '登録'), (8, '編集'), (12, '利用停止・権限'), (13, '役割変更')],
    'N': [(5, 'メッセージ履歴'), (10, '期限通知'), (11, '表示とクリア')],
    'X': [(2, '貸出・返却'), (3, '権限'), (4, '画面幅'), (5, '接続エラー'), (6, 'アクセス権限')],
}

def role_precondition(role):
    if role == '一般': return '一般ユーザーで操作できる状態'
    if role == '管理者': return '管理者で操作できる状態'
    if role == '共通': return '対象の役割でログインできる状態'
    if role == '未ログイン': return 'ログイン前の状態'
    if role == '一般（複数人）': return '複数の一般ユーザーを使える状態'
    if role in ('一般＋管理者', '管理者＋一般'): return '一般ユーザーと管理者を切り替えられる状態'
    return '利用者・準備方法はケースの条件を確認'

def main():
    labels = {prefix: values.split('|') for prefix, values in LABELS.items()}
    heading = None
    cases = []
    source_text = SOURCE.read_text(encoding='utf-8')
    for line in source_text.splitlines():
        section = re.match(r'^## \d+\. (.+)$', line)
        if section:
            heading = section.group(1)
            continue
        row = re.match(r'^\| ([A-Z]+-\d{2}) \| (P[123]) \| (.*?) \| (.*?) \| (.*?) \|$', line)
        if not row: continue
        case_id, priority, role, action, expected = row.groups()
        prefix, number = case_id.split('-')
        try:
            title = labels[prefix][int(number)-1]
            group = next(label for end, label in GROUPS[prefix] if int(number) <= end)
        except (KeyError, IndexError): raise ValueError(f'No item label for {case_id}')
        execution_roles = ['一般', '管理者'] if role == '共通' else [role]
        cases.append({
            'id': case_id,
            'large_category': heading,
            'middle_category': group,
            'test_item': title,
            'priority': priority,
            'target_role': role,
            'precondition': 'ログイン前の状態' if case_id in ('L-02', 'L-03') else role_precondition(role),
            'procedure': action.replace('`', ''),
            'expected': expected.replace('`', '').replace('**', ''),
            'executions': [{'role': execution_role, 'result': None, 'assignee': None, 'date': None, 'notes': None} for execution_role in execution_roles],
        })
    if len(cases) != 88 or len({case['id'] for case in cases}) != 88:
        raise ValueError(f'Expected 88 unique cases, got {len(cases)}')
    overlap_section = source_text.split('## 重複する操作と省略の考え方', 1)[1].split('## 1.', 1)[0]
    overlap_notes = []
    for line in overlap_section.splitlines():
        row = re.match(r'^\| (.*?) \| (.*?) \| (.*?) \|$', line)
        if row and row.group(1) not in ('対象', '---'):
            overlap_notes.append({'cases': row.group(1), 'shared': row.group(2), 'distinct': row.group(3)})
    if len(overlap_notes) != 7:
        raise ValueError(f'Expected 7 overlap notes, got {len(overlap_notes)}')
    data = {'version': 1, 'title': '図書館アプリ テスト項目書',
            'source': 'docs/verification/manual-test-cases.md',
            'notes': 'ケース別の詳しい事前状態は操作・手順にも記載。実施結果はexecutionsに記録する。',
            'screen_groups': SCREEN_DEFAULTS, 'case_preconditions': {},
            'overlap_notes': overlap_notes, 'cases': cases}
    try:
        with DEST.open('x', encoding='utf-8', newline='\n') as stream:
            yaml.safe_dump(data, stream, allow_unicode=True, sort_keys=False, width=120)
    except FileExistsError:
        print(f'既存ファイルを保護するため作成しません: {DEST}', file=sys.stderr)
        return 1
    print(f'Created {DEST}: {len(cases)} cases, {sum(len(c["executions"]) for c in cases)} execution rows')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
