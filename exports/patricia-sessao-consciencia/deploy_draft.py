#!/usr/bin/env python3
import base64, hashlib, json, mimetypes, urllib.parse, urllib.request, urllib.error
from pathlib import Path

ROOT=Path(__file__).resolve().parent
ENV=Path('/home/simplifique/.hermes/.env')
MANIFEST=ROOT/'deployment-manifest.json'
PAGE_SLUG='sessao-de-consciencia'


def read_env():
    values={}
    for line in ENV.read_text().splitlines():
        if '=' not in line or line.lstrip().startswith('#'): continue
        k,v=line.split('=',1); k=k.strip()
        if not k.startswith('WP_PATRICIA_'): continue
        try: values[k]=json.loads(v)
        except json.JSONDecodeError: values[k]=v.strip().strip("'\"")
    return values

E=read_env(); BASE=E['WP_PATRICIA_URL'].rstrip('/')+'/wp-json/wp/v2/'
TOKEN=base64.b64encode(f"{E['WP_PATRICIA_USER']}:{E['WP_PATRICIA_APP_PASSWORD']}".encode()).decode()


def request(method, endpoint, payload=None, data=None, headers=None):
    h={'Authorization':'Basic '+TOKEN,'Accept':'application/json','User-Agent':'SimOps-WordPress/1.0'}
    if headers: h.update(headers)
    if payload is not None:
        data=json.dumps(payload,ensure_ascii=False).encode('utf-8'); h['Content-Type']='application/json; charset=utf-8'
    req=urllib.request.Request(BASE+endpoint,data=data,headers=h,method=method)
    with urllib.request.urlopen(req,timeout=90) as r: return json.load(r)


def find_media(slug):
    rows=request('GET','media?context=edit&slug='+urllib.parse.quote(slug)+'&per_page=10')
    return rows[0] if rows else None


def upload_media(path, slug, title):
    existing=find_media(slug)
    if existing: return existing
    mime=mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
    uploaded=request('POST','media',data=path.read_bytes(),headers={
        'Content-Type':mime,
        'Content-Disposition':f'attachment; filename="{path.name}"',
    })
    return request('POST',f"media/{uploaded['id']}",payload={'slug':slug,'title':title,'alt_text':title})

assets=[
    ('assets/patricia-hero.jpg','patricia-hero-sessao-consciencia','Patrícia de Lucca — Sessão de Consciência'),
    ('assets/patricia-sobre.jpg','patricia-sobre-sessao-consciencia','Retrato de Patrícia de Lucca'),
    ('assets/orbitas-desktop.png','orbitas-consciencia-desktop','Diagrama de consciência — desktop'),
    ('assets/orbitas-mobile.png','orbitas-consciencia-mobile','Diagrama de consciência — mobile'),
]
media={}
for rel,slug,title in assets:
    p=ROOT/rel
    if not p.is_file() or p.stat().st_size==0: raise SystemExit(f'Asset ausente: {rel}')
    row=upload_media(p,slug,title)
    media[rel]={'id':row['id'],'source_url':row['source_url'],'slug':row['slug']}

content=(ROOT/'page.html').read_text(encoding='utf-8')
for rel,row in media.items(): content=content.replace(rel,row['source_url'])
if 'assets/' in content: raise SystemExit('Referência local remanescente no HTML')

existing=request('GET','pages?context=edit&slug='+PAGE_SLUG+'&per_page=10')
if existing:
    raise SystemExit(f'Página já existe; atualização automática bloqueada. ID={existing[0]["id"]}')

payload={
    'title':'Sessão de Consciência',
    'slug':PAGE_SLUG,
    'status':'draft',
    'template':'elementor_canvas',
    'content':content,
    'excerpt':'',
}
created=request('POST','pages',payload=payload)
page_id=created['id']
readback=request('GET',f'pages/{page_id}?context=edit')
remote=readback.get('content',{}).get('raw','')
manifest={
    'page':{
        'id':page_id,'slug':readback.get('slug'),'status':readback.get('status'),
        'template':readback.get('template'),'link':readback.get('link'),
        'modified':readback.get('modified_gmt'),
        'local_content_sha256':hashlib.sha256(content.encode()).hexdigest(),
        'remote_content_sha256':hashlib.sha256(remote.encode()).hexdigest(),
        'content_exact_match':remote==content,
    },
    'media':media,
}
MANIFEST.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(manifest,ensure_ascii=False,indent=2))
