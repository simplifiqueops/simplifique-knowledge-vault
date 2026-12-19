import json, sqlite3, glob, os
paths=[
'/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json',
'/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json']
for p in paths:
    d=json.load(open(p, encoding='utf-8'))
    print('FILE',p,'COUNT',len(d.get('items',[])))
    for x in d.get('items',[]):
        rk=(x.get('daily_request') or {}).get('request_key') or x.get('request_key')
        print(x.get('order'),x.get('content_key'),'status=',x.get('status'),'copy_gate=',x.get('copy_gate'),'rk=',rk,'planned=',x.get('planned_for'))
con=sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
tables=[r[0] for r in con.execute("select name from sqlite_master where type='table' order by name")]
print('TABLES',tables)
for t in tables:
    cols=[r[1] for r in con.execute(f'pragma table_info({t})')]
    if any(('request' in c or 'copy' in c or 'social' in c or 'content' in c) for c in cols) or 'request' in t or 'social' in t:
        print('SCHEMA',t,cols)
        try: print('ROWS',con.execute(f'select * from {t} order by rowid desc limit 5').fetchall())
        except Exception as e: print('ERR',e)
for base in ['/home/simplifique/apps/daily-dashboard','/home/simplifique/vault/10-Simplifique/Marketing/Conteudo']:
    print('PENDING',base)
    seen=set()
    for pat in ['**/*pending*.json','**/*outbox*.json']:
        for f in glob.glob(os.path.join(base,pat),recursive=True):
            if f not in seen:
                print(f); seen.add(f)
