import json,sys,csv,re,sqlite3,os,yaml
from pathlib import Path
R=Path(sys.argv[1]); O=Path(sys.argv[2]); rb=R/'refusal-bench'
D=json.load(open(rb/'data-model/store-014-data-model.json'));M=json.load(open(rb/'semantic-layer/store-014-semantic-layer.json'))
J=json.load(open(R/'src/data/ontology.json'));T=D['tables'];S={s:t['short'] for s,t in T.items()}
rows={s:list(csv.DictReader(open(R/f'public/data/india-grocery/{s}.csv'))) for s in T}
camel=lambda x:''.join(w[:1].upper()+w[1:] for w in re.split('[-_ ]',x))
def typ(c):
    if c['kind']=='number': return 'float'
    return 'string'
# LinkML
classes={};enums={}
for s,t in T.items():
    a={}
    for n,c in t['columns'].items():
        d={'range':typ(c),'required':c['nulls']==0 and not c['empty']}
        if c.get('values'):
            en=camel(t['short']+'_'+n);enums[en]={'permissible_values':{str(v):{} for v in c['values']}};d['range']=en
        a[n]=d
    classes[camel(t['short'])]={'description':t['grain'],'attributes':a}
lk={'id':'https://example.org/store014','name':'store014','prefixes':{'linkml':'https://w3id.org/linkml/','s':'https://example.org/store014/'},'default_prefix':'s','imports':['linkml:types'],'default_range':'string','classes':classes,'enums':enums}
yaml.safe_dump(lk,open(O/'store014.linkml.yaml','w'),sort_keys=False)
# Ossie core
short={t['short']:t for t in T.values()}
ds=[]
for s,t in T.items():
    e={'name':t['short'],'source':'store014.'+t['short'],'description':t['grain'],'fields':[{'name':n,'expression':{'sql':n},'datatype':'Float' if c['kind']=='number' else 'String'} for n,c in t['columns'].items()]}
    if t['keys']: e['primary_key']=t['keys'][0]
    ds.append(e)
rel=[]
split=lambda k:[x.strip() for x in k.split('+')]
for i,r in enumerate(D['relationships']):
    rel.append({'name':f"r{i+1}_{r['child']}_{r['parent']}",'from':r['child'],'to':r['parent'],'from_columns':split(r['child_key']),'to_columns':split(r['parent_key'])})
mets=[];skip=0
for m in M:
    if not m.get('sql') or '{' in m['sql'] or re.search(r'(?<![\d\'\w]):[a-z_]+',m['sql']): skip+=1;continue
    mets.append({'name':m['id'],'description':m['definition'],'expression':{'nonportable_dialects':[{'dialect':'SQLITE_QUERY','expression':m['sql']}]}})
core={'version':'0.3.0.dev0','name':'store014','datasets':ds,'relationships':rel,'metrics':mets}
yaml.safe_dump(core,open(O/'store014.semantic_model.yaml','w'),sort_keys=False,width=1000)
# Ossie ontology
name={t['id']:camel(t['id']) for t in J['things']};onto=[]
for t in J['things']:
    c={'concept':name[t['id']],'type':'EntityType','description':t['says']}
    rs=[{'name':l['id'],'roles':[{'concept':name[l['to']]}],'verbalizes':[f"{{{name[l['from']]}}} {l['says']} {{{name[l['to']]}}}"]} for l in J['links'] if l['from']==t['id']]
    notes=[f"Rule {r['n']}: {r['text']}" for r in J['rules'] if t['id'] in r['on']]
    if notes:c['description']+=' | '+' | '.join(notes)
    if rs:c['relationships']=rs
    onto.append(c)
yaml.safe_dump({'version':'0.3.0.dev0','name':'store014_ontology','description':J['about'],'ontology':onto},open(O/'store014.ontology.yaml','w'),sort_keys=False,width=1000)
# Neo4j ontology graph spec (tables as nodes)
nodes={}
for s,t in T.items():
    props={n:{'type':'FLOAT' if c['kind']=='number' else 'STRING'} for n,c in t['columns'].items()}
    nd={'label':camel(t['short']),'description':t['grain'],'properties':props}
    if t['keys']: nd['constraints']={'key_'+t['short']:{'type':'KEY' if len(t['keys'][0])>0 else 'UNIQUE','properties':t['keys'][0]}}
    nodes[t['short']]=nd
rels={x['name']:{'type':x['name'].upper(),'from':{'node':x['from']},'to':{'node':x['to']},'description':'joins on '+'+'.join(x['from_columns'])} for x in rel}
json.dump({'schema':'https://neo4j.com/docs/ontology-graph-spec/1.1.0/schema.json','version':'1','id':'store-014','name':'Store 014','nodes':nodes,'relationships':rels},open(O/'store014.neo4j.json','w'),indent=1)
# OKF bundle
B=O/'okf'
def md(p,fm,body):
    p=B/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('---\n'+yaml.safe_dump(fm,sort_keys=False,width=1000)+'---\n\n'+body+'\n')
for t in J['things']:
    ls=[f"- {l['says']} [{name[l['to']]}](/concepts/{l['to']}.md)" for l in J['links'] if l['from']==t['id']]
    rr=[f"- [Rule {r['n']}](/rules/rule-{r['n']}.md)" for r in J['rules'] if t['id'] in r['on']]
    md(f"concepts/{t['id']}.md",{'type':'Concept','title':t['name'],'description':t['says']},'# Links\n'+'\n'.join(ls)+'\n\n# Rules\n'+'\n'.join(rr))
for r in J['rules']: md(f"rules/rule-{r['n']}.md",{'type':'Rule','title':f"Rule {r['n']}"},r['text'])
for s,t in T.items(): md(f"tables/{t['short']}.md",{'type':'Table','title':t['label'],'description':t['grain']},'# Schema\n\n| column | kind |\n|---|---|\n'+'\n'.join(f"| {n} | {c['kind']} |" for n,c in t['columns'].items()))
for m in M: md(f"metrics/{m['id']}.md",{'type':'Metric','title':m['name'],'description':m['definition']},'# Computation\n\n```sql\n'+(m.get('sql') or '-- not recorded')+'\n```')
(B/'index.md').write_text('---\nokf_version: "0.3"\ntitle: Store 014\n---\n\n# Contents\n\n'+''.join(f"* [{d}]({d}/)\n" for d in ['concepts','rules','tables','metrics']))
# check: metric SQL carried in the Ossie file against the recorded values
con=sqlite3.connect(':memory:')
for s,t in T.items():
    cols=list(t['columns']);con.execute(f'create table "{t["short"]}"('+','.join(f'"{c}" '+('real' if t['columns'][c]['kind']=='number' else 'text') for c in cols)+')')
    con.executemany(f'insert into "{t["short"]}" values ('+','.join('?'*len(cols))+')',[[r[c] if r[c]!='' else None for c in cols] for r in rows[s]])
vals={m['id']:m.get('value') for m in M};ok=bad=err=0;ex=[]
for m in yaml.safe_load(open(O/'store014.semantic_model.yaml'))['metrics']:
    try: got=con.execute(m['expression']['nonportable_dialects'][0]['expression']).fetchall()
    except Exception as e: err+=1;ex.append((m['name'],str(e)));continue
    v=vals[m['name']]
    if len(got)==1 and len(got[0])==1 and isinstance(v,(int,float)) and got[0][0] is not None:
        if abs(got[0][0]-v)<0.011: ok+=1
        else: bad+=1;ex.append((m['name'],got[0][0],v))
print('tables',len(T),'rels',len(rel),'concepts',len(onto),'links',len(J['links']),'rules',len(J['rules']),'metrics total',len(M),'carried',len(mets),'left out (settings)',skip)
print('metric rerun: match',ok,'mismatch',bad,'error',err,'other shape',len(mets)-ok-bad-err);print(ex[:6])
# LinkML data check
def conv(s,r):
    return {k:(float(x) if T[s]['columns'][k]['kind']=='number' else x) for k,x in r.items() if x!=''}
import jsonschema
from linkml.generators.jsonschemagen import JsonSchemaGenerator
js=json.loads(JsonSchemaGenerator(str(O/'store014.linkml.yaml'),not_closed=False).serialize())
def run(s,data):
    sch={'$defs':js['$defs'],'$ref':'#/$defs/'+camel(T[s]['short'])};V=jsonschema.Draft201909Validator(sch)
    return sum(1 for r in data if any(True for _ in V.iter_errors(r)))
tot=errs=0
for s in T:
    d=[conv(s,r) for r in rows[s]];tot+=len(d);errs+=run(s,d)
bad=conv('shelf-audits-june',rows['shelf-audits-june'][0]);bad['status']='maybe'
print('LinkML rows',tot,'invalid',errs,'| planted bad row caught',run('shelf-audits-june',[bad])==1)
from collections import Counter
sh=Counter()
for m in M: sh[type(m.get('value')).__name__]+=1
print(sh); print([ (m['id'],m['sql'][:60],str(m['value'])[:80]) for m in M if not isinstance(m['value'],(int,float))][:6])
sys.path.insert(0,str(rb/'ontology'))
