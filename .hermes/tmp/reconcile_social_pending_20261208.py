import json
import os
import sqlite3
from pathlib import Path

DB = Path('/home/simplifique/apps/daily-dashboard/data/users.db')
QUEUE = Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json')
PENDING = Path('/home/simplifique/.hermes/state/simplifique-social-requests/pending')
DUPLICATES = Path('/home/simplifique/.hermes/state/simplifique-social-requests/reconciled/duplicates')
CANONICAL = 'social-d5384a9b07966269b967802a'
TOPIC = 'automation-governance-2026-09'
KEYS = [
    'social-3332a61eea32a3f88ae9bd4d',
    'social-9218c560bf980282f297aef4',
    'social-e1e010aa854800c228f44f19',
    'social-4bdf19705899fc5a5d90579d',
    'social-fb818566e8e095566a58d03f',
    'social-fbbd55aeae8358984704ee05',
    'social-3a2f169023f5672da7bb6e5c',
]
NOW = '2026-12-08T21:05:42-03:00'

payloads = []
for key in KEYS:
    path = PENDING / f'{key}.json'
    payload = json.loads(path.read_text(encoding='utf-8'))
    if payload.get('request_key') != key or payload.get('topic_key') != TOPIC:
        raise RuntimeError(f'pending payload mismatch: {path}')
    payloads.append((path, payload))

connection = sqlite3.connect(DB)
connection.row_factory = sqlite3.Row
try:
    connection.execute('BEGIN IMMEDIATE')
    canonical = connection.execute(
        'SELECT * FROM social_content_requests WHERE request_key=?', (CANONICAL,)
    ).fetchone()
    if canonical is None or canonical['status'] != 'ready' or canonical['topic_key'] != TOPIC:
        raise RuntimeError('canonical request is unavailable or not ready')
    for path, payload in payloads:
        existing = connection.execute(
            'SELECT request_key,status,topic_key FROM social_content_requests WHERE request_key=?',
            (payload['request_key'],),
        ).fetchone()
        if existing is not None:
            if existing['status'] != 'discarded' or existing['topic_key'] != TOPIC:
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
                payload['request_key'], canonical['user_id'], TOPIC, snapshot['title'],
                json.dumps(snapshot.get('sources', []), ensure_ascii=False),
                json.dumps(snapshot.get('facts', []), ensure_ascii=False),
                json.dumps(snapshot.get('risks', []), ensure_ascii=False),
                payload.get('format'), None, payload.get('planned_for'), 'discarded',
                f'Duplicado de {CANONICAL}; mesmo topic_key {TOPIC}.',
                None, None, None, 'discarded', payload.get('requester') or canonical['requester'],
                payload.get('requested_at') or NOW, NOW,
            ),
        )
    connection.commit()
finally:
    connection.close()

queue = json.loads(QUEUE.read_text(encoding='utf-8'))
item = next(i for i in queue['items'] if (i.get('daily_request') or {}).get('request_key') == CANONICAL)
dupes = item['daily_request'].setdefault('duplicate_request_keys', [])
for key in KEYS:
    if key not in dupes:
        dupes.append(key)
item.setdefault('non_blocking_notes', [])
item['non_blocking_notes'] = [n for n in item['non_blocking_notes'] if 'clique(s) repetido(s)' not in n]
item['non_blocking_notes'].insert(0, f'{len(dupes)} clique(s) repetido(s) para o mesmo topic_key foram deduplicados no request canônico.')
item['updated_at'] = NOW
queue_tmp = QUEUE.with_suffix('.json.tmp')
queue_tmp.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
os.replace(queue_tmp, QUEUE)

DUPLICATES.mkdir(parents=True, exist_ok=True)
for path, _ in payloads:
    target = DUPLICATES / path.name
    if target.exists():
        raise RuntimeError(f'duplicate archive target already exists: {target}')
    os.replace(path, target)

connection = sqlite3.connect(DB)
connection.row_factory = sqlite3.Row
placeholders = ','.join('?' for _ in KEYS)
rows = [dict(row) for row in connection.execute(
    f'SELECT request_key,topic_key,status,decision,decision_note,updated_at FROM social_content_requests WHERE request_key IN ({placeholders}) ORDER BY request_key',
    KEYS,
)]
remaining = sorted(path.name for path in PENDING.glob('*.json'))
queue_readback = json.loads(QUEUE.read_text(encoding='utf-8'))
item_readback = next(i for i in queue_readback['items'] if (i.get('daily_request') or {}).get('request_key') == CANONICAL)
result = {
    'readback': rows,
    'remaining_pending': remaining,
    'canonical_duplicate_count': len(item_readback['daily_request']['duplicate_request_keys']),
    'canonical_status': item_readback['status'],
}
print(json.dumps(result, ensure_ascii=False, indent=2))
if len(rows) != len(KEYS) or any(row['status'] != 'discarded' for row in rows):
    raise SystemExit('database reconciliation read-back failed')
if any(f'{key}.json' in remaining for key in KEYS):
    raise SystemExit('pending archive read-back failed')
if result['canonical_duplicate_count'] != 195 or result['canonical_status'] != 'ready':
    raise SystemExit('queue reconciliation read-back failed')
