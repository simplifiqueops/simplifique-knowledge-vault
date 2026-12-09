import json
import sqlite3
from pathlib import Path

con = sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
con.row_factory = sqlite3.Row
print('SCHEMA')
for row in con.execute('pragma table_info(social_content_requests)'):
    print(dict(row))
print('RECENT')
for row in con.execute('select * from social_content_requests order by requested_at desc limit 25'):
    data = dict(row)
    if data.get('copy_text'):
        data['copy_text'] = f"<{len(data['copy_text'])} chars>"
    if data.get('topic_snapshot'):
        data['topic_snapshot'] = f"<{len(data['topic_snapshot'])} chars>"
    print(json.dumps(data, ensure_ascii=False, default=str))
print('PENDING_IN_DB')
pending_dir = Path('/home/simplifique/.hermes/state/simplifique-social-requests/pending')
for path in sorted(pending_dir.glob('*.json')):
    req = json.loads(path.read_text(encoding='utf-8'))
    row = con.execute('select * from social_content_requests where request_key=?', (req['request_key'],)).fetchone()
    print(req['request_key'], 'FOUND' if row else 'MISSING')
