"""Generate a new XLSX from the YAML source; never overwrite an existing file."""
import argparse
from datetime import date, datetime
from pathlib import Path
import re
import sys
from uuid import uuid4

import yaml
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from screen_layout import SCREEN_DEFAULTS

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_YAML = ROOT / 'docs/verification/manual-test-cases.yaml'
DEFAULT_OUTPUT_DIR = ROOT / 'docs/verification/excel'
RESULTS = {'OK', 'NG', '保留', '対象外', '未実施'}
HEADERS = ['No.', '中分類', '小分類・テスト項目', '優先度',
           '確認する利用者', '実施役割', '個別の前提', '操作・手順', '期待結果',
           '結果', '担当者', '実施日', '結果メモ']
GENERAL_PRECONDITIONS = {
    '一般ユーザーで操作できる状態', '管理者で操作できる状態', '対象の役割でログインできる状態',
    'ログイン前の状態', '複数の一般ユーザーを使える状態', '一般ユーザーと管理者を切り替えられる状態',
    '利用者・準備方法はケースの条件を確認',
}

def plain(value):
    value = str(value or '').replace('`', '').replace('**', '')
    return re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', value)

def validate(data):
    if not isinstance(data, dict) or data.get('version') != 1 or not isinstance(data.get('cases'), list):
        raise ValueError('YAMLはversion: 1とcasesの一覧を含めてください。')
    ids = set()
    required = ('id', 'large_category', 'middle_category', 'test_item', 'priority',
                'target_role', 'precondition', 'procedure', 'expected', 'executions')
    for case in data['cases']:
        if not isinstance(case, dict) or any(key not in case for key in required):
            raise ValueError(f'必須項目が不足しています: {case!r}')
        case_id = case['id']
        if not isinstance(case_id, str) or not case_id or case_id in ids:
            raise ValueError(f'IDが空または重複しています: {case_id!r}')
        ids.add(case_id)
        if not isinstance(case['executions'], list) or not case['executions']:
            raise ValueError(f'{case_id}: executionsを1件以上指定してください。')
        roles = set()
        for execution in case['executions']:
            if not isinstance(execution, dict) or not isinstance(execution.get('role'), str) or not execution['role']:
                raise ValueError(f'{case_id}: 実施役割を指定してください。')
            if execution['role'] in roles:
                raise ValueError(f'{case_id}: 実施役割が重複しています: {execution["role"]}')
            roles.add(execution['role'])
            result = execution.get('result')
            if result not in (None, '') and (not isinstance(result, str) or result not in RESULTS):
                raise ValueError(f'{case_id}: 不明な結果 {result!r}')
            value = execution.get('date')
            if value not in (None, ''):
                if isinstance(value, datetime):
                    raise ValueError(f'{case_id}: 日付には時刻を含めないでください。')
                if not isinstance(value, (date, str)):
                    raise ValueError(f'{case_id}: 日付はYYYY-MM-DDで指定してください。')
                if isinstance(value, str):
                    try: date.fromisoformat(value)
                    except ValueError as exc: raise ValueError(f'{case_id}: 不正な日付 {value!r}') from exc
            for field in ('assignee', 'notes'):
                if execution.get(field) is not None and not isinstance(execution[field], str):
                    raise ValueError(f'{case_id}: {field}は文字列で指定してください。')
    groups = data.get('screen_groups', SCREEN_DEFAULTS)
    if not isinstance(groups, list) or not groups:
        raise ValueError('screen_groupsに画面ごとのシート名と共通前提を指定してください。')
    categories, sheet_names = set(), {'実施上の注意'}
    for group in groups:
        if not isinstance(group, dict) or any(not isinstance(group.get(k), str) or not group[k] for k in ('category', 'sheet', 'precondition')):
            raise ValueError('各screen_groupsにcategory、sheet、preconditionを指定してください。')
        if group['category'] in categories or group['sheet'].casefold() in {name.casefold() for name in sheet_names}:
            raise ValueError(f'画面分類またはシート名が重複しています: {group}')
        if len(group['sheet']) > 31 or re.search(r'[\\/*?:\[\]]', group['sheet']):
            raise ValueError(f'Excelで使用できないシート名です: {group["sheet"]}')
        categories.add(group['category']); sheet_names.add(group['sheet'])
    missing = {case['large_category'] for case in data['cases']} - categories
    if missing: raise ValueError(f'画面の共通前提がありません: {sorted(missing)}')
    conditions = data.get('case_preconditions', {})
    if not isinstance(conditions, dict): raise ValueError('case_preconditionsはケースIDごとの辞書にしてください。')
    if set(conditions) - ids: raise ValueError(f'存在しないケースIDの前提があります: {sorted(set(conditions) - ids)}')
    if any(not isinstance(value, str) for value in conditions.values()):
        raise ValueError('case_preconditionsの値は文字列にしてください。')
    return len(ids)

def row_height(values, widths):
    def units(text):
        return sum(2 if ord(c) > 255 else 1 for c in str(text or ''))
    lines = max((max(1, (units(v) + int(widths[i])-2) // (int(widths[i])-1))
                 for i, v in enumerate(values)), default=1)
    return min(180, max(30, 16 * lines + 8))

def write_sheet(workbook, data, group, cases, first=False):
    ws = workbook.active if first else workbook.create_sheet()
    ws.title = group['sheet']
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 80
    ws.freeze_panes = 'C6'
    widths = [12, 20, 29, 10, 21, 19, 45, 68, 68, 11, 16, 15, 40]
    for index, width in enumerate(widths, 1): ws.column_dimensions[get_column_letter(index)].width = width
    ws.merge_cells('A1:M1')
    ws['A1'] = f'{data.get("title", "テスト項目書")} / {group["category"]}'
    ws['A1'].font = Font(name='Meiryo', size=17, bold=True, color='FFFFFF')
    ws['A1'].fill = PatternFill('solid', fgColor='173D54')
    ws['A1'].alignment = Alignment(vertical='center')
    ws.row_dimensions[1].height = 32
    ws.merge_cells('A2:M2')
    ws['A2'] = '共通環境：普段のデータと異なる専用の試験用DBを使用。結果・担当者・実施日はYAMLで管理。'
    ws['A2'].font = Font(name='Meiryo', size=10, color='435B6A')
    ws['A2'].alignment = Alignment(vertical='center')
    ws.row_dimensions[2].height = 25
    ws.merge_cells('A3:M3')
    ws['A3'] = '画面の共通前提：' + group['precondition']
    ws['A3'].font = Font(name='Meiryo', size=10, bold=True, color='245A70')
    ws['A3'].alignment = Alignment(vertical='center', wrap_text=True)
    ws['A3'].fill = PatternFill('solid', fgColor='EAF4F7')
    ws.row_dimensions[3].height = 32
    ws.merge_cells('A4:M4')
    row_count = sum(len(case['executions']) for case in cases)
    ws['A4'] = f'ケース {len(cases)}件 / 実施行 {row_count}件　共通ケースは一般・管理者を別行に表示'
    ws['A4'].font = Font(name='Meiryo', size=10, color='435B6A')
    ws['A4'].alignment = Alignment(vertical='center')
    ws.row_dimensions[4].height = 22
    header_fill = PatternFill('solid', fgColor='245A70')
    for column, value in enumerate(HEADERS, 1):
        cell = ws.cell(5, column, value)
        cell.font = Font(name='Meiryo', size=10, bold=True, color='FFFFFF')
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[5].height = 30
    soft = Side(style='hair', color='D8E3E9')
    row_index = 6
    for case in cases:
        for execution in case['executions']:
            date_value = execution.get('date')
            if isinstance(date_value, str) and date_value: date_value = date.fromisoformat(date_value)
            original = case['precondition']
            specific = data.get('case_preconditions', {}).get(case['id'], '')
            extra = original if original not in GENERAL_PRECONDITIONS else ''
            case_precondition = '\n'.join(dict.fromkeys(part for part in (specific, extra) if part))
            values = [case['id'], case['middle_category'], case['test_item'],
                      case['priority'], case['target_role'], execution['role'], case_precondition,
                      case['procedure'], case['expected'], execution.get('result'),
                      execution.get('assignee'), date_value, execution.get('notes')]
            for column, value in enumerate(values, 1):
                if isinstance(value, str): value = plain(value)
                cell = ws.cell(row_index, column, value)
                if isinstance(value, str): cell.data_type = 's'
                cell.font = Font(name='Meiryo', size=10, color='243946', bold=(column == 1))
                cell.fill = PatternFill('solid', fgColor='F2F7F9' if row_index % 2 == 0 else 'FFFFFF')
                cell.alignment = Alignment(horizontal='center' if column in (1, 4, 6, 10, 12) else 'left',
                                           vertical='center', wrap_text=True)
                cell.border = Border(bottom=soft)
                if column == 12: cell.number_format = 'yyyy/mm/dd'
            ws.row_dimensions[row_index].height = row_height(values, widths)
            row_index += 1
    ws.auto_filter.ref = f'A5:M{row_index-1}'
    green = PatternFill('solid', fgColor='DFF2E7')
    red = PatternFill('solid', fgColor='FCE5E5')
    yellow = PatternFill('solid', fgColor='FFF3CF')
    if row_index > 6:
        ws.conditional_formatting.add(f'J6:J{row_index-1}', CellIsRule(operator='equal', formula=['"OK"'], fill=green))
        ws.conditional_formatting.add(f'J6:J{row_index-1}', CellIsRule(operator='equal', formula=['"NG"'], fill=red))
        ws.conditional_formatting.add(f'J6:J{row_index-1}', CellIsRule(operator='equal', formula=['"保留"'], fill=yellow))
    return row_count

def write_notes(workbook, data):
    ws = workbook.create_sheet('実施上の注意')
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 90
    for i, width in enumerate([26, 72, 72], 1): ws.column_dimensions[get_column_letter(i)].width = width
    ws.merge_cells('A1:C1')
    ws['A1'] = '実施上の注意'
    ws['A1'].font = Font(name='Meiryo', size=16, bold=True, color='FFFFFF')
    ws['A1'].fill = PatternFill('solid', fgColor='173D54')
    ws.row_dimensions[1].height = 30
    rows = [
        ('YAMLを正本にする', '結果・担当者・実施日・メモはYAMLの各executionsに記録してからExcelを新規出力する。Excelだけに入力した内容はYAMLに反映されない。', ''),
        ('未実施', '結果・担当者・実施日は未入力。OK・NG・保留・対象外・未実施を必要に応じてYAMLに記録する。', ''),
        ('共通ケース', '一般・管理者で別々に確認する候補は、同じケースIDを役割別に表示する。実行するかは一覧をレビューして決める。', ''),
        ('テスト用データ', '普段のデータと異なる専用DBを使う。期限の未来日テストも専用DBで行う。', ''),
        ('個別の前提', '空欄は個別条件がないことを保証しない。操作・手順も確認し、不足する条件はYAMLに追記する。', ''),
        ('重複操作の扱い', '前提・役割・画面・状態・経路・期待結果が同じで、確認結果を参照できるときのみ、重複操作を省略する。', ''),
    ]
    for index, values in enumerate(rows, 3):
        ws.cell(index, 1, values[0]); ws.merge_cells(start_row=index, start_column=2, end_row=index, end_column=3)
        ws.cell(index, 2, values[1]); ws.row_dimensions[index].height = 34
        for cell in (ws.cell(index,1),ws.cell(index,2)):
            cell.font = Font(name='Meiryo', size=10, color='243946', bold=cell.column == 1)
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.fill = PatternFill('solid', fgColor='F2F7F9' if index % 2 else 'FFFFFF')
    ws.append([])
    header_row=10
    for i,v in enumerate(('対象ケース', 'まとめられる候補と条件', '別に確認が必要なこと'),1):
        cell=ws.cell(header_row,i,v); cell.fill=PatternFill('solid',fgColor='245A70')
        cell.font=Font(name='Meiryo',size=10,bold=True,color='FFFFFF'); cell.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
    ws.row_dimensions[header_row].height=26
    for idx, note in enumerate(data.get('overlap_notes', []), header_row+1):
        values=[note.get('cases',''),note.get('shared',''),note.get('distinct','')]
        for col,val in enumerate(values,1):
            cell=ws.cell(idx,col,plain(val)); cell.data_type='s'; cell.font=Font(name='Meiryo',size=10,color='243946',bold=col==1)
            cell.fill=PatternFill('solid',fgColor='F2F7F9' if idx%2==0 else 'FFFFFF')
            cell.alignment=Alignment(vertical='center',wrap_text=True)
        ws.row_dimensions[idx].height=row_height(values,[26,72,72])
    ws.freeze_panes='A11'

def main():
    parser=argparse.ArgumentParser(description='YAMLから新しいExcelテスト項目書を作成します。')
    parser.add_argument('--input',type=Path,default=DEFAULT_YAML)
    parser.add_argument('--output',type=Path,help='出力先。既存ファイルは上書きしません。')
    args=parser.parse_args()
    with args.input.open(encoding='utf-8') as stream: data=yaml.safe_load(stream)
    count=validate(data)
    output=args.output or DEFAULT_OUTPUT_DIR / f'test-cases-{datetime.now():%Y%m%d-%H%M%S}-{uuid4().hex[:8]}.xlsx'
    output.parent.mkdir(parents=True,exist_ok=True)
    wb=Workbook()
    rows = 0
    for index, group in enumerate(data.get('screen_groups', SCREEN_DEFAULTS)):
        cases = [case for case in data['cases'] if case['large_category'] == group['category']]
        rows += write_sheet(wb, data, group, cases, first=index == 0)
    write_notes(wb,data)
    try:
        with output.open('xb') as stream: wb.save(stream)
    except FileExistsError:
        print(f'既存ファイルを保護するため上書きしません: {output}',file=sys.stderr)
        return 1
    print(f'Created: {output.resolve()}\nCases: {count}; execution rows: {rows}')
    return 0

if __name__ == '__main__':
    try: raise SystemExit(main())
    except (OSError, yaml.YAMLError, ValueError) as exc:
        print(f'出力できません: {exc}',file=sys.stderr)
        raise SystemExit(1)
