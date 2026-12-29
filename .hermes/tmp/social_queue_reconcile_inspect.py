import json
import os
import sqlite3
from pathlib import Path

queue_paths = [
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json'),
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json'),
]
for path in queue_paths:
    data = json.loads(path.read_text())
    print(f'QUEUE\t{path.name}\t{len(data.get("items", []))}')
    for item in data.get('items', []):
        status = item.get('status')
        copy_gate = item.get('copy_gate')
        request_key = (item.get('daily_request') or {}).get('request_key') or item.get('request_key')
        if status not in {'ready', 'completed', 'deferred_video', 'discarded', 'published', 'scheduled'} or copy_gate in {'copy_review', 'changes_requested', 'approved_for_production'}:
            print('ITEM\t' + json.dumps({
                'queue': path.name,
                'content_key': item.get('content_key'),
                'order': item.get('order'),
                'status': status,
                'copy_gate': copy_gate,
                'request_key': request_key,
                'planned_for': item.get('planned_for'),
                'format': item.get('format'),
                'title': item.get('title'),
            }, ensure_ascii=False))

connection = sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
connection.row_factory = sqlite3.Row
tables = [row[0] for row in connection.execute("select name from sqlite_master where type='table' order by name")]
print('TABLES\t' + json.dumps(tables))
for table in tables:
    columns = [row[1] for row in connection.execute(f'pragma table_info("{table}")')]
    if any(('request' in column or 'copy' in column or 'social' in column or column == 'status') for column in columns):
        print('TABLE\t' + table + '\t' + json.dumps(columns))
        for row in connection.execute(f'SELECT * FROM "{table}" ORDER BY rowid DESC LIMIT 20'):
            print('ROW\t' + table + '\t' + json.dumps(dict(row), ensure_ascii=False, default=str))
connection.close()
