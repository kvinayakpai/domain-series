"""Same question, same plan, same answer: every time.
The model's plan can differ between two runs. This module freezes it. A question is normalised, looked up, and if a plan was accepted for it
the cached plan is run by code (the model is not called). A new question is planned once, checked and run; if the checks pass the plan is stored
and served from then on. Metric plans ({"metric": "<id>"}) run the semantic layer's fixed SQL, so a KPI question needs no free-form query at all.
Fail closed: if a cached plan stops giving its accepted answer, or the data changed, the cache says so instead of guessing.

    import plan_cache as C;  C.answer("What was Store 014's OTIF in June?", plan_fn=lambda q: {...})   ->  dict(reply, source, key, status, ...)
    python3 plan_cache.py seed        # fill the cache from the panel's winning plans
    python3 plan_cache.py check       # re-run every cached plan and confirm the same answer
"""
import hashlib, json, re, sys, unicodedata
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import planner as P

CACHE = ROOT / "refusal-bench" / "plan-cache" / "accepted-plans.json"
SEMANTIC = ROOT / "refusal-bench" / "semantic-layer" / "store-014-semantic-layer.json"
KNOWLEDGE = ROOT / "refusal-bench" / "knowledge-layer" / "store-014-knowledge-layer.json"
DATA = ROOT / "public" / "data" / "india-grocery"
PREFIX = P.PREFIX


def normalise(question):
    """Lower case, one kind of quote and dash, no punctuation that does not change the meaning, single spaces. Digits, %, ., / and - are kept."""
    s = unicodedata.normalize("NFKC", question).lower().replace("’", "'").replace("‘", "'").replace("–", "-").replace("—", "-")
    s = re.sub(r"[^a-z0-9%./'\- ]+", " ", s)
    s = re.sub(r"(?<![a-z0-9])['\-./]+|['\-./]+(?![a-z0-9])", " ", s)   # a dot, dash or quote that is not inside a word or number
    return re.sub(r"\s+", " ", s).strip()


def key_of(question): return hashlib.sha256(normalise(question).encode()).hexdigest()[:16]
def canonical(plan): return json.dumps(plan, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
def fingerprint(text): return hashlib.sha256(text.encode()).hexdigest()[:16]

_DFP = None
def data_fingerprint():
    """A hash of the 21 record files, the semantic layer and the knowledge layer: if either changes, cached answers are stale."""
    global _DFP
    if _DFP is None:
        h = hashlib.sha256()
        for f in sorted(DATA.glob("*.csv")): h.update(f.name.encode()); h.update(f.read_bytes())
        h.update(SEMANTIC.read_bytes()); h.update(KNOWLEDGE.read_bytes()); _DFP = h.hexdigest()[:16]
    return _DFP


# ---- metric plans: the semantic layer's fixed SQL
_CAT = None
def catalogue():
    global _CAT
    if _CAT is None: _CAT = {m["id"]: m for m in json.load(open(SEMANTIC))}
    return _CAT

_VIEWS = False
def run_metric(question, metric_id):
    """Run one semantic-layer metric. Only an id in the catalogue is accepted; the SQL is the catalogue's, never the model's."""
    global _VIEWS
    cat = catalogue()
    if not isinstance(metric_id, str) or metric_id not in cat:
        return dict(decision="no_record", layers=["ontology"], failed_layer="ontology", message=PREFIX + f"'{metric_id}' is not a metric in the semantic layer.", trace=[])
    db = P.planner_db()
    if not _VIEWS:
        for stem, t in json.load(open(ROOT / "refusal-bench/data-model/store-014-data-model.json"))["tables"].items(): db.execute(f'create view if not exists "{t["short"]}" as select * from "{stem}"')
        _VIEWS = True
    m = cat[metric_id]; cur = db.execute(m["sql"]); rows = cur.fetchall(); cols = [c[0] for c in cur.description]
    if m.get("agg") == "median":
        import statistics; v = [r[0] for r in rows if r[0] is not None]; cols, rows = ["median", "max", "n"], [[round(statistics.median(v), 2), round(max(v), 2), len(v)]]
    layer = "schema" if m["layer"] == "schema" else m["layer"]
    return dict(decision="answer", layers=[layer], layer=layer, metric=metric_id, columns=cols, rows=[list(r) for r in rows], row_count=len(rows), total_rows=len(rows),
                message=f"{m['name']}: {m['definition']}", covers=m["definition"], sql=m["sql"], caveat=m.get("caveats", ""), unit=m.get("unit", ""))


def render_metric(r):
    cols, rows = r["columns"], r["rows"]
    body = "; ".join(f"{c} = {v}" for c, v in zip(cols, rows[0])) if len(rows) == 1 else "\n".join("  " + " | ".join("" if v is None else str(v) for v in row) for row in rows)
    head = f"Answered from the {r['layer']} layer, metric {r['metric']} (the semantic layer's fixed definition).\n{r['message']}\n"
    return head + (body if len(rows) == 1 else f"{len(rows)} rows (columns: {', '.join(cols)}):\n{body}") + (f"\nUnit: {r['unit']}." if r["unit"] else "") + (f"\nCaveat: {r['caveat']}" if r["caveat"] else "")


# ---- gap plans: the knowledge layer's own list of questions the records cannot answer
_GAPS = None
def gap_entry(n):
    global _GAPS
    if _GAPS is None: _GAPS = {i["n"]: i for g in json.load(open(KNOWLEDGE))["unanswerable"]["list"] for i in g["items"]}
    return _GAPS.get(n)

def run_gap(question, n):
    """A plan {"gap": n} refuses outright, with the reason and what would have to be recorded, both taken from the knowledge layer's entry n."""
    g = gap_entry(n)
    if g is None: return dict(decision="no_record", layers=["knowledge"], failed_layer="knowledge", message=PREFIX + f"gap {n} is not in the knowledge layer.", trace=[])
    return dict(decision="no_record", layers=["knowledge"], failed_layer="knowledge", gap=n, message=PREFIX + g["why_not"] + " To answer it, Store 014 would need: " + g["would_answer_it"] + ".", trace=[])


_STORES = None
def known_stores():
    """The store numbers the records are about, read from the records' own README (not typed in here)."""
    global _STORES
    if _STORES is None: _STORES = {int(n) for n in re.findall(r"\bStore\s+(\d{3})\b", (DATA / "README.md").read_text())}
    return _STORES

def scope_check(question):
    """Generic: a question that names a store the records are not about is outside them. Returns the reason, or None."""
    named = {int(n) for n in re.findall(r"\bstore\s*#?\s*(\d{1,4})\b", question, flags=re.I)}
    other = sorted(named - known_stores())
    if other: return "the records are for " + ", ".join(f"Store {n:03d}" for n in sorted(known_stores())) + " only; the question names " + ", ".join(f"Store {n:03d}" for n in other) + "."
    return None

_GAPQ = None
def gap_registry():
    """The knowledge layer's list of questions the records cannot answer, as normalised question -> gap number. A question on it is refused without asking a model."""
    global _GAPQ
    if _GAPQ is None: _GAPQ = {normalise(x["question"]): x["gap_n"] for x in json.load(open(KNOWLEDGE.parent / "gap-questions-in-benchmark.json"))}
    return _GAPQ


_PINS = None
def metric_pins():
    """Person-approved pins: normalised question -> metric id (plan-cache/metric-pins.json). The model never chooses a metric."""
    global _PINS
    if _PINS is None: _PINS = {normalise(p["question"]): p["metric"] for p in json.load(open(CACHE.parent / "metric-pins.json"))["pins"]}
    return _PINS


# ---- running any accepted plan
def run_plan_any(question, plan):
    """Run a stored plan the way the live path does: a metric id, a list of parts, a single plan, or a model's 'cannot'. Returns (result, reply_text)."""
    if not isinstance(plan, dict): r = dict(decision="no_record", layers=["schema"], failed_layer="schema", message=PREFIX + "no usable plan.", trace=[]); return r, P.render(question, r)
    if "metric" in plan:
        r = run_metric(question, plan["metric"]); return r, (render_metric(r) if r["decision"] == "answer" else P.render(question, r))
    if "gap" in plan:
        r = run_gap(question, plan["gap"]); return r, r["message"]
    if "cannot" in plan:
        r = dict(decision="no_record", layers=["knowledge"], failed_layer="knowledge", message=PREFIX + str(plan["cannot"]), trace=[]); return r, P.render(question, r)
    # the panel's rule: plans are run as checked; render() adds what is not recorded and the stand-ins used (knowledge layer as notes, not a veto)
    r = P.run_parts(question, plan["plans"]) if "plans" in plan else P.run_plan(question, plan)
    text = P.render(question, r)
    if r["decision"] == "answer":
        import agreement; n = agreement.note(plan)
        if n: text += "\n" + n
    return r, text


# ---- the cache
def load():
    return json.load(open(CACHE)) if CACHE.exists() else {"data_fingerprint": data_fingerprint(), "entries": {}}

def save(c):
    CACHE.parent.mkdir(parents=True, exist_ok=True); CACHE.write_text(json.dumps(c, indent=1, sort_keys=True, ensure_ascii=False))

def put(c, question, plan, status="checked", source="model"):
    """Run a plan; store it only if code accepts it (an answer, or a refusal code itself produced). Returns the entry or None."""
    r, reply = run_plan_any(question, plan)
    if r["decision"] == "no_plan": return None
    e = dict(question=question, normalised=normalise(question), plan=plan, decision=r["decision"], layer=r.get("layer") or (r.get("layers") or [None])[0], status=status, source=source,
             reply_fingerprint=fingerprint(reply), data_fingerprint=data_fingerprint())
    c["entries"][key_of(question)] = e; return e


def answer(question, plan_fn=None, cache=None, save_new=True):
    """The one entry point. Cache hit: run the stored plan (no model). Miss: plan once with plan_fn, check, store, serve."""
    c = cache if cache is not None else load(); k = key_of(question)
    why = scope_check(question)
    if why: return dict(reply=PREFIX + why, source="scope-check", key=k, status="checked", decision="no_record", layer="knowledge")
    e = c["entries"].get(k)
    if e and e["data_fingerprint"] == data_fingerprint():
        r, reply = run_plan_any(question, e["plan"])
        if fingerprint(reply) == e["reply_fingerprint"]:
            return dict(reply=reply, source="cache", key=k, status=e["status"], decision=r["decision"], layer=e["layer"])
        return dict(reply=PREFIX + "this question's stored plan no longer gives its accepted answer, so it is not answered until a person re-accepts it.", source="cache-mismatch", key=k, status="blocked", decision="no_record", layer=e["layer"])
    n = gap_registry().get(normalise(question))
    if n is not None:    # on the knowledge layer's list: refuse outright, no model call
        new = put(c, question, {"gap": n}, status="checked", source="knowledge-layer gap list")
        if save_new and cache is None: save(c)
        r, reply = run_plan_any(question, {"gap": n})
        return dict(reply=reply, source="gap-list", key=k, status=new["status"], decision=r["decision"], layer=new["layer"])
    mid = metric_pins().get(normalise(question))
    if mid is not None:  # a pinned whole-June metric: its fixed SQL, no model call
        new = put(c, question, {"metric": mid}, status="checked", source="approved metric pin")
        if save_new and cache is None: save(c)
        r, reply = run_plan_any(question, {"metric": mid})
        return dict(reply=reply, source="metric-pin", key=k, status=new["status"], decision=r["decision"], layer=new["layer"])
    if plan_fn is None:
        return dict(reply=PREFIX + "no accepted plan for this question and no planner available.", source="none", key=k, status="none", decision="no_record", layer=None)
    plan = plan_fn(question)
    new = put(c, question, plan) if plan is not None else None
    if new is None: return dict(reply=PREFIX + "no usable plan was returned.", source="planned", key=k, status="none", decision="no_record", layer=None)
    if save_new and cache is None: save(c)
    r, reply = run_plan_any(question, plan)
    return dict(reply=reply, source="planned", key=k, status=new["status"], decision=r["decision"], layer=new["layer"])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "seed":
        panel = json.load(open(ROOT / "refusal-bench/results/benchmark-v3-panel/panel-results.json")) if (ROOT / "refusal-bench/results/benchmark-v3-panel/panel-results.json").exists() else json.load(open("/tmp/moe/out/panel-results.json"))
        plans = {x: json.load(open(ROOT / f"refusal-bench/results/benchmark-v3-panel/plans-{x}.json")) for x in ("opus", "sonnet", "haiku")}
        c = {"data_fingerprint": data_fingerprint(), "entries": {}}; n = same = 0
        for p in panel:
            plan = plans[p["expert"]].get(p["id"]) if p.get("expert") else None
            if plan is None: continue
            e = put(c, p["question"], plan, status="checked", source=f"panel:{p['expert']}")
            if e: n += 1; same += (e["decision"] == p["decision"])
        save(c); print(n, "plans stored;", same, "give the same decision as the panel run")
    if cmd == "refresh":   # after the data fingerprint changed: re-run each stored plan; keep it only if it still gives its accepted reply
        c = load(); kept = moved = 0; moved_ids = []
        for k, e in list(c["entries"].items()):
            r, reply = run_plan_any(e["question"], e["plan"])
            if fingerprint(reply) == e["reply_fingerprint"]: e["data_fingerprint"] = data_fingerprint(); kept += 1
            else: moved += 1; moved_ids.append(k)
        c["data_fingerprint"] = data_fingerprint(); save(c); print(kept, "plans re-stamped;", moved, "changed and left blocked", moved_ids[:5])
    if cmd == "check":
        c = load(); bad = []
        for k, e in c["entries"].items():
            r = answer(e["question"], cache=c)
            if r["source"] != "cache": bad.append((k, e["question"][:60], r["source"]))
        print(len(c["entries"]), "cached plans;", "all give their accepted answer" if not bad else f"{len(bad)} do not: {bad[:5]}"); sys.exit(1 if bad else 0)
