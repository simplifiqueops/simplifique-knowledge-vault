import json
import sqlite3
from pathlib import Path

queues = [
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json'),
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json'),
]
for path in queues:
    data = json.loads(path.read_text(encoding='utf-8'))
    print(f'\nQUEUE {path.name}')
    for item in data.get('items', []):
        request_key = (item.get('daily_request') or {}).get('request_key') or item.get('request_key')
        print(json.dumps({'order': item.get('order'), 'content_key': item.get('content_key'), 'status': item.get('status'), 'copy_gate': item.get('copy_gate'), 'request_key': request_key, 'planned_for': item.get('planned_for')}, ensure_ascii=False))

con = sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
con.row_factory = sqlite3.Row
print('\nTABLES')
for row in con.execute("SELECT name, sql FROM sqlite_master WHERE type='table' ORDER BY name"):
    print(row['name'], (row['sql'] or '')[:700].replace('\n', ' '))
print('\nSOCIAL-LIKE COUNTS')
for row in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND (name LIKE '%social%' OR name LIKE '%request%' OR name LIKE '%content%')"):
    table = row['name']
    count = con.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
    print(table, count)

print('\nSOCIAL COLUMNS')
for row in con.execute("PRAGMA table_info(social_content_requests)"):
    print(dict(row))

request_keys = []
for path in queues:
    data = json.loads(path.read_text(encoding='utf-8'))
    for item in data.get('items', []):
        key = (item.get('daily_request') or {}).get('request_key') or item.get('request_key')
        if key:
            request_keys.append(key)

print('\nMATCHED SOCIAL ROWS')
placeholders = ','.join('?' for _ in request_keys)
for row in con.execute(f"SELECT * FROM social_content_requests WHERE request_key IN ({placeholders}) ORDER BY requested_at, planned_for, request_key", request_keys):
    data = dict(row)
    for key in ('copy_text', 'sources_json', 'facts_json', 'risks_json'):
        if key in data and data[key] and len(str(data[key])) > 180:
            data[key] = str(data[key])[:180] + '…'
    print(json.dumps(data, ensure_ascii=False))

print('\nACTIVE SOCIAL ROWS')
for row in con.execute("SELECT * FROM social_content_requests WHERE status IN ('queued','copy_in_production','copy_review','changes_requested','approved_for_production','in_production') ORDER BY requested_at, planned_for, request_key"):
    data = dict(row)
    for key in ('copy_text', 'sources_json', 'facts_json', 'risks_json'):
        if key in data and data[key] and len(str(data[key])) > 180:
            data[key] = str(data[key])[:180] + '…'
    print(json.dumps(data, ensure_ascii=False))
