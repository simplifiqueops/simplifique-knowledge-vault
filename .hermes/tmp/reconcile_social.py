import json
import sqlite3
from pathlib import Path

QUEUE_PATHS = [
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json'),
    Path('/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json'),
]
DB = Path('/home/simplifique/apps/daily-dashboard/data/users.db')
PENDING = Path('/home/simplifique/.hermes/state/simplifique-social-requests/pending')

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
rows = {r['request_key']: dict(r) for r in con.execute('''
select request_key, topic_key, topic_title, status, requester, requested_at,
       updated_at, decision, decision_note, planned_for, desired_format,
       approved_by, approved_at, figma_url,
       case when copy_text is null then 0 else length(copy_text) end as copy_len
from social_content_requests
''')}

print('PENDING_FILES', sorted(p.name for p in PENDING.glob('*.json')) if PENDING.exists() else [])
for queue_path in QUEUE_PATHS:
    data = json.loads(queue_path.read_text(encoding='utf-8'))
    print('\nQUEUE', queue_path.name)
    for item in data['items']:
        req = (item.get('daily_request') or {}).get('request_key')
        db = rows.get(req)
        print(json.dumps({
            'order': item.get('order'),
            'content_key': item.get('content_key'),
            'queue_status': item.get('status'),
            'copy_gate': item.get('copy_gate'),
            'request_key': req,
            'planned_for': item.get('planned_for'),
            'db_status': db and db.get('status'),
            'db_decision': db and db.get('decision'),
            'db_updated_at': db and db.get('updated_at'),
            'copy_len': db and db.get('copy_len'),
        }, ensure_ascii=False))
con.close()
