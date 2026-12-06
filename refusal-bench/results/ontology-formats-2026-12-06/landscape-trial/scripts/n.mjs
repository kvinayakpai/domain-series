import {GraphSpec,GraphModel,Validations} from '@neo4j/ontology-graph-spec';import fs from 'fs';
const run=t=>{try{const m=GraphSpec.Json.decodeFromString(t);const i=GraphModel.validate(m,Validations.core);const a=i.asJsReadonlyArrayView?i.asJsReadonlyArrayView():[...i];console.log('issues',a.length,a.slice(0,5).map(x=>x.code+': '+x.message))}catch(e){console.log('error',String(e.message||e).slice(0,400))}};
const t=fs.readFileSync('/home/claude/work/out/store014.neo4j.json','utf8');run(t);
const o=JSON.parse(t);Object.values(o.relationships)[0].to.node='nowhere';console.log('planted fault:');run(JSON.stringify(o));
