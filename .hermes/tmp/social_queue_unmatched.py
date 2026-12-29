import json
import sqlite3
from pathlib import Path

queue_keys = set()
for queue_path in [
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json'),
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json'),
]:
    data = json.loads(queue_path.read_text())
    for item in data.get('items', []):
        key = (item.get('daily_request') or {}).get('request_key') or item.get('request_key')
        if key:
            queue_keys.add(key)

connection = sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
connection.row_factory = sqlite3.Row
rows = [dict(row) for row in connection.execute('SELECT * FROM social_content_requests ORDER BY requested_at ASC, rowid ASC')]
connection.close()

counts = {}
for row in rows:
    pair = (row.get('status'), row.get('decision'))
    counts[pair] = counts.get(pair, 0) + 1
print('COUNTS')
for pair, count in sorted(counts.items(), key=lambda value: (str(value[0]), value[1])):
    print(json.dumps({'status': pair[0], 'decision': pair[1], 'count': count}, ensure_ascii=False))

print('UNMATCHED_NONDISCARDED')
for row in rows:
    if row['request_key'] in queue_keys:
        continue
    if row.get('status') == 'discarded' or row.get('decision') == 'discarded':
        continue
    print(json.dumps({
        'request_key': row.get('request_key'),
        'topic_key': row.get('topic_key'),
        'title': row.get('topic_title'),
        'status': row.get('status'),
        'decision': row.get('decision'),
        'has_copy': bool(row.get('copy_text')),
        'planned_for': row.get('planned_for'),
        'requested_at': row.get('requested_at'),
        'updated_at': row.get('updated_at'),
        'figma_url': row.get('figma_url'),
    }, ensure_ascii=False))

print('NONDISCARDED_QUEUE_STATE')
row_by_key = {row['request_key']: row for row in rows}
for queue_path in [
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json'),
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json'),
]:
    data = json.loads(queue_path.read_text())
    for item in data.get('items', []):
        key = (item.get('daily_request') or {}).get('request_key') or item.get('request_key')
        if not key or key not in row_by_key:
            continue
        row = row_by_key[key]
        if row.get('status') == 'discarded' or row.get('decision') == 'discarded':
            continue
        print(json.dumps({
            'queue': queue_path.name,
            'content_key': item.get('content_key'),
            'queue_status': item.get('status'),
            'copy_gate': item.get('copy_gate'),
            'checkpoint': item.get('checkpoint'),
            'completed_at': item.get('completed_at'),
            'has_figma': bool(item.get('figma_target') or item.get('figma') or item.get('figma_url')),
            'db_request_key': key,
            'db_status': row.get('status'),
            'db_decision': row.get('decision'),
            'db_has_copy': bool(row.get('copy_text')),
            'db_has_figma': bool(row.get('figma_url')),
            'requested_at': row.get('requested_at'),
        }, ensure_ascii=False))
