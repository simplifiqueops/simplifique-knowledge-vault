import sqlite3, json
c=sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
c.row_factory=sqlite3.Row
rows=c.execute("select request_key,topic_key,topic_title,desired_format,status,decision,decision_note,planned_for,requester,requested_at,updated_at,approved_by,approved_at,figma_url,copy_text from social_content_requests order by requested_at, planned_for, request_key").fetchall()
print('count',len(rows))
for r in rows:
 d=dict(r); d['copy_text_len']=len(d.get('copy_text') or ''); d.pop('copy_text',None); print(json.dumps(d,ensure_ascii=False))
