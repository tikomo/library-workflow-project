"""Fallback layout for earlier YAML files without screen_groups."""

SCREEN_DEFAULTS = [
    {'category': 'ログイン画面', 'sheet': '01_ログイン', 'precondition': '専用の試験環境でアプリを開き、ログイン前の画面を表示する。'},
    {'category': 'ログイン後の共通枠', 'sheet': '02_共通枠', 'precondition': '専用の試験環境でケースに指定された役割でログインする。'},
    {'category': 'ダッシュボード：自分の貸出・返却', 'sheet': '03_ダッシュボード', 'precondition': '一般ユーザーでログインし、ダッシュボードを表示する。'},
    {'category': '蔵書検索：一般ユーザー', 'sheet': '04_蔵書検索', 'precondition': '一般ユーザーでログインし、蔵書検索を開く。'},
    {'category': '蔵書マスター管理：管理者', 'sheet': '05_蔵書マスター', 'precondition': '管理者でログインし、蔵書マスター管理を開く。'},
    {'category': 'ユーザー管理：管理者', 'sheet': '06_ユーザー管理', 'precondition': '管理者でログインし、ユーザー管理を開く。'},
    {'category': 'メッセージ履歴と期限通知', 'sheet': '07_メッセージ・通知', 'precondition': 'ケースに指定された役割でログインする。期限確認の手動実行はDevelopment環境で行う。'},
    {'category': '画面横断・環境の候補', 'sheet': '08_画面横断', 'precondition': '各ケースに必要な利用者と接続状態を用意する。'},
]
