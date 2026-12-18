import json
import sqlite3
from pathlib import Path

DB = Path('/home/simplifique/apps/daily-dashboard/data/users.db')
QUEUES = [
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json'),
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json'),
]
queue_items = []
request_keys = set()
for queue in QUEUES:
    data = json.loads(queue.read_text(encoding='utf-8'))
    for item in data.get('items', []):
        request = item.get('daily_request') or {}
        request_key = request.get('request_key') or item.get('request_key')
        if request_key:
            request_keys.add(request_key)
        queue_items.append({
            'queue': queue.name,
            'content_key': item.get('content_key'),
            'request_key': request_key,
            'queue_status': item.get('status'),
            'copy_gate': item.get('copy_gate'),
            'planned_for': item.get('planned_for'),
            'order': item.get('order'),
        })

with sqlite3.connect(f'file:{DB}?mode=ro', uri=True) as db:
    db.row_factory = sqlite3.Row
    placeholders = ','.join('?' for _ in request_keys)
    matched = db.execute(
        f'''SELECT request_key, topic_key, topic_title, desired_format, status,
                   requested_at, updated_at, planned_for, decision, decision_note,
                   approved_by, approved_at, figma_url,
                   CASE WHEN copy_text IS NULL OR copy_text = '' THEN 0 ELSE 1 END AS has_copy_text
            FROM social_content_requests
            WHERE request_key IN ({placeholders})
            ORDER BY requested_at, COALESCE(planned_for, ''), request_key''',
        tuple(sorted(request_keys)),
    ).fetchall() if request_keys else []
    active = db.execute(
        '''SELECT request_key, topic_key, topic_title, desired_format, status,
                  requested_at, updated_at, planned_for, decision, decision_note,
                  approved_by, approved_at, figma_url,
                  CASE WHEN copy_text IS NULL OR copy_text = '' THEN 0 ELSE 1 END AS has_copy_text
           FROM social_content_requests
           WHERE status IN ('queued','copy_in_production','copy_review','changes_requested',
                            'approved_for_production','in_production')
           ORDER BY requested_at, COALESCE(planned_for, ''), request_key'''
    ).fetchall()

by_key = {row['request_key']: dict(row) for row in matched}
reconciled = []
for item in queue_items:
    reconciled.append({**item, 'daily': by_key.get(item['request_key'])})

print(json.dumps({
    'queue_items': len(queue_items),
    'queue_request_keys': len(request_keys),
    'matched_daily': len(matched),
    'active_daily_all': [dict(row) for row in active],
    'reconciled': reconciled,
}, ensure_ascii=False, indent=2))
