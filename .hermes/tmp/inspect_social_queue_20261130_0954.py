import json, sqlite3, os
paths = [
    '/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json',
    '/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json',
]
for path in paths:
    data = json.load(open(path, encoding='utf-8'))
    print('\nQUEUE', os.path.basename(path), 'count', len(data.get('items', [])))
    for item in data.get('items', []):
        req = item.get('daily_request') or {}
        print(json.dumps({'order': item.get('order'), 'content_key': item.get('content_key'), 'status': item.get('status'), 'copy_gate': item.get('copy_gate'), 'request_key': req.get('request_key') or item.get('request_key'), 'requested_at': req.get('requested_at'), 'planned_for': item.get('planned_for')}, ensure_ascii=False))
con = sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
con.row_factory = sqlite3.Row
print('\nTABLES')
for row in con.execute("select name from sqlite_master where type='table' order by name"):
    print(row['name'])
print('\nSOCIAL_SCHEMAS')
for row in con.execute("select name, sql from sqlite_master where type='table' and (name like '%social%' or name like '%content%' or name like '%request%' or name like '%outbox%')"):
    print(row['name'], row['sql'])
