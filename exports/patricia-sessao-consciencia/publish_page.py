#!/usr/bin/env python3
import base64, json, urllib.request
from pathlib import Path

ENV=Path('/home/simplifique/.hermes/.env')
vals={}
for line in ENV.read_text().splitlines():
    if '=' not in line or line.lstrip().startswith('#'): continue
    k,v=line.split('=',1); k=k.strip()
    if k.startswith('WP_PATRICIA_'):
        try: vals[k]=json.loads(v)
        except json.JSONDecodeError: vals[k]=v.strip().strip("'\"")
token=base64.b64encode(f"{vals['WP_PATRICIA_USER']}:{vals['WP_PATRICIA_APP_PASSWORD']}".encode()).decode()
base=vals['WP_PATRICIA_URL'].rstrip('/')+'/wp-json/wp/v2/'
headers={'Authorization':'Basic '+token,'Accept':'application/json','Content-Type':'application/json; charset=utf-8','User-Agent':'SimOps-WordPress/1.0'}

def req(method,endpoint,payload=None):
    data=json.dumps(payload,ensure_ascii=False).encode() if payload is not None else None
    r=urllib.request.Request(base+endpoint,data=data,headers=headers,method=method)
    with urllib.request.urlopen(r,timeout=60) as res: return json.load(res)

page_id=5155
requested_slug='mt_sc'
req('POST',f'pages/{page_id}',{'slug':requested_slug,'status':'publish','template':'elementor_canvas'})
p=req('GET',f'pages/{page_id}?context=edit')
result={
    'id':p['id'],'requested_slug':requested_slug,'slug':p['slug'],'status':p['status'],
    'template':p['template'],'link':p['link'],'modified_gmt':p['modified_gmt'],
    'page_marker':'data-page="sessao-de-consciencia"' in p['content']['raw'],
}
print(json.dumps(result,ensure_ascii=False,indent=2))
if result['slug'] != requested_slug: raise SystemExit('WordPress alterou a slug solicitada')
if result['status'] != 'publish': raise SystemExit('Publicação não confirmada')
