import json, sqlite3
from pathlib import Path
DB=Path('/home/simplifique/apps/daily-dashboard/data/users.db')
OUT=Path('/home/simplifique/.hermes/state/simplifique-social-requests/pending')
con=sqlite3.connect(DB)
con.row_factory=sqlite3.Row
counts=[dict(r) for r in con.execute('SELECT status, count(*) AS n FROM social_content_requests GROUP BY status ORDER BY status')]
print('DB_STATUS_COUNTS',json.dumps(counts,ensure_ascii=False,separators=(',',':')))
rows=[dict(r) for r in con.execute("SELECT request_key,topic_key,topic_title,desired_format,status,copy_text,planned_for,decision,decision_note,approved_by,approved_at,figma_url,requester,requested_at,updated_at FROM social_content_requests WHERE status NOT IN ('ready','discarded') ORDER BY requested_at, planned_for, request_key")]
print('DB_ELIGIBLE_ROWS',len(rows))
for r in rows:
    r['copy_text_len']=len(r.get('copy_text') or '')
    r.pop('copy_text',None)
    print(json.dumps(r,ensure_ascii=False,separators=(',',':')))
files=sorted(OUT.glob('*.json')) if OUT.exists() else []
print('PENDING_FILES',len(files),str(OUT))
for p in files:
    try:
        d=json.loads(p.read_text())
        print(json.dumps({'file':str(p),'request_key':d.get('request_key'),'topic_key':d.get('topic_key'),'format':d.get('format'),'planned_for':d.get('planned_for')},ensure_ascii=False,separators=(',',':')))
    except Exception as e:
        print(json.dumps({'file':str(p),'error':str(e)},ensure_ascii=False))
