"""Diagrams for the post "Same question, same answer: the technical steps in detail".

One picture per layer of the answer path. The ontology picture is read from the
Turtle file itself (every class and every link), and the semantic-layer picture
uses a real metric and a real binding run through refusal-bench/ontology/semantic.py,
so neither can drift from the code without this script showing it.

Run from the repository root:  python3 scripts/diagrams/steps_in_detail.py
Needs rdflib and Graphviz (dot).
"""
import json
import subprocess
import sys
from pathlib import Path

import rdflib
from rdflib import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public/images/same-question-same-answer-the-steps-in-detail"
TTL = ROOT / "public/data/ontology/store-014.ttl"
RB = ROOT / "refusal-bench"

INK, MUTED, LINE = "#12372A", "#5B6B64", "#8DB8A5"
GROUPS = {  # name: (label, ink, fill)
    "core": ("Core: what is sold, and where", "#2F5D8A", "#E6EEF8"),
    "truck": ("The truck", "#1F6F54", "#E3F1EA"),
    "shelf": ("The shelf", "#B27A12", "#FBF0D9"),
    "money": ("The money", "#A5472E", "#F6E4DE"),
    "codes": ("Code lists", "#6B4C9A", "#EFE8F7"),
    "meta": ("Rules and records", "#444444", "#EEEEEE"),
}
REFUSE = ("#A5472E", "#F6E4DE")
OK = ("#1F6F54", "#E3F1EA")
STEP = ("#2F5D8A", "#E6EEF8")
MODEL = ("#B27A12", "#FBF0D9")

HEAD = ('bgcolor="white";pad=0.4;fontname="Helvetica";'
        'node[shape=box,style="rounded,filled",fontname="Helvetica",fontsize=20,penwidth=2,margin="0.22,0.12"];'
        f'edge[fontname="Helvetica",fontsize=16,color="{MUTED}",fontcolor="{MUTED}",penwidth=1.8,arrowsize=0.9];')


def q(s, left=False):
    s = str(s).replace("\\", "\\\\").replace('"', '\\"')
    s = s.replace("\n", "\\l") + "\\l" if left else s.replace("\n", "\\n")
    return '"' + s + '"'


def node(i, label, colours, shape=None, extra="", left=False):
    ink, fill = colours
    sh = f",shape={shape}" if shape else ""
    return f'{q(i)}[label={q(label, left)},color="{ink}",fillcolor="{fill}",fontcolor="{ink}"{sh}{extra}];'


def title(text, sub=None):
    t = f'<<b>{text}</b>' + (f'<br/><font point-size="18" color="{MUTED}">{sub}</font>' if sub else "") + ">"
    return f'labelloc=t;labeljust=l;fontsize=28;fontcolor="{INK}";label={t};'


def render(name, dot):
    OUT.mkdir(parents=True, exist_ok=True)
    src = Path(__file__).with_suffix("") / f"{name}.dot"
    src.parent.mkdir(exist_ok=True)
    src.write_text(dot)
    subprocess.run(["dot", "-Tpng", "-Gdpi=110", str(src), "-o", str(OUT / f"{name}.png")], check=True)
    w, h = subprocess.run(["python3", "-c", f"import struct;d=open({str(OUT / (name + '.png'))!r},'rb').read(24);print(*struct.unpack('>II',d[16:24]))"],
                          capture_output=True, text=True, check=True).stdout.split()
    print(f"{name}.png  {w} x {h}")


# ---------------------------------------------------------------- ontology
def ontology():
    g = rdflib.Graph()
    g.parse(TTL)
    n = lambda x: str(x).split("#")[-1].split("/")[-1]
    classes = sorted({n(c) for c in g.subjects(RDF.type, OWL.Class) if isinstance(c, rdflib.URIRef)})
    group = {
        "core": ["Product", "Item", "Customer", "Place", "Site", "Shelf", "Backroom", "WarehouseSlot"],
        "truck": ["StoreOrder", "Pick", "Case", "Pallet", "Shipment", "Receiving"],
        "shelf": ["Stock", "StockChange", "Forecast", "Demand", "Sale", "LostSale", "Bill"],
        "money": ["PaymentAttempt", "Debit", "Settlement", "Refund", "Complaint"],
        "codes": ["ScanMethod", "StockBasis", "TillStatus", "UpiStatus"],
        "meta": ["Rule", "Kpi", "Record"],
    }
    placed = [c for v in group.values() for c in v]
    missing = sorted(set(classes) - set(placed))
    extra = sorted(set(placed) - set(classes))
    if missing or extra:
        sys.exit(f"ontology changed: not placed {missing}, not in file {extra}")
    label = {n(c): str(g.value(c, RDFS.label) or n(c)) for c in g.subjects(RDF.type, OWL.Class)}

    links, open_ended = [], []
    for p in sorted(set(g.subjects(RDF.type, OWL.ObjectProperty)), key=str):
        d, r = g.value(p, RDFS.domain), g.value(p, RDFS.range)
        if d is not None and r is not None and n(d) in classes and n(r) in classes:
            links.append((n(d), n(p), n(r)))
        else:
            open_ended.append((n(p), n(r) if r is not None else None))
    subs = [(n(c), n(o)) for c in g.subjects(RDF.type, OWL.Class) for o in g.objects(c, RDFS.subClassOf)
            if isinstance(o, rdflib.URIRef) and n(o) in classes]
    rules = len(set(g.subjects(RDF.type, rdflib.URIRef(str(TTL_NS) + "Rule"))))

    d = ["digraph G{", HEAD, "rankdir=TB;nodesep=0.6;ranksep=0.7;newrank=true;compound=true;",
         title(f"The Store 014 ontology: {len(classes)} classes and how they link",
               f"Read from store-014.ttl. Solid arrows are links between classes; dashed arrows mean \"is a kind of\". {rules} rules act on the classes.")]
    for key, members in group.items():
        lab, ink, fill = GROUPS[key]
        d.append(f'subgraph cluster_{key}{{label={q(lab)};labeljust=l;fontsize=22;fontname="Helvetica-Bold";fontcolor="{ink}";'
                 f'style="rounded,dashed";color="{ink}";penwidth=1.6;margin=18;')
        for c in members:
            d.append(node(c, label[c], (ink, fill)))
        d.append("}")
    for a, p, b in links:
        d.append(f'{q(a)}->{q(b)}[label={q(" " + p)}];')
    for a, b in subs:
        d.append(f'{q(a)}->{q(b)}[style=dashed,label=" is a",color="{LINE}",fontcolor="{LINE}"];')
    d.append(f'"Rule"->"Kpi"[label=" solves",style=bold];')
    note = "Links any class can use: " + ", ".join(p for p, _ in open_ended)
    d.append(f'note[shape=note,label={q(note)},color="{MUTED}",fillcolor="white",fontcolor="{MUTED}",fontsize=17];')
    d.append('"Record"->note[style=invis];')
    d.append("}")
    render("ontology_graph", "\n".join(d))
    print(f"  classes {len(classes)}, links drawn {len(links)}, is-a {len(subs)}, open-ended {len(open_ended)}")


TTL_NS = "https://kvinayakpai.github.io/domain-series/ontology/store-014#"


def check_ns():
    g = rdflib.Graph()
    g.parse(TTL)
    for p, ns in g.namespaces():
        if p == "s14":
            return str(ns)
    return TTL_NS


# ---------------------------------------------------------------- ontology checks
def ontology_checks():
    d = ["digraph G{", HEAD, "rankdir=TB;nodesep=0.3;ranksep=0.6;compound=true;",
         title("How the ontology is checked", "Two scripts check it. The planted faults must be caught, to prove the checks can fail.")]
    d += [node("ttl", "Ontology in Turtle\n33 classes, 12 rules", STEP),
          node("shp", "SHACL shapes\nwhat a valid graph looks like", STEP),
          node("bind", "Binding layer\nclass and code value\n→ table, column, value", STEP),
          node("csv", "The 21 CSV files", STEP, shape="cylinder")]
    d.append('subgraph cluster_a{label="scripts/ontology/check.py";labeljust=l;fontsize=20;fontname="Courier-Bold";style="rounded,dashed";color="#2F5D8A";fontcolor="#2F5D8A";')
    for i, t in enumerate(["Write the ontology in more formats", "pySHACL: validate the June graph", "owlrl: run the OWL 2 RL rules",
                           "HermiT (Owlready2): reason", "Oxigraph: three SPARQL questions"]):
        d.append(node(f"a{i}", t, OK))
    d.append("}")
    d.append(node("json", "JSON of what each tool said\n→ read by the site's tests", OK, shape="note"))
    d.append('subgraph cluster_b{label="check_bindings.py";labeljust=l;fontsize=20;fontname="Courier-Bold";style="rounded,dashed";color="#1F6F54";fontcolor="#1F6F54";')
    for i, t in enumerate(["1. pySHACL with the base ontology\nmerged in, OWL RL inference on",
                           "2. HermiT: the merged ontology\nis consistent",
                           "3. Data: every bound column and code\nis in the files, every code in the files is bound",
                           "4. Planted faults must be caught:\na column in no table, a flag on a missing table,\na bill that is also a table"]):
        d.append(node(f"b{i}", t, REFUSE if i == 3 else OK))
    d.append("}")
    d += ['ttl->a0[lhead=cluster_a];', 'shp->a1;', 'a0->a1->a2->a3->a4[style=invis];', 'a4->json;',
          'ttl->b0;', 'shp->b0;', 'bind->b0;', 'b0->b1->b2->b3[style=invis];', 'csv->b2;', 'bind->b2;']
    d.append("}")
    render("ontology_checks", "\n".join(d))


# ---------------------------------------------------------------- semantic layer
def semantic():
    sys.path.insert(0, str(RB / "ontology"))
    import semantic as S
    M = {m["id"]: m for m in json.load(open(RB / "semantic-layer/store-014-semantic-layer.json"))}
    m = M["forecast_wmape"]
    atta = ["ATTA-WW-10KG", "ATTA-WW-1KG", "ATTA-WW-5KG"]
    asked = ["2026-06-20", "2026-07-05"]
    r = S.run(m, {"product": atta, "window": asked})
    value = r["rows"][0][0]
    errs = []
    for mid, st in [("otif_delivery", {"product": ["x"]}), ("forecast_wmape", {"window": ["2026-07-01", "2026-07-05"]})]:
        try:
            S.bind(M[mid], st)
        except ValueError as e:
            errs.append(str(e))
    wrap = lambda s, w=62: "\n".join(_wrap(s, w))
    params = ", ".join(f"{k} = {v}" for k, v in r["params"].items())

    d = ["digraph G{", HEAD, "rankdir=TB;nodesep=0.4;ranksep=0.55;compound=true;",
         title("Semantic layer: a question binds to a fixed metric",
               "A real run through semantic.py. Nothing from the question is pasted into the SQL.")]
    d.append(node("q", "Question: forecast error for atta, 20 June to 5 July", MODEL))
    d.append(node("pick", f"Metric: {m['name']}\nsettings it declares: product → {m['settings']['product']},  window → {m['settings']['window']}", STEP))
    d.append(node("tpl", "Fixed SQL with marked places\n\n" + wrap(m["sql"], 70), STEP, extra=',fontname="Courier",fontsize=16'))
    d.append('subgraph cluster_places{label="Code fills the three kinds of place";labeljust=l;fontsize=20;style="rounded,dashed";color="#2F5D8A";fontcolor="#2F5D8A";')
    d.append(node("p1", "{product:<column>}\n→ <column> in (:p0, :p1, …)\nor 1=1 when no product is named", STEP, extra=',fontname="Courier",fontsize=16'))
    d.append(node("p2", "{window:<column>}\n→ substr(<column>,1,10)\nbetween :w_from and :w_to", STEP, extra=',fontname="Courier",fontsize=16'))
    d.append(node("p3", ":<name>\n→ a value the question must give\n(threshold, rate). No default.", STEP, extra=',fontname="Courier",fontsize=16'))
    d.append("}")
    d.append(node("clip", "Window cut to the dates the source covers\nnote: " + wrap(r["notes"][0], 58), OK))
    d.append(node("sql", "Bound SQL\n\n" + wrap(r["sql"], 70) + "\n\nvalues: " + wrap(params, 70), OK, extra=',fontname="Courier",fontsize=16'))
    d.append(node("ans", f"Answer: {value}% (forecast error against recorded sales)\nplus the date note", OK))
    d.append(node("r1", "Refused: a setting the metric does not declare\n“" + errs[0] + "”", REFUSE))
    d.append(node("r2", "Refused: no asked date is covered\n“" + wrap(errs[1], 50) + "”", REFUSE))
    d += ["q->pick;", "pick->tpl;", "tpl->p2[lhead=cluster_places];", "p1->clip[style=invis];", "p2->clip;", "clip->sql;", "sql->ans;",
          'pick->r1[label=" e.g. OTIF for atta",style=dashed,color="#A5472E",fontcolor="#A5472E"];',
          'clip->r2[label=" e.g. 1–5 July",style=dashed,color="#A5472E",fontcolor="#A5472E"];',
          "{rank=same;clip;r2}"]
    d.append("}")
    render("semantic_layer", "\n".join(d))
    print(f"  example value {value}, notes {r['notes']}, refusals {errs}")


def _wrap(s, w):
    out, line = [], ""
    for word in s.split(" "):
        if len(line) + len(word) + 1 > w and line:
            out.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    out.append(line)
    return out


# ---------------------------------------------------------------- conversation layer
def conversation():
    rules = json.load(open(RB / "knowledge-layer/conversation-rules.json"))
    nmetrics = len(rules["metrics"])
    d = ["digraph G{", HEAD, "rankdir=TB;nodesep=0.35;ranksep=0.6;compound=true;",
         title("Conversation layer: the model proposes, code decides",
               "Code holds the state of the conversation. A model may only propose the next step.")]
    d.append(node("user", "User's next turn", MODEL))
    d.append(node("model", "Model proposes ONE next step", MODEL))
    d.append('subgraph cluster_kinds{label="The five kinds of step code accepts";labeljust=l;fontsize=20;style="rounded,dashed";color="#2F5D8A";fontcolor="#2F5D8A";')
    for i, t in enumerate(["A new question", "A set of metrics\nto run", "“Show the working”",
                           "A shortcut the knowledge\nlayer says does not hold", "A sentence to check\nbefore it is published"]):
        d.append(node(f"k{i}", t, STEP))
    d.append("}")
    d.append(node("no", "Anything else → refused", REFUSE))
    d.append(node("run", "Code checks and runs the step\n(metrics through the semantic layer, no model call)", OK))
    d.append('subgraph cluster_state{label="State kept by code";labeljust=l;fontsize=20;style="rounded,dashed";color="#1F6F54";fontcolor="#1F6F54";')
    d.append(node("s1", "Figures calculated", OK))
    d.append(node("s2", "Labels and limits\n(only ever added to)", OK))
    d.append(node("s3", "What the user said\n(never used as a record)", OK))
    d.append("}")
    d.append(node("rules", f"conversation-rules.json\n• label a reply must carry, and what the figure stands in for ({nmetrics} metrics in the file)\n"
                           "• shortcuts that look right and are not:\n"
                           "   – starting the refund clock at the complaint\n"
                           "   – reading the till's status as final\n"
                           "   – treating the refunds table as who is still owed", STEP, shape="note", left=True))
    d.append(node("pub", "Publishing check (a word check)\nnumbers · stated basis · confidence words\nno confidence level accepted yet", OK))
    d.append(node("reply", "Reply", OK))
    d.append(node("limit", "Limit: it checks form and numbers,\nnot whether a sentence is true\n(it let “all refunds within 5 days” through)", REFUSE, shape="note"))
    d += ["user->model;", "model->k2[lhead=cluster_kinds];", 'model->no[style=dashed,color="#A5472E"];',
          "k2->run[ltail=cluster_kinds];", "run->s2[lhead=cluster_state];", "rules->run;", "s2->pub[ltail=cluster_state];",
          "pub->reply;", 'pub->limit[style=dotted,arrowhead=none];', "{rank=same;model;no}", "{rank=same;run;rules}"]
    d.append("}")
    render("conversation_layer", "\n".join(d))


# ---------------------------------------------------------------- planner
def planner():
    d = ["digraph G{", HEAD, "rankdir=TB;nodesep=0.5;ranksep=0.5;",
         title("Offline planner: the model drafts a plan, code does the rest",
               "The model never writes SQL and never writes the answer.")]
    d.append(node("q", "Question", MODEL))
    d.append(node("m", "Model drafts a fixed-form JSON plan\ntable · joins · conditions · groups · selected expressions\norder · limit (at most 200 rows) · the layer it thinks answers", MODEL))
    steps = [("c1", "1. Registry: can any record hold the answer?",
              "Refused: names of staff, drivers, suppliers, households;\ncauses (theft, weather); “who approved”"),
             ("c2", "2. Every table, column, join, value, function\nand aggregate is defined in the ontology?",
              "Refused: anything undefined\n(never repaired)"),
             ("c3", "3. Every day, month-day and year in the\nquestion appears in the plan?",
              "Refused: period dropped or changed")]
    prev = "m"
    for i, (k, t, r) in enumerate(steps):
        d.append(node(k, t, STEP))
        d.append(node(k + "x", r, REFUSE))
        d.append(f'{prev}->{k};')
        d.append(f'{k}->{k}x[label=" no",color="#A5472E",fontcolor="#A5472E"];')
        d.append(f'{{rank=same;{k};{k}x}}')
        prev = k
    d.append(node("c1n", "Who / why with a bill, provider reference,\norder, shipment or stock adjustment\n→ passes with a stand-in note", OK, shape="note"))
    d.append('c1->c1n[style=dotted,arrowhead=none];')
    d.append(node("c4", "4. Code compiles the SQL and runs it", OK))
    d.append(node("c5", "5. Reply written from the rows,\nwith the plan in plain words", OK))
    d.append(node("two", "A second, independent planner\ndoes the same", MODEL))
    d.append(node("agree", "Do the two results agree?", STEP, shape="diamond", extra=',style="filled"'))
    d.append(node("ans", "Answer", OK))
    d.append(node("ref", "Refused", REFUSE))
    d.append("q->m;")
    d += ['c3->c4[label=" yes"];', "c4->c5;", "c5->agree;", "two->agree;", 'agree->ans[label=" yes"];',
          'agree->ref[label=" no",color="#A5472E",fontcolor="#A5472E"];', "{rank=same;c5;two}"]
    d.append(node("lim", "Known limit: code checks a plan's form, not its meaning.\nAgreement and the plan in words are the guard.", REFUSE, shape="note"))
    d.append("ans->lim[style=invis];")
    d.append("}")
    render("planner", "\n".join(d))


# ---------------------------------------------------------------- plan cache
def plan_cache():
    d = ["digraph G{", HEAD, "rankdir=TB;nodesep=0.45;ranksep=0.55;",
         title("Plan cache: three fingerprints decide whether a stored plan may run",
               "The steps were accepted, not the numbers.")]
    d.append(node("q", "Question with a stored, accepted plan", MODEL))
    d.append('subgraph cluster_fp{label="Each stored plan carries";labeljust=l;fontsize=20;style="rounded,dashed";color="#2F5D8A";fontcolor="#2F5D8A";')
    d.append(node("f1", "Data fingerprint\nhash of every record file", STEP))
    d.append(node("f2", "Logic fingerprint\nmetric definitions · gap list · learned entries\nontology (less covered dates) · date rules", STEP))
    d.append(node("f3", "Reply fingerprint\nthe reply given when it was accepted", STEP))
    d.append("}")
    d.append(node("L", "Logic changed?", STEP, shape="diamond", extra=',style="filled"'))
    d.append(node("wait", "Plan waits\n(until refresh re-stamps it)", REFUSE))
    d.append(node("D", "Records changed?", STEP, shape="diamond", extra=',style="filled"'))
    d.append(node("new", "Run the accepted steps\non the new records", OK))
    d.append(node("R", "Same reply as\nwhen accepted?", STEP, shape="diamond", extra=',style="filled"'))
    d.append(node("ok", "Answer", OK))
    d.append(node("blk", "Plan blocked,\nand the reply says so", REFUSE))
    d += ["q->f2[lhead=cluster_fp];", "f2->L[ltail=cluster_fp];",
          'L->wait[label=" yes",color="#A5472E",fontcolor="#A5472E"];', 'L->D[label=" no"];',
          'D->new[label=" yes"];', 'D->R[label=" no"];', 'R->ok[label=" yes"];',
          'R->blk[label=" no",color="#A5472E",fontcolor="#A5472E"];', "{rank=same;L;wait}", "{rank=same;D;new}", "{rank=same;ok;blk}"]
    d.append(node("cmd", "Four commands\n"
                         "refresh      re-run plans after a logic change; re-stamp only exact matches\n"
                         "newrecords   re-stamp plans for new records\n"
                         "clear        remove only plans nobody has reviewed\n"
                         "review       record a person's approval of one plan", STEP, shape="note",
                  extra=',fontname="Courier",fontsize=17', left=True))
    d.append("ok->cmd[style=invis];")
    d.append("}")
    render("plan_cache", "\n".join(d))


if __name__ == "__main__":
    TTL_NS = check_ns()
    ontology()
    ontology_checks()
    semantic()
    conversation()
    planner()
    plan_cache()
