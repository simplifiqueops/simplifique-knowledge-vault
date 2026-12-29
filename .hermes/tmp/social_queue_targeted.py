import json
import sqlite3
from pathlib import Path

connection = sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
connection.row_factory = sqlite3.Row
columns = [row[1] for row in connection.execute('pragma table_info("social_content_requests")')]
print('COLUMNS\t' + json.dumps(columns))
rows = connection.execute('SELECT * FROM social_content_requests ORDER BY requested_at ASC, rowid ASC').fetchall()
print(f'COUNT\t{len(rows)}')
for row in rows:
    item = dict(row)
    if item.get('state') not in {'ready', 'discarded', 'deferred', 'published', 'scheduled'} or item.get('request_key') == 'social-d5d16909b0f33f9a0bc007d9':
        print('ROW\t' + json.dumps(item, ensure_ascii=False, default=str))
connection.close()

state = Path('/home/simplifique/.hermes/state/simplifique-social-requests')
for sub in ('pending', 'processing', 'processed', 'failed'):
    directory = state / sub
    files = sorted(directory.glob('*.json')) if directory.exists() else []
    print(f'STATE\t{sub}\t{len(files)}')
    for path in files:
        try:
            data = json.loads(path.read_text())
        except Exception as exc:
            print(f'BAD\t{path}\t{exc}')
            continue
        request_key = data.get('request_key')
        if sub != 'processed' or request_key == 'social-d5d16909b0f33f9a0bc007d9':
            print('FILE\t' + str(path) + '\t' + json.dumps({'request_key': request_key, 'state': data.get('state'), 'topic_key': data.get('topic_key'), 'requested_at': data.get('requested_at')}, ensure_ascii=False))
