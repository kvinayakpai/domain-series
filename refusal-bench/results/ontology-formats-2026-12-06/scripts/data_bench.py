import json,tempfile,rdflib,pyshacl,owlready2,logging
from linkml.validator import validate
logging.disable(logging.CRITICAL)
PRE='''@prefix : <http://x/> . @prefix owl: <http://www.w3.org/2002/07/owl#> . @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> . @prefix xsd: <http://www.w3.org/2001/XMLSchema#> . @prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> . @prefix sh: <http://www.w3.org/ns/shacl#> .
'''
TBOX=''':Audit a owl:Class . :Line a owl:Class . :Product a owl:Class . :Refund a owl:Class . :Debit a owl:Class . :Bill a owl:Class . :Payment a owl:Class . :Sale a owl:Class . :LostSale a owl:Class .
:Sale owl:disjointWith :LostSale . :LostSale rdfs:subClassOf owl:Nothing .
:status a owl:DatatypeProperty, owl:FunctionalProperty ; rdfs:domain :Audit ; rdfs:range [ a rdfs:Datatype ; owl:oneOf [ rdf:first "on shelf" ; rdf:rest [ rdf:first "empty" ; rdf:rest rdf:nil ] ] ] .
:Audit rdfs:subClassOf [ a owl:Restriction ; owl:onProperty :status ; owl:cardinality 1 ] .
:qty a owl:DatatypeProperty ; rdfs:range xsd:integer .
:sku a owl:DatatypeProperty, owl:FunctionalProperty . :Product owl:hasKey ( :sku ) .
:sold a owl:ObjectProperty ; rdfs:range :Product .
:answers a owl:ObjectProperty, owl:FunctionalProperty ; rdfs:range :Debit .
:Refund rdfs:subClassOf [ a owl:Restriction ; owl:onProperty :answers ; owl:cardinality 1 ] .
:approved a owl:ObjectProperty, owl:FunctionalProperty ; rdfs:domain :Bill ; rdfs:range :Payment .
:debited a owl:DatatypeProperty . :completed a owl:DatatypeProperty .
'''
CLEAN=dict(audit=':a1 a :Audit ; :status "on shelf" .',line=':l1 a :Line ; :qty 2 ; :sold :p1 .',product=':p1 a :Product ; :sku "A" . :p2 a :Product ; :sku "B" . [] a owl:AllDifferent ; owl:distinctMembers (:p1 :p2) .',
 refund=':r1 a :Refund ; :answers :d1 ; :debited "2026-06-20T18:30:00"^^xsd:dateTime ; :completed "2026-06-25T10:00:00"^^xsd:dateTime . :d1 a :Debit . :d2 a :Debit . [] a owl:AllDifferent ; owl:distinctMembers (:d1 :d2) .',
 bill=':b1 a :Bill ; :approved :y1 . :y1 a :Payment . :y2 a :Payment . [] a owl:AllDifferent ; owl:distinctMembers (:y1 :y2) .', sale=':s1 a :Sale .')
F=[('F01','code value not in the list','audit','"on shelf"','"maybe"'),
('F02','required value missing','audit',' ; :status "on shelf"',''),
('F03','wrong type: quantity is a word','line',':qty 2',':qty "two"'),
('F04','two products with one key','product',':sku "B"',':sku "A"'),
('F05','sale line points to no known product','line',':sold :p1',':sold :p9'),
('F06','one refund answers two debits','refund',':answers :d1',':answers :d1, :d2'),
('F07','refund answers no debit','refund',':answers :d1 ;',''),
('F08','one bill, two approved payments','bill',':approved :y1',':approved :y1, :y2'),
('F09','a sale also marked as a lost sale','sale','a :Sale','a :Sale, :LostSale'),
('F10','refund completed before the debit','refund','2026-06-25','2026-06-19'),
('F11','a lost sale entered as a record','sale',':s1 a :Sale .',':s1 a :Sale . :x1 a :LostSale .')]
SHAPES=''':A a sh:NodeShape ; sh:targetClass :Audit ; sh:property [ sh:path :status ; sh:in ("on shelf" "empty") ; sh:minCount 1 ; sh:maxCount 1 ] .
:L a sh:NodeShape ; sh:targetClass :Line ; sh:property [ sh:path :qty ; sh:datatype xsd:integer ] ; sh:property [ sh:path :sold ; sh:class :Product ; sh:minCount 1 ] .
:P a sh:NodeShape ; sh:targetClass :Product ; sh:sparql [ sh:select "SELECT $this WHERE { $this <http://x/sku> ?k . ?o <http://x/sku> ?k . FILTER(?o != $this) }" ] .
:R a sh:NodeShape ; sh:targetClass :Refund ; sh:property [ sh:path :answers ; sh:minCount 1 ; sh:maxCount 1 ; sh:class :Debit ] ; sh:property [ sh:path :debited ; sh:lessThanOrEquals :completed ] .
:B a sh:NodeShape ; sh:targetClass :Bill ; sh:property [ sh:path :approved ; sh:maxCount 1 ] .
:S a sh:NodeShape ; sh:targetClass :Sale ; sh:not [ sh:class :LostSale ] .
:N a sh:NodeShape ; sh:targetClass :LostSale ; sh:not [ sh:class :LostSale ] .
'''
def owl(data):
    g=rdflib.Graph().parse(data=PRE+TBOX+data,format='turtle');p=tempfile.mktemp('.nt');g.serialize(p,format='nt',encoding='utf-8')
    w=owlready2.World();o=w.get_ontology('file://'+p).load(format='ntriples')
    try: owlready2.sync_reasoner(w,debug=0);return False
    except owlready2.OwlReadyInconsistentOntologyError: return True
def shacl(data):
    g=rdflib.Graph().parse(data=PRE+data,format='turtle');s=rdflib.Graph().parse(data=PRE+SHAPES,format='turtle')
    return not pyshacl.validate(g,shacl_graph=s,advanced=True)[0]
def A(**k):return k
LK={'id':'https://x/s','name':'s','prefixes':{'linkml':'https://w3id.org/linkml/','s':'https://x/s/'},'default_prefix':'s','imports':['linkml:types'],'default_range':'string',
'enums':{'St':{'permissible_values':{'on shelf':{},'empty':{}}}},
'classes':{'Audit':{'attributes':{'id':A(identifier=True),'status':A(range='St',required=True)}},
'Product':{'attributes':{'sku':A(identifier=True)}},'Line':{'attributes':{'id':A(identifier=True),'qty':A(range='integer'),'sold':A(range='Product',inlined=False,required=True)}},
'Debit':{'attributes':{'id':A(identifier=True)}},'Refund':{'attributes':{'id':A(identifier=True),'answers':A(range='Debit',inlined=False,required=True),'debited':A(range='datetime'),'completed':A(range='datetime')}},
'Bill':{'attributes':{'id':A(identifier=True),'approved':A(multivalued=True,maximum_cardinality=1)}},
'Sale':{'attributes':{'id':A(identifier=True)}},'LostSale':{'attributes':{'id':A(identifier=True)}},
'Root':{'tree_root':True,'attributes':{n:A(range=r,multivalued=True,inlined=True,inlined_as_list=True,**e) for n,r,e in [('audits','Audit',{}),('products','Product',{}),('lines','Line',{}),('debits','Debit',{}),('refunds','Refund',{}),('bills','Bill',{}),('sales','Sale',{}),('lost','LostSale',{'maximum_cardinality':0})]}}}}
base=lambda:dict(audits=[{'id':'a1','status':'on shelf'}],products=[{'sku':'A'},{'sku':'B'}],lines=[{'id':'l1','qty':2,'sold':'A'}],debits=[{'id':'d1'},{'id':'d2'}],refunds=[{'id':'r1','answers':'d1','debited':'2026-06-20T18:30:00Z','completed':'2026-06-25T10:00:00Z'}],bills=[{'id':'b1','approved':['y1']}],sales=[{'id':'s1'}],lost=[])
def mut(i):
    d=base()
    if i=='F01':d['audits'][0]['status']='maybe'
    if i=='F02':del d['audits'][0]['status']
    if i=='F03':d['lines'][0]['qty']='two'
    if i=='F04':d['products'][1]['sku']='A'
    if i=='F05':d['lines'][0]['sold']='ZZZ'
    if i=='F06':d['refunds'][0]['answers']=['d1','d2']
    if i=='F07':del d['refunds'][0]['answers']
    if i=='F08':d['bills'][0]['approved']=['y1','y2']
    if i=='F10':d['refunds'][0]['completed']='2026-06-19T10:00:00Z'
    if i=='F11':d['lost']=[{'id':'x1'}]
    return d
def lk(d): return len(validate(d,LK,'Root').results)>0
res={}
allclean=' '.join(CLEAN.values())
print('clean control flagged: owl',owl(allclean),'shacl',shacl(allclean),'linkml',lk(base()))
for i,desc,k,a,b in F:
    assert a in CLEAN[k],i
    c=dict(CLEAN);c[k]=c[k].replace(a,b,1);d=' '.join(c.values())
    r={'owl':owl(d),'shacl':shacl(d),'linkml':None if i=='F09' else lk(mut(i))}
    res[i]=dict(desc=desc,**r);print(i,desc,r)
json.dump(res,open('/home/claude/work/bench/data_results.json','w'),indent=1)
