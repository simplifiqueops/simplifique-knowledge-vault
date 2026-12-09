import sqlite3
p = '/home/simplifique/apps/daily-dashboard/data/users.db'
con = sqlite3.connect(p)
con.row_factory = sqlite3.Row
tables = [r['name'] for r in con.execute("select name from sqlite_master where type='table' order by name")]
print('TABLES\n' + '\n'.join(tables))
for table in tables:
    cols = [r['name'] for r in con.execute(f'pragma table_info("{table}")')]
    if 'request_key' not in cols and 'copy_text' not in cols:
        continue
    print(f'\nTABLE {table}\nCOLS {cols}')
    selected = [c for c in ('id','request_key','topic_key','topic_title','content_key','status','copy_text','planned_for','requested_at','updated_at') if c in cols]
    order = 'updated_at desc' if 'updated_at' in cols else 'rowid desc'
    for row in con.execute(f'SELECT {",".join(selected)} FROM "{table}" ORDER BY {order} LIMIT 100'):
        d = dict(row)
        if 'copy_text' in d and d['copy_text']:
            d['copy_text'] = d['copy_text'][:100].replace('\n',' ') + ('...' if len(d['copy_text']) > 100 else '')
        print(d)
con.close()
