import json
import os
import sqlite3
from pathlib import Path

DB = Path('/home/simplifique/apps/daily-dashboard/data/users.db')
PENDING = Path('/home/simplifique/.hermes/state/simplifique-social-requests/pending')
CANONICAL = 'social-d5384a9b07966269b967802a'
KEYS = [
    'social-06b9a28f5dd6db28d43e3ecf',
    'social-6ed041714934659461010b08',
    'social-dab6063e3bd280131d5b1a63',
]
NOW = '2026-12-01T06:15:13-03:00'

payloads = []
for key in KEYS:
    path = PENDING / f'{key}.json'
    payload = json.loads(path.read_text(encoding='utf-8'))
    if payload.get('request_key') != key:
        raise RuntimeError(f'request_key mismatch: {path}')
    if payload.get('topic_key') != 'automation-governance-2026-09':
        raise RuntimeError(f'unexpected topic_key: {path}')
    payloads.append((path, payload))

connection = sqlite3.connect(DB)
connection.row_factory = sqlite3.Row
try:
    connection.execute('BEGIN IMMEDIATE')
    canonical = connection.execute(
        'SELECT * FROM social_content_requests WHERE request_key=?', (CANONICAL,)
    ).fetchone()
    if canonical is None or canonical['status'] != 'ready' or canonical['topic_key'] != 'automation-governance-2026-09':
        raise RuntimeError('canonical request is unavailable or not ready')
    for path, payload in payloads:
        existing = connection.execute(
            'SELECT request_key,status,topic_key FROM social_content_requests WHERE request_key=?',
            (payload['request_key'],),
        ).fetchone()
        if existing is not None:
            if existing['status'] != 'discarded' or existing['topic_key'] != canonical['topic_key']:
                raise RuntimeError(f'conflicting existing request: {payload["request_key"]}')
            continue
        snapshot = payload['topic_snapshot']
        connection.execute(
            '''INSERT INTO social_content_requests
               (request_key,user_id,topic_key,topic_title,sources_json,facts_json,risks_json,
                desired_format,copy_text,planned_for,decision,decision_note,approved_by,approved_at,
                figma_url,status,requester,requested_at,updated_at)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
            (
                payload['request_key'], canonical['user_id'], payload['topic_key'], snapshot['title'],
                json.dumps(snapshot.get('sources', []), ensure_ascii=False),
                json.dumps(snapshot.get('facts', []), ensure_ascii=False),
                json.dumps(snapshot.get('risks', []), ensure_ascii=False),
                payload.get('format'), None, payload.get('planned_for'), 'discarded',
                f'Duplicado de {CANONICAL}; mesmo topic_key automation-governance-2026-09.',
                None, None, None, 'discarded', payload.get('requester') or canonical['requester'],
                payload.get('requested_at') or NOW, NOW,
            ),
        )
    connection.commit()
finally:
    connection.close()

for path, _ in payloads:
    if path.exists():
        path.unlink()

connection = sqlite3.connect(DB)
connection.row_factory = sqlite3.Row
placeholders = ','.join('?' for _ in KEYS)
rows = [dict(row) for row in connection.execute(
    f'SELECT request_key,topic_key,status,decision,decision_note,updated_at FROM social_content_requests WHERE request_key IN ({placeholders}) ORDER BY request_key',
    KEYS,
)]
remaining = sorted(path.name for path in PENDING.glob('*.json'))
print(json.dumps({'readback': rows, 'remaining_pending': remaining}, ensure_ascii=False, indent=2))
if len(rows) != len(KEYS) or any(row['status'] != 'discarded' for row in rows) or any(f'{key}.json' in remaining for key in KEYS):
    raise SystemExit('reconciliation read-back failed')
