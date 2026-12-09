import sqlite3, json
keys = [
'social-706e883ba4c523db09f9e8d5','social-ca823c1e99c818e3de554c31','social-829b1789fb5fd80eeda9c893','social-4d9b2357cf3a30a614f2fb02','social-5262acce166d924ab20e906d','social-5ff8b304c67e75a6254f2aa4','social-5b633bd44a767f76a058ea17','social-1321d493504dda120c707f8d','social-37a6cefc2a7a330921fb071a','social-7956ebbb935f1bc457d3a4d0','social-20125040489babd10f474fc7','social-1a7f9045027ac4306ad9b66c','social-45f42f298de142785f57a1b1','social-74cda17fde00cd755733982e']
con=sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
con.row_factory=sqlite3.Row
for key in keys:
 r=con.execute('select request_key,topic_key,topic_title,status,decision,decision_note,planned_for,requester,requested_at,updated_at,copy_text from social_content_requests where request_key=?',(key,)).fetchone()
 print(json.dumps(dict(r) if r else {'request_key':key,'missing':True},ensure_ascii=False))
print('TOPIC ALL')
for r in con.execute("select request_key,status,decision,decision_note,requested_at,updated_at from social_content_requests where topic_key='automation-governance-2026-09' order by requested_at"):
 print(json.dumps(dict(r),ensure_ascii=False))
con.close()
