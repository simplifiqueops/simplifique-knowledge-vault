import json
import sqlite3

connection = sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
connection.row_factory = sqlite3.Row
rows = [dict(row) for row in connection.execute(
    "SELECT request_key,topic_key,status,planned_for,requested_at FROM social_content_requests WHERE status IN ('queued','copy_in_production','copy_review','changes_requested','approved_for_production','in_production') ORDER BY requested_at,planned_for,request_key"
)]
print(json.dumps(rows, ensure_ascii=False, indent=2))
