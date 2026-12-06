import json,sys,re,yaml,statistics
from pathlib import Path
R=Path(sys.argv[1]);exec(open('/home/claude/work/build/convert.py').read().split('# LinkML\n')[0])
src=open('/home/claude/work/build/convert.py').read()
exec(src[src.index('# check: metric SQL'):src.index('vals={m')])
core=yaml.safe_load(open('/home/claude/work/out/store014.semantic_model.yaml'));byid={m['id']:m for m in M}
ok=[];bad=[]
for m in core['metrics']:
    x=byid[m['name']];cur=con.execute(m['expression']['nonportable_dialects'][0]['expression']);cols=[d[0] for d in cur.description];r=[list(a) for a in cur.fetchall()];v=x['value']
    if cols[0]=='_order': cols=cols[1:];r=[a[1:] for a in r];raw_order=True
    if x.get('agg')=='median':
        n=[a[0] for a in con.execute(m['expression']['nonportable_dialects'][0]['expression']) if a[0] is not None]
        g={'median':round(statistics.median(n),2),'max':round(max(n),2),'n':len(n)}
    elif isinstance(v,dict): g={'columns':cols,'rows':r}
    else: g=r[0][0]
    same=json.loads(json.dumps(g))==v or (isinstance(v,float) and abs(g-v)<.011)
    (ok if same else bad).append((m['name'],x.get('agg'),str(g)[:90],str(v)[:90]))
print(len(ok),len(bad));[print(b) for b in bad[:8]]
