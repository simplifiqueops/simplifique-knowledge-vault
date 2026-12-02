import json
import sqlite3
from pathlib import Path

queue_paths = [
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json'),
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json'),
]
items = []
for queue_path in queue_paths:
    data = json.loads(queue_path.read_text(encoding='utf-8'))
    for item in data.get('items', []):
        request_key = (item.get('daily_request') or {}).get('request_key') or item.get('request_key')
        items.append({
            'queue': queue_path.name,
            'content_key': item.get('content_key'),
            'order': item.get('order'),
            'planned_for': item.get('planned_for'),
            'queue_status': item.get('status'),
            'copy_gate': item.get('copy_gate'),
            'request_key': request_key,
            'format': item.get('format'),
            'title': item.get('title'),
        })

connection = sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
connection.row_factory = sqlite3.Row
columns = [row['name'] for row in connection.execute('PRAGMA table_info(social_content_requests)')]
selected = ['request_key', 'topic_key', 'title', 'status', 'planned_for', 'decision', 'decision_note', 'updated_at', 'copy_text', 'figma_url', 'created_at']
selected = [column for column in selected if column in columns]
rows = [dict(row) for row in connection.execute(f"SELECT {','.join(selected)} FROM social_content_requests")]
by_key = {row['request_key']: row for row in rows}
for item in items:
    item['daily'] = by_key.get(item['request_key']) if item['request_key'] else None

print(json.dumps({
    'schema_columns': columns,
    'queue_items': items,
    'unmatched_daily_rows': [row for row in rows if row.get('request_key') not in {item['request_key'] for item in items}],
}, ensure_ascii=False, indent=2))
