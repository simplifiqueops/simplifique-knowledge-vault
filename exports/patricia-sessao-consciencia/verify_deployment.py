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
req=urllib.request.Request(base+'pages/5155?context=edit',headers={'Authorization':'Basic '+token,'Accept':'application/json','User-Agent':'SimOps-WordPress/1.0'})
with urllib.request.urlopen(req,timeout=60) as r: p=json.load(r)
content=p['content']['raw']
urls=[
'https://patriciadeluccaterapias.com.br/wp-content/uploads/2026/12/patricia-hero.jpg',
'https://patriciadeluccaterapias.com.br/wp-content/uploads/2026/12/patricia-sobre.jpg',
'https://patriciadeluccaterapias.com.br/wp-content/uploads/2026/12/orbitas-desktop.png',
'https://patriciadeluccaterapias.com.br/wp-content/uploads/2026/12/orbitas-mobile.png',
]
checks=[]
for url in urls:
    q=urllib.request.Request(url,method='HEAD',headers={'User-Agent':'SimOps-WordPress/1.0'})
    with urllib.request.urlopen(q,timeout=30) as r: checks.append({'url':url,'status':r.status,'content_type':r.headers.get('Content-Type'),'content_length':int(r.headers.get('Content-Length','0'))})
preview="<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>WordPress read-back</title></head><body style='margin:0'>"+content+"</body></html>"
(ROOT/'deployed-preview.html').write_text(preview,encoding='utf-8')
result={'id':p['id'],'slug':p['slug'],'status':p['status'],'template':p['template'],'title':p['title']['raw'],'sha256':hashlib.sha256(content.encode()).hexdigest(),'has_page_marker':'data-page="sessao-de-consciencia"' in content,'has_local_asset_refs':'assets/' in content,'media':checks}
print(json.dumps(result,ensure_ascii=False,indent=2))
