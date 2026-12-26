import json
import sqlite3
from pathlib import Path

con = sqlite3.connect(Path('/home/simplifique/apps/daily-dashboard/data/users.db'))
con.row_factory = sqlite3.Row
query = '''
SELECT request_key, topic_key, topic_title, desired_format, status, planned_for,
       decision, decision_note, approved_by, approved_at, figma_url,
       requester, requested_at, updated_at
FROM social_content_requests
WHERE status NOT IN ('ready', 'discarded')
   OR decision IN ('copy_review', 'changes_requested', 'approved_for_production')
ORDER BY requested_at, planned_for, request_key
'''
rows = [dict(row) for row in con.execute(query)]
print(json.dumps({'count': len(rows), 'rows': rows}, ensure_ascii=False, indent=2))
