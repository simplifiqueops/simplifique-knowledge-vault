import json, sqlite3
p8='/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-08-Fila.json'
p9='/home/simplifique/vault/10-Simplifique/Marketing/Conteudo/Lote-09-Fila.json'
items=[]
for p in [p8,p9]:
    d=json.load(open(p,encoding='utf-8'))
    for x in d.get('items',[]):
        rk=(x.get('daily_request') or {}).get('request_key') or x.get('request_key')
        if rk: items.append((p,x,rk))
keys=[rk for _,_,rk in items]
con=sqlite3.connect('/home/simplifique/apps/daily-dashboard/data/users.db')
con.row_factory=sqlite3.Row
ph=','.join('?'*len(keys))
rows={r['request_key']:dict(r) for r in con.execute(f'select * from social_content_requests where request_key in ({ph})',keys)}
for p,x,rk in items:
    r=rows.get(rk)
    print('\nQUEUE',p.split('/')[-1],'ORDER',x.get('order'),'KEY',x.get('content_key'),'QSTATUS',x.get('status'),'COPY_GATE',x.get('copy_gate'),'REQUEST',rk)
    if r:
        for k in ['topic_key','topic_title','desired_format','planned_for','decision','decision_note','approved_by','approved_at','figma_url','status','requester','requested_at','updated_at']:
            print(k,'=',r.get(k))
        print('copy_text_present=',bool(r.get('copy_text')),'copy_text_len=',len(r.get('copy_text') or ''))
    else: print('DB=MISSING')
print('\nDB ACTIONABLE NOT IN QUEUES')
for r in con.execute("select request_key,topic_key,topic_title,desired_format,planned_for,decision,status,requester,requested_at,updated_at from social_content_requests where status in ('queued','copy_in_production','copy_review','changes_requested','approved_for_production','in_production') order by requested_at, planned_for"):
    print(dict(r), 'IN_QUEUE=',r['request_key'] in keys)
print('\nL08 ITEM16 FULL')
x=[x for x in json.load(open(p8,encoding='utf-8'))['items'] if x.get('order')==16][0]
print(json.dumps(x,ensure_ascii=False,indent=2))
