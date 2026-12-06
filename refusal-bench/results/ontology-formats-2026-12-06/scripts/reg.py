import json,re,yaml,rdflib,copy
src=open('/home/claude/work/bench/model_bench.py').read();exec(src.split('res=dict(OWL')[0])
K=json.load(open('/home/claude/dl/domain-series/refusal-bench/knowledge-layer/store-014-knowledge-layer.json'))['registry']
T=[re.match(r'(\w+) \[(\w+); (\w+)\]: (.*)',s).groups() for s in K];print('terms',len(T))
out={}
# OWL/SHACL (RDF)
g=rdflib.Graph();n=rdflib.Namespace('http://x/')
for t,st,gap,txt in T: g.add((n[t],n.status,rdflib.Literal(st)));g.add((n[t],n.gap,rdflib.Literal(gap)));g.add((n[t],rdflib.RDFS.comment,rdflib.Literal(txt)))
h=rdflib.Graph().parse(data=g.serialize(format='turtle'),format='turtle');out['OWL/RDF']=('own properties',len(set(h.subjects(n.status))))
# LinkML annotations
d=yaml.safe_load(lc);d['annotations']={t:f'{st};{gap};{txt}' for t,st,gap,txt in T};(D/'s.yaml').write_text(yaml.safe_dump(d,sort_keys=False))
from linkml_runtime.utils.schemaview import SchemaView
rc,o=sh(['/home/claude/venv/bin/gen-json-schema',str(D/'s.yaml')]);out['LinkML']=('annotations',len(SchemaView(str(D/'s.yaml')).schema.annotations),rc)
# Ossie annotations
d=copy.deepcopy(on);d['annotations']={t:{'status':st,'gap':gap,'text':txt} for t,st,gap,txt in T}
r=osv(d,oo)
if r=='error': d['annotations']={t:f'{st};{gap};{txt}' for t,st,gap,txt in T};r=osv(d,oo)
out['Ossie']=('annotations',len(yaml.safe_load(open(D/'o.yaml'))['annotations']),r)
d=copy.deepcopy(nm);d['extensions']={'custom':{'not_recorded':{t:{'status':st,'gap':gap,'text':txt} for t,st,gap,txt in T}}}
r=neo(d)
Path('/home/claude/work/npm/rt.mjs').write_text("""import {GraphSpec} from '@neo4j/ontology-graph-spec';import fs from 'fs';
const m=GraphSpec.Json.decodeFromString(fs.readFileSync(process.argv[2],'utf8'));const e=GraphSpec.Json.encodeToString(m);console.log(process.argv.slice(3).filter(t=>e.includes(t)).length)""")
out['Neo4j']=('extensions.custom',sh(['node','/home/claude/work/npm/rt.mjs',str(D/'n.json')]+[t[0] for t in T])[1].strip(),r)
f=dict(kc)
for t,st,gap,txt in T: f[t+'.md']=f'---\ntype: Not recorded\ntitle: {t}\nx-store014-status: {st}\nx-store014-gap: {gap}\n---\n{txt}\n'
r=okf(f);out['OKF']=('concept files',sum(1 for p in (D/'okf').glob('*.md') if 'x-store014-status' in p.read_text()),r)
print(out)
