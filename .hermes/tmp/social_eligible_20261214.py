import sqlite3, json, glob, os
con=sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db'); con.row_factory=sqlite3.Row
print('COUNTS')
for r in con.execute('select status, decision, count(*) n from social_content_requests group by status, decision order by status, decision'): print(dict(r))
print('ELIGIBLE')
for r in con.execute("select * from social_content_requests where status in ('queued','copy_in_production','copy_review','changes_requested','approved_for_production','pending','processing') or (status='ready' and (decision is null or decision not in ('approved_for_production','discarded','deferred'))) order by requested_at, coalesce(planned_for,''), request_key"):
 print(json.dumps(dict(r),ensure_ascii=False))
print('KEY')
for k in ['social-d5d16909b0f33f9a0bc007d9']:
 r=con.execute('select * from social_content_requests where request_key=?',(k,)).fetchone(); print(json.dumps(dict(r) if r else None,ensure_ascii=False))
print('STATE JSONS')
for f in glob.glob('/home/simplifique/.hermes/state/simplifique-social-requests/**/*.json',recursive=True):
 print(f)
