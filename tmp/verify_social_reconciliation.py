import json, sqlite3
from pathlib import Path
con=sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
con.row_factory=sqlite3.Row
print('STATUS_COUNTS')
for r in con.execute('select status,count(*) as n from social_content_requests group by status order by status'):
    print(json.dumps(dict(r),ensure_ascii=False))
print('ELIGIBLE')
for r in con.execute("select request_key,topic_key,status,planned_for,requested_at from social_content_requests where status in ('queued','copy_in_production','copy_review','changes_requested','approved_for_production','in_production') order by requested_at,coalesce(planned_for,''),request_key"):
    print(json.dumps(dict(r),ensure_ascii=False))
r=con.execute("select request_key,topic_key,status from social_content_requests where request_key='social-d5384a9b07966269b967802a'").fetchone()
print('CANONICAL',json.dumps(dict(r),ensure_ascii=False))
con.close()
print('PENDING',len(list(Path('/home/simplifique/.hermes/state/simplifique-social-requests/pending').glob('*.json'))))
