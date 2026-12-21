#!/usr/bin/env python3
import json
import sqlite3
from pathlib import Path

DB = Path('/home/simplifique/apps/daily-dashboard/data/users.db')
QUEUES = [
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json'),
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json'),
]
keys = []
for path in QUEUES:
    data = json.loads(path.read_text(encoding='utf-8'))
    for item in data.get('items', []):
        req = (item.get('daily_request') or {}).get('request_key')
        if req:
            keys.append(req)

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
rows = conn.execute('''
SELECT request_key, topic_key, topic_title, desired_format, status, planned_for,
       decision, decision_note, approved_by, approved_at, figma_url,
       requested_at, updated_at, copy_text
FROM social_content_requests
ORDER BY requested_at, planned_for, request_key
''').fetchall()
for row in rows:
    record = dict(row)
    record['in_queue'] = record['request_key'] in keys
    copy_text = record.pop('copy_text')
    record['copy_text_present'] = bool(copy_text)
    print(json.dumps(record, ensure_ascii=False, default=str))
print(json.dumps({'db_count': len(rows), 'queue_request_keys': len(keys), 'queue_unique_request_keys': len(set(keys))}, ensure_ascii=False))
