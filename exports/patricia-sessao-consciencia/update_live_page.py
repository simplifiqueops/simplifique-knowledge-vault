#!/usr/bin/env python3
import base64, hashlib, json, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parent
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
    with urllib.request.urlopen(r,timeout=90) as res:return json.load(res)

manifest=json.loads((ROOT/'deployment-manifest.json').read_text())
content=(ROOT/'page.html').read_text()
for rel,row in manifest['media'].items(): content=content.replace(rel,row['source_url'])
if 'assets/' in content: raise SystemExit('Referência local remanescente')
page_id=5155
req('POST',f'pages/{page_id}',{'content':content,'slug':'mt_sc','status':'publish','template':'elementor_canvas'})
p=req('GET',f'pages/{page_id}?context=edit')
remote=p['content']['raw']
result={'id':p['id'],'slug':p['slug'],'status':p['status'],'template':p['template'],'link':p['link'],'exact_match':remote==content,'sha256':hashlib.sha256(remote.encode()).hexdigest(),'contains_wpautop_guard':'.pdl-sc-page p:empty{display:none!important}' in remote}
print(json.dumps(result,ensure_ascii=False,indent=2))
if not result['exact_match'] or not result['contains_wpautop_guard'] or result['status']!='publish' or result['slug']!='mt_sc': raise SystemExit('Read-back falhou')
