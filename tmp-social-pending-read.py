import json
import sqlite3

keys = [
    'social-dab6063e3bd280131d5b1a63',
    'social-6ed041714934659461010b08',
    'social-06b9a28f5dd6db28d43e3ecf',
    'social-d5384a9b07966269b967802a',
]
connection = sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
connection.row_factory = sqlite3.Row
placeholders = ','.join('?' for _ in keys)
rows = [dict(row) for row in connection.execute(
    f'SELECT request_key,topic_key,status,decision,decision_note,requested_at,updated_at,planned_for FROM social_content_requests WHERE request_key IN ({placeholders}) ORDER BY requested_at',
    keys,
)]
print(json.dumps(rows, ensure_ascii=False, indent=2))
