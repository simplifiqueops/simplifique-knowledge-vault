import json, sqlite3, shutil
from pathlib import Path
from datetime import datetime, timezone

pending = Path('/home/simplifique/.hermes/state/simplifique-social-requests/pending')
quarantine = Path('/home/simplifique/.hermes/state/simplifique-social-requests/quarantine/orphan-duplicates-2026-12-08T145911-0300')
db_path = Path('/home/simplifique/apps/daily-dashboard/data/users.db')
canonical_key = 'social-d5384a9b07966269b967802a'
topic_key = 'automation-governance-2026-09'

con = sqlite3.connect(db_path)
con.row_factory = sqlite3.Row
canonical = con.execute('select request_key,status,topic_key from social_content_requests where request_key=?', (canonical_key,)).fetchone()
if not canonical or canonical['status'] != 'ready' or canonical['topic_key'] != topic_key:
    raise SystemExit('Canonical ready request not verified; no files moved.')

candidates = []
for path in sorted(pending.glob('*.json')):
    payload = json.loads(path.read_text())
    if payload.get('topic_key') != topic_key:
        continue
    row = con.execute('select request_key,status from social_content_requests where request_key=?', (payload.get('request_key'),)).fetchone()
    if row is None:
        candidates.append((path, payload))
con.close()

quarantine.mkdir(parents=True, exist_ok=True)
records = []
for path, payload in candidates:
    destination = quarantine / path.name
    shutil.move(str(path), str(destination))
    records.append({
        'request_key': payload['request_key'],
        'topic_key': payload['topic_key'],
        'requested_at': payload.get('requested_at'),
        'reason': f'Orphan pending artifact: no committed Daily DB row; duplicate topic already represented by ready request {canonical_key}.',
        'source_path': str(path),
        'quarantine_path': str(destination),
    })

manifest = {
    'schema_version': 1,
    'reconciled_at': '2026-12-08T14:59:11-03:00',
    'canonical_request_key': canonical_key,
    'topic_key': topic_key,
    'moved_count': len(records),
    'records': records,
}
(quarantine / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'moved_count': len(records), 'quarantine': str(quarantine), 'remaining_matching': len(list(pending.glob('*.json')))}, ensure_ascii=False))
