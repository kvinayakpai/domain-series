import json,subprocess,tempfile,os,yaml,copy,logging,rdflib,pyshacl,owlready2,shutil
from pathlib import Path
logging.disable(logging.CRITICAL)
exec(open('/home/claude/work/bench/data_bench.py').read().split("TBOX=")[0].split("PRE=")[1].join(['PRE=','']))
PY='/home/claude/venv/bin/python';D=Path(tempfile.mkdtemp())
def sh(cmd,cwd=None):
    p=subprocess.run(cmd,capture_output=True,text=True,cwd=cwd);return p.returncode,p.stdout+p.stderr
def verdict(rc,out): return 'error' if rc else ('warning' if 'Warning' in out or 'warning:' in out.lower() else 'accepted')
def owl(t):
    try:
        g=rdflib.Graph().parse(data=PRE+t,format='turtle');p=str(D/'m.nt');g.serialize(p,format='nt',encoding='utf-8')
        w=owlready2.World();w.get_ontology('file://'+p+'?'+str(abs(hash(t)))) if False else w.get_ontology('file://'+p).load(format='ntriples')
        owlready2.sync_reasoner(w,debug=0);return 'error' if list(w.inconsistent_classes()) else 'accepted'
    except Exception as e: return 'error'
oc=':Sale a owl:Class . :LostSale a owl:Class ; owl:disjointWith :Sale . :Bill a owl:Class . :paid a owl:ObjectProperty ; rdfs:domain :Sale ; rdfs:range :Bill .'
OWL=dict(clean=oc,M1=oc.replace('rdfs:range :Bill','rdfs:range :Nowhere'),M2=oc+' :Bill a owl:Class ; rdfs:comment "a second, different definition" .',M3=oc+' :Bill rdfs:subClasOf :Sale .',M4=oc+' :Both a owl:Class ; rdfs:subClassOf :Sale, :LostSale .')
sc=':S a sh:NodeShape ; sh:targetClass :Bill ; sh:property [ sh:path :paid ; sh:minCount 1 ] .'
def shc(t):
    try: pyshacl.validate(rdflib.Graph().parse(data=PRE+':b a :Bill ; :paid :x .',format='turtle'),shacl_graph=rdflib.Graph().parse(data=PRE+t,format='turtle'),meta_shacl=True);return 'accepted'
    except Exception as e: return 'error'
SH=dict(clean=sc,M1=sc.replace(':targetClass :Bill',':targetClass :Nowhere'),M2=sc+' :S sh:targetClass :Other .',M3=sc.replace('sh:minCount','sh:minCont'),M4=sc.replace('sh:minCount 1','sh:minCount 2 ; sh:maxCount 1'))
lc="""id: https://x/s
name: s
prefixes: {linkml: 'https://w3id.org/linkml/', s: 'https://x/s/'}
default_prefix: s
imports: [linkml:types]
default_range: string
classes:
  Bill:
    attributes:
      id: {identifier: true}
  Sale:
    attributes:
      id: {identifier: true}
      bill: {range: Bill, required: true}
"""
def lkm(t):
    p=D/'s.yaml';p.write_text(t);return verdict(*sh(['/home/claude/venv/bin/gen-json-schema',str(p)]))
LK=dict(clean=lc,M1=lc.replace('range: Bill','range: Nowhere'),M2=lc+"  Bill:\n    attributes:\n      other: {}\n",M3=lc.replace('required: true','requird: true'),M4=lc.replace('required: true','required: true, maximum_cardinality: 0'))
O=Path('/home/claude/dl/ossie')
def osv(doc,schema,raw=None):
    p=D/'o.yaml';p.write_text(raw or yaml.safe_dump(doc,sort_keys=False));return verdict(*sh([PY,'-I',str(O/'validation/validate.py'),str(p),'--schema',str(O/schema)]))
on={'version':'0.3.0.dev0','name':'t','ontology':[{'concept':'Bill','type':'EntityType'},{'concept':'Sale','type':'EntityType','relationships':[{'name':'on','roles':[{'concept':'Bill'}],'verbalizes':['{Sale} is on {Bill}']}]}]}
sm={'version':'0.3.0.dev0','name':'t','datasets':[{'name':'bills','source':'a.bills','primary_key':['id'],'fields':[{'name':'id','expression':{'sql':'id'}}]},{'name':'sales','source':'a.sales','fields':[{'name':'bill','expression':{'sql':'bill'}}]}],'relationships':[{'name':'r','from':'sales','to':'bills','from_columns':['bill'],'to_columns':['id']}],'metrics':[{'name':'n','expression':{'sql':'COUNT(bills.id)'}}]}
def v(base,f): d=copy.deepcopy(base);f(d);return d
oo='ontology/ontology.json';cs='core-spec/ossie-schema.json'
OS={'clean':[osv(on,oo),osv(sm,cs)],
'M1':osv(v(on,lambda d:d['ontology'][1]['relationships'][0]['roles'][0].update(concept='Nowhere')),oo),
'M2':osv(v(on,lambda d:d['ontology'].append({'concept':'Bill','type':'EntityType'})),oo),
'M3':osv(v(on,lambda d:d['ontology'][0].update(descripton='x')),oo),
'M4':osv(v(on,lambda d:d['ontology'][1].update(requires=['Sale <> Sale'])),oo),
'M5':osv(v(sm,lambda d:d['metrics'][0]['expression'].update(sql='SUM(bills.no_such_column)')),cs),
'M6':osv(v(sm,lambda d:d['metrics'][0]['expression'].update(sql='SUM((bills.id')),cs)}
nm={'schema':'https://neo4j.com/docs/ontology-graph-spec/1.1.0/schema.json','version':'1','id':'t','nodes':{'bill':{'label':'Bill','properties':{'id':{'type':'STRING'}},'constraints':{'k':{'type':'KEY','properties':['id']}}},'sale':{'label':'Sale','properties':{'id':{'type':'STRING'}}}},'relationships':{'on':{'type':'ON','from':{'node':'sale'},'to':{'node':'bill'}}}}
def neo(doc,raw=None):
    p=D/'n.json';p.write_text(raw or json.dumps(doc));rc,o=sh(['node','/home/claude/work/npm/one.mjs',str(p)]);return o.strip().split()[0]
Path('/home/claude/work/npm/one.mjs').write_text("""import {GraphSpec,GraphModel,Validations} from '@neo4j/ontology-graph-spec';import fs from 'fs';
try{const m=GraphSpec.Json.decodeFromString(fs.readFileSync(process.argv[2],'utf8'));const i=GraphModel.validate(m,Validations.core).asJsReadonlyArrayView();console.log(i.length?'error':'accepted')}catch(e){console.log('error')}""")
dup=json.dumps(nm).replace('"nodes": {','"nodes": {"bill": {"label": "Other"}, ',1)
NE={'clean':neo(nm),'M1':neo(v(nm,lambda d:d['relationships']['on']['to'].update(node='nowhere'))),'M2':neo(None,dup),'M3':neo(v(nm,lambda d:d['nodes']['bill'].update(descripton='x'))),
'M4':neo(v(nm,lambda d:d['relationships']['on']['to'].update(min_count=2,max_count=1))),'M5':neo(v(nm,lambda d:d['nodes']['bill']['constraints']['k'].update(properties=['no_such'])))}
def okf(files):
    b=D/'okf';shutil.rmtree(b,ignore_errors=True);b.mkdir()
    for n,t in files.items():(b/n).write_text(t)
    rc,o=sh([PY,'-I','/home/claude/dl/open-knowledge-format/skills/okf-generate/scripts/validate.py',str(b),'--json'])
    j=json.loads(o);s=json.dumps(j).lower()
    return 'error' if rc else ('warning' if '"warning"' in s else 'accepted')
kc={'index.md':'---\nokf_version: "0.3"\n---\n\n# C\n\n* [Bill](bill.md)\n','bill.md':'---\ntype: Concept\ntitle: Bill\n---\nA bill.\n','sale.md':'---\ntype: Concept\ntitle: Sale\n---\nA sale on a [bill](/bill.md).\n'}
def kv(n,t):d=dict(kc);d[n]=t;return d
OK={'clean':okf(kc),'M1':okf(kv('sale.md',kc['sale.md'].replace('/bill.md','/nowhere.md'))),'M2':okf(kv('bill2.md',kc['bill.md'].replace('A bill.','A different bill.'))),'M3':okf(kv('sale.md',kc['sale.md'].replace('type:','tpye:'))),'M4':okf(kv('sale.md',kc['sale.md']+'A sale is never a sale.\n'))}
res=dict(OWL={k:owl(t) for k,t in OWL.items()},SHACL={k:shc(t) for k,t in SH.items()},LinkML={k:lkm(t) for k,t in LK.items()},Ossie=OS,Neo4j=NE,OKF=OK)
for k,x in res.items(): print(k,x)
json.dump(res,open('/home/claude/work/bench/model_results.json','w'),indent=1)
