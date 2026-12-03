import json
import sqlite3
from pathlib import Path

DB = Path('/home/simplifique/apps/daily-dashboard/data/users.db')
with sqlite3.connect(f'file:{DB}?mode=ro', uri=True) as db:
    db.row_factory = sqlite3.Row
    counts = db.execute('''
        SELECT status, count(*) AS total
        FROM social_content_requests
        GROUP BY status
        ORDER BY status
    ''').fetchall()
    rows = db.execute('''
        SELECT request_key, topic_key, topic_title, desired_format, planned_for,
               status, decision, decision_note, approved_by, approved_at,
               figma_url, requested_at, updated_at,
               CASE WHEN copy_text IS NULL THEN 0 ELSE length(copy_text) END AS copy_length
        FROM social_content_requests
        WHERE status NOT IN ('ready', 'discarded')
        ORDER BY requested_at, planned_for, request_key
    ''').fetchall()
print(json.dumps({
    'status_counts': [dict(row) for row in counts],
    'eligible_rows': [dict(row) for row in rows],
}, ensure_ascii=False, indent=2))
