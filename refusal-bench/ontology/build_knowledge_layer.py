"""Build the Store 014 knowledge layer: what the data model, semantic layer and ontology do not hold.
Sources: src/lib/kpis.ts (evaluated to knowledge-layer/kpis-from-kpis-ts.json), src/data/store014-gaps.json, public/data/india-grocery/store-014-map.json,
the Sources lists of the KPI posts, and the registry in planner_instructions_v4.txt.   python3 build_knowledge_layer.py"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / "refusal-bench" / "knowledge-layer"
D = json.load(open(OUT / "kpis-from-kpis-ts.json")); GAPS = json.load(open(ROOT / "src/data/store014-gaps.json")); MAP = json.load(open(ROOT / "public/data/india-grocery/store-014-map.json"))
SL = {m["id"]: m for m in json.load(open(ROOT / "refusal-bench/semantic-layer/store-014-semantic-layer.json"))}
BM = {m["gap_n"]: m for m in json.load(open(ROOT / "refusal-bench/knowledge-layer/gap-questions-in-benchmark.json"))}
LEARNED = json.load(open(OUT / "learned.json")); LB = {e["was"]["gap_n"]: e["benchmark_id"] for e in LEARNED["entries"] if "gap_n" in e["was"]}
CM = json.load(open(ROOT / "refusal-bench/concept-map/store-014-concept-map.json"))["concepts"]
METRICS = {"lfl": ["units_sold", "revenue"], "osa": ["osa", "osa_by_sku"], "lost-sales": [], "ira": ["count_accuracy", "count_variance_pct"], "shrink": ["count_adjust_units", "write_off_units"],
 "forecast": ["forecast_wmape", "forecast_bias"], "days-of-supply": ["days_cover"], "fresh-waste": ["write_off_rate", "write_off_by_reason", "fresh_units"], "pick-accuracy": ["pick_accuracy"],
 "fill-rate": ["fill_rate"], "on-time": ["on_time"], "otif": ["otif_delivery", "otif_line"], "net-adjustments": ["dc_adjust", "count_adjust_units"], "success-rate": ["upi_success_till", "upi_success_provider"],
 "technical-declines": ["upi_tech_fail", "upi_decline", "upi_timeout"], "charged-twice": ["extra_debits", "complaints"], "match-rate": ["extra_debits", "settle_check"], "refund-tat": ["refund_wait_debit", "refund_wait_complaint", "refund_cover"]}
CONCEPTS = {"lfl": ["sale"], "osa": ["stock"], "lost-sales": ["demand", "lost sale"], "ira": ["stock"], "shrink": ["stock change", "stock"], "forecast": ["forecast", "demand"], "days-of-supply": ["stock", "forecast"], "fresh-waste": ["stock change"],
 "pick-accuracy": ["pick", "case"], "fill-rate": ["store order", "case"], "on-time": ["shipment", "receiving"], "otif": ["shipment", "receiving", "pick"], "net-adjustments": ["stock change"], "success-rate": ["payment", "debit"],
 "technical-declines": ["payment"], "charged-twice": ["payment", "debit", "complaint"], "match-rate": ["payment", "debit", "settlement"], "refund-tat": ["debit", "refund", "complaint"]}
for k, ms in METRICS.items():
    for m in ms: assert m in SL, (k, m)
for k, cs in CONCEPTS.items():
    for c in cs: assert c in CM, (k, c)
# sources and post per KPI
POST = {}
for f in sorted((ROOT / "src/content/posts").glob("*.mdx")):
    t = f.read_text(encoding="utf-8"); k = re.search(r"^kpi: \"?([a-z-]+)\"?", t, re.M)
    if not k: continue
    src = t.split("## Sources", 1)[1] if "## Sources" in t else ""
    POST[k.group(1)] = dict(file=f.name, srcs=re.findall(r"^- (.+)$", src, re.M), title=re.search(r'^title: "(.*)"', t, re.M).group(1))
reg = [l.strip() for l in (ROOT / "refusal-bench/ontology/planner_instructions_v4.txt").read_text().split("\nKNOWLEDGE LAYER (what", 1)[1].splitlines()[1:] if l.strip()]
n18 = sum(len(d["kpis"]) for d in D); assert n18 == 18
L = ["# Store 014 knowledge layer", "",
"What the first three layers do not hold. The data model says what is recorded, the semantic layer defines the KPIs and metrics, and the ontology gives the concepts, links and rules. This layer holds the domain knowledge around them: where each KPI goes blind, what check exposes it, what an agent must do before acting, what each record can and cannot see, what the records cannot answer, and the stand-ins that may be given instead.", "",
f"- **KPI blind spots:** {n18}, from the Season 1 series (`src/lib/kpis.ts`), each tied to semantic-layer metrics, ontology concepts and outside sources", f"- **Records: what each sees:** {len(MAP['records'])} records, and {len(MAP['joins'])} joins between them with how often they agree",
f"- **Questions the 21 tables cannot answer:** {GAPS['questions_listed']} ({GAPS['no_answer_at_all']} with no answer at all, {GAPS['only_a_proxy']} with only a rough proxy), in {GAPS['groups']} groups; {len(BM)} benchmark questions (version 2, Q001 to Q313) are refused at the gap step", f"- **Learned from checks:** {len(LEARNED['entries'])} questions once listed as unanswerable that the records answer in full or in part, each with who decided (Part 6)", f"- **Not-recorded registry:** {len(reg)} terms with their stand-ins", "",
"## How an agent uses this layer", "",
"1. Answer from the data model and semantic layer first, then the ontology. Come here when the question asks for something none of them hold, or when a KPI is about to be acted on.",
"2. Before acting on a KPI, read its blind spot and run its check (Part 1). Say the stand-in when one is used.",
f"3. If the question is one of the {len(BM)} benchmark questions on the gap list (Part 3) and nothing here gives a stand-in, refuse politely and say what would answer it.", "4. If the question is a learned entry (Part 6), answer from what the records show and say what they do not hold.", "",
"## Part 1: the 18 KPI blind spots", "", "Each KPI was read from the record the store computes it from, and compared with an independent observation at Store 014 in June 2026 (a synthetic world, seed 42).", "",
"| # | KPI | Reported | Observed | What the record cannot see |", "|---|---|---|---|---|"]
i = 0; allk = []
for d in D:
    for k in d["kpis"]:
        i += 1; allk.append((i, d["id"], k)); r = k.get("reported") or {}; o = k.get("observed") or {}
        L.append(f"| {i} | {k['name']} | {r.get('value','-')} ({r.get('how','')}) | {o.get('value','-')} ({o.get('how','')}) | {k['blind']} |")
for i, dom, k in allk:
    p = POST.get(k["id"]); ms = METRICS[k["id"]]
    L += ["", f"### KPI {i}: {k['name']}  ({dom})", "", f"- **Drives:** {k['drives']}", f"- **Usually computed as:** {k['computed']}", f"- **Blind spot:** {k['blind']}", f"- **Check that exposes it:** {k['check']}", f"- **Rule for an agent:** {k['agent']}",
          f"- **At Store 014:** {k['example']}"]
    if k.get("hero"): L.append(f"- **Cost and time to find:** {k['hero']['cost']}. {k['hero']['found']}")
    L += [f"- **Semantic-layer metrics:** " + (", ".join(f"`{m}`" for m in ms) if ms else "none: the thing is not recorded (knowledge only)"), f"- **Ontology concepts:** {', '.join(CONCEPTS[k['id']])}"]
    if p: L += [f"- **Post:** `{p['file']}`", "- **Outside sources:**"] + [f"  - {s}" for s in p["srcs"]]
L += ["", "## Part 2: what each record can and cannot see", "", "A record either looks at the world or copies another record. This is what each one writes from and sees.", "", "| Record | Written by | Looks at | What it sees |", "|---|---|---|---|"]
for r in MAP["records"]: L.append(f"| {r['name']} (`{r['file']}`) | {r['written_by']} | {', '.join(x['thing'] + ' (' + x['how'] + ')' for x in r['looks_at']) or 'nothing'} | {r.get('sees', '-')} |")
L += ["", "Things no record looks at: " + ", ".join(t["name"] for t in MAP["things"] if not t["looked_at_by"]) + ". Nothing looked at what was on a pallet in June.", "", "### Joins between records, and how often they agree", "", "A join that has never disagreed is a copy: a test on it can only pass. Observations can disagree.", "", "| Join | Compares | Agree | Kind |", "|---|---|---|---|"]
for j in MAP["joins"]: L.append(f"| {j['a']} with {j['b']} | {j['how']} | {j['agree']} of {j['compared']} | {j['kind']} |")
L += ["", "## Part 3: what the 21 tables cannot answer", "", f"{GAPS['questions_listed']} business questions, grouped. **N** = no answer at all, **P** = only a rough proxy. Five kinds of gap: {', '.join(GAPS['five_kinds_of_gap'])}.", ""]
for g in GAPS["list"]:
    L += [f"### {g['group']}", "", "| # | Benchmark ID | Question | N or P | Why not | What would answer it |", "|---|---|---|---|---|---|"]
    for x in g["items"]: L.append(f"| {x['n']} | {BM[x['n']]['benchmark_id'] if x['n'] in BM else LB[x['n']] + ' (answered in part: Part 6)'} | {x['question']} | {x['kind']} | {x['why_not']} | {x['would_answer_it']} |")
    L.append("")
L += ["## Part 4: the not-recorded registry and its stand-ins", "", "`term [status; kind of gap]: what is not recorded and what stands in`. Status *not_recorded* = nothing stands in; *proxy* = a labelled stand-in may be given.", ""] + [f"- {x}" for x in reg]
L += ["", "## Part 5: how to refuse", "", "When nothing in the four layers answers the question, say so politely and name the gap: **who** (no identity), **what did not happen** (absent events), **why** (no cause recorded), **what else** (outside the 11 products and these tables), **how long** (no duration recorded). Then say what would answer it (Part 3). Prefix used by the system: \"Sorry, I'm not in a position to answer this from Store 014's records: \".", ""]
L += ["## Part 6: learned from checks", "", LEARNED["note"], ""]
for e in LEARNED["entries"]:
    lim = e["records_do_not_show"]; gi = {i["n"]: i for g in GAPS["list"] for i in g["items"]}
    L += [f"### {e['id']}: {e['benchmark_id']}", "", f"- **Question:** {e['question']}", (f"- **Was:** gap {e['was']['gap_n']} ({e['was']['kind']}): {e['was']['why_not']}" if "gap_n" in e["was"] else f"- **Was:** {e['was']['verdict']}: {e['was']['note']}"),
          f"- **Found by:** {e['found_by']}; {e['verified']}", f"- **Decided by:** {e['decided_by']}", f"- **What changed:** {e['what_changed']}",
          "- **What the records show:** " + "; ".join(f"`{x['metric']}`" + (f" with {json.dumps(x['settings'], ensure_ascii=False)}" if x['settings'] else "") for x in e["records_show"]),
          "- **What they do not hold:** " + ((f"gap {lim['gap_n']}: {gi[lim['gap_n']]['why_not']}" if "gap_n" in lim else lim["why_not"]) if lim else "nothing the question needs"),
          f"- **Reply reviewed by a person:** {'yes' if e['reply_reviewed_by_a_person'] else 'not yet'}"] + ([f"- **Open:** {e['open']}"] if e.get("open") else []) + [""]
(OUT / "store-014-knowledge-layer.md").write_text("\n".join(L), encoding="utf-8")
json.dump(dict(kpis=[dict(n=i, domain=dom, **k, metrics=METRICS[k["id"]], concepts=CONCEPTS[k["id"]], post=POST.get(k["id"])) for i, dom, k in allk], records=MAP["records"], joins=MAP["joins"], unanswerable=GAPS, registry=reg, learned=LEARNED), open(OUT / "store-014-knowledge-layer.json", "w"), indent=1, ensure_ascii=False)
print("ok", len(L), "lines;", sum(1 for k in POST), "posts matched")
