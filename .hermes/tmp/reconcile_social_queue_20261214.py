import json, sqlite3, os, glob
DB='/home/simplifique/apps/daily-dashboard/data/users.db'
con=sqlite3.connect(DB)
con.row_factory=sqlite3.Row
tables=[r['name'] for r in con.execute("select name from sqlite_master where type='table' order by name")]
print('TABLES', *tables, sep='\n')
for t in tables:
    cols=[c['name'] for c in con.execute(f'pragma table_info("{t}")')]
    if 'social' in t.lower() or 'request' in t.lower() or any(('request' in c.lower() or 'copy' in c.lower() or 'social' in c.lower()) for c in cols):
        print('SCHEMA',t,json.dumps(cols,ensure_ascii=False))
        try:
            rows=con.execute(f'SELECT * FROM "{t}" ORDER BY rowid DESC LIMIT 100').fetchall()
            for r in rows:
                d=dict(r); txt=json.dumps(d,ensure_ascii=False,default=str)
                if 'social-' in txt or 'copy_' in txt or 'approved_for_production' in txt:
                    print('ROW',t,txt)
        except Exception as e: print('ERR',t,e)
for p in ['/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json','/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json']:
    d=json.load(open(p)); print('QUEUE',os.path.basename(p))
    for x in d.get('items',[]):
        rk=(x.get('daily_request') or {}).get('request_key') or x.get('request_key')
        if rk=='social-d5d16909b0f33f9a0bc007d9' or x.get('status') in ('queued','copy_in_production','copy_review','changes_requested','approved_for_production'):
            print(json.dumps(x,ensure_ascii=False,indent=2))
print('PENDING')
for base in ['/home/simplifique/apps/daily-dashboard','/home/simplifique/vault/10-Simplifique']:
    for pattern in ['**/*pending*.json','**/outbox/*.json','**/*request*.json']:
        for f in glob.glob(base+'/'+pattern,recursive=True): print(f)
