import json,sys
sys.path.insert(0,'/home/claude/domain-series/refusal-bench/ontology')
import step2
P=json.load(open('/tmp/moe/s2/plans-opus-b1.json'))
Q={x['id']:x for x in json.load(open('/tmp/moe/s2/q-b1.json'))}
for qid,p in P.items():
  if 'cannot' in p: continue
  for i,pp in enumerate(p.get('plans',[p])):
    r=step2.run_at(Q[qid]['question'],pp,Q[qid]['layer'])
    if r['decision']!='answer' or r.get('row_count')==0: print(qid,i,r['decision'],r.get('row_count'),str(r.get('message'))[:200])
