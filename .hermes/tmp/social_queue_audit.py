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
for queue in QUEUES:
    data = json.loads(queue.read_text())
    for item in data.get('items', []):
        request = item.get('daily_request') or {}
        key = request.get('request_key') or item.get('request_key')
        if key:
            keys.append(key)

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cols = [row['name'] for row in con.execute('pragma table_info(social_content_requests)')]
selected = [name for name in ('request_key','topic_title','status','planned_for','decision','decision_note','copy_text','approved_by','approved_at','figma_url','updated_at') if name in cols]
print(json.dumps({'columns': cols}, ensure_ascii=False))
for key in keys:
    row = con.execute('select ' + ','.join(selected) + ' from social_content_requests where request_key=?', (key,)).fetchone()
    print(json.dumps({'request_key': key, 'row': dict(row) if row else None}, ensure_ascii=False))

print(json.dumps({'all_status_counts': [dict(row) for row in con.execute('select status,count(*) as count from social_content_requests group by status order by status')]}, ensure_ascii=False))
for row in con.execute("select " + ','.join(selected) + " from social_content_requests where status in ('queued','copy_in_production','copy_review','changes_requested','approved_for_production','in_production') order by requested_at, planned_for, request_key"):
    print(json.dumps({'active_row': dict(row)}, ensure_ascii=False))

pending = Path('/home/simplifique/.hermes/state/simplifique-social-requests/pending')
print(json.dumps({'pending': sorted(str(p) for p in pending.glob('*.json')) if pending.exists() else []}, ensure_ascii=False))
