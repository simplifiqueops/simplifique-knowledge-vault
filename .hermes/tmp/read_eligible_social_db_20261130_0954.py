import sqlite3, json
c=sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db'); c.row_factory=sqlite3.Row
rows=c.execute("select request_key,topic_key,topic_title,desired_format,status,decision,decision_note,planned_for,requester,requested_at,updated_at,approved_by,approved_at,figma_url,length(coalesce(copy_text,'')) copy_text_len from social_content_requests where status not in ('ready','discarded') order by requested_at,coalesce(planned_for,''),request_key").fetchall()
print('eligible_db_count',len(rows))
for r in rows: print(json.dumps(dict(r),ensure_ascii=False))
