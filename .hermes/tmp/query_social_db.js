const { DatabaseSync } = require('node:sqlite');
const db = new DatabaseSync('/home/simplifique/apps/daily-dashboard/data/users.db', { readOnly: true });
const counts = db.prepare(`SELECT status, COUNT(*) AS total FROM social_content_requests GROUP BY status ORDER BY status`).all();
const rows = db.prepare(`SELECT request_key, topic_key, topic_title, desired_format, planned_for, decision, decision_note, approved_by, approved_at, figma_url, status, requester, requested_at, updated_at FROM social_content_requests WHERE status NOT IN ('ready','discarded') ORDER BY requested_at ASC, request_key ASC`).all();
console.log(JSON.stringify({counts, active: rows}, null, 2));
db.close();
