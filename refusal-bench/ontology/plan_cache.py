"""Same question, same plan, same answer: every time.
The model's plan can differ between two runs. This module freezes it. A question is normalised, looked up, and if a plan was accepted for it
the cached plan is run by code (the model is not called). A new question is planned once, checked and run; if the checks pass the plan is stored
and served from then on. Metric plans ({"metric": "<id>"}) run the semantic layer's fixed SQL, so a KPI question needs no free-form query at all.
Fail closed: if a stored plan stops giving its accepted answer on the same records, it is blocked instead of guessed. What is frozen is the
steps (the plan), not the reply: when the records change, the same steps run on the new records. When the logic changes (the semantic or
knowledge layer, the ontology), stored plans are used again only after `refresh` shows they give the same replies as before.
Who accepted a plan is written in its source; no plan here has been reviewed by a person.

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
DATA = P.R.DATA
ONTOLOGY = [ROOT / "public" / "data" / "ontology" / "store-014.ttl", ROOT / "public" / "data" / "ontology" / "store-014-data.ttl"]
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

_DFP = _LFP = None
def data_fingerprint():
    """A hash of the 21 record files. When it changes, stored plans run on the new records (the steps were accepted, not the numbers)."""
    global _DFP
    if _DFP is None:
        h = hashlib.sha256()
        for f in sorted(DATA.glob("*.csv")): h.update(f.name.encode()); h.update(f.read_bytes())
        _DFP = h.hexdigest()[:16]
    return _DFP

def logic_fingerprint():
    """A hash of the written-down logic the answer path reads: the metrics' definitions (not their computed values), the knowledge
    layer's list of questions the records cannot answer and what checks taught it (learned.json), the ontology (less the dates the records cover, which come from the records)
    and the date rules. When it changes, stored plans wait for `refresh`. New records alone do not change it."""
    global _LFP
    if _LFP is None:
        h = hashlib.sha256()
        h.update(json.dumps([{k: v for k, v in m.items() if k != "value"} for m in json.load(open(SEMANTIC))], sort_keys=True).encode())
        h.update(json.dumps(json.load(open(KNOWLEDGE))["unanswerable"], sort_keys=True).encode())
        h.update((KNOWLEDGE.parent / "gap-questions-in-benchmark.json").read_bytes())
        h.update((KNOWLEDGE.parent / "learned.json").read_bytes()); h.update((KNOWLEDGE.parent / "readings.json").read_bytes()); h.update((KNOWLEDGE.parent / "guard-relaxation.json").read_bytes())
        for f in ONTOLOGY:
            h.update("\n".join(l for l in f.read_text().splitlines() if "coverageStart" not in l and "coverageEnd" not in l).encode())
        h.update((ROOT / "refusal-bench" / "guards" / "registry.json").read_bytes())
        _LFP = h.hexdigest()[:16]
    return _LFP


# ---- metric plans: the semantic layer's fixed SQL
_CAT = None
def catalogue():
    global _CAT
    if _CAT is None: _CAT = {m["id"]: m for m in json.load(open(SEMANTIC))}
    return _CAT

def run_metric(question, metric_id, settings=None):
    """Run one semantic-layer metric with its settings (semantic.py). Only an id in the catalogue is accepted; the SQL is the catalogue's."""
    import semantic as S
    cat = catalogue()
    if not isinstance(metric_id, str) or metric_id not in cat:
        return dict(decision="no_record", layers=["ontology"], failed_layer="ontology", message=PREFIX + f"'{metric_id}' is not a metric in the semantic layer.", trace=[])
    m = cat[metric_id]
    try:
        res = S.run(m, settings or {})
    except ValueError as e:
        return dict(decision="no_record", layers=["ontology"], failed_layer="ontology", message=PREFIX + str(e) + ".", trace=[])
    layer = m["layer"]
    return dict(decision="answer", layers=[layer], layer=layer, metric=metric_id, columns=res["columns"], rows=[list(r) for r in res["rows"]], row_count=len(res["rows"]),
                total_rows=len(res["rows"]), message=f"{m['name']}: {m['definition']}", covers=m["definition"], sql=res["sql"], caveat=m.get("caveats", ""), unit=m.get("unit", ""),
                setting_lines=S.setting_text(m, settings or {}) + res["notes"])


def _cell(v):
    return "" if v is None else (str(int(v)) if isinstance(v, float) and v.is_integer() else str(v))


def render_metric(r):
    """The reply for a metric, written from the metric and its settings only (never from the question's words)."""
    cols, rows = r["columns"], r["rows"]
    cols = [c if re.fullmatch(r"[a-z_0-9]+", c) else "value" for c in cols]
    body = "; ".join(f"{c} = {_cell(v)}" for c, v in zip(cols, rows[0])) if len(rows) == 1 else "\n".join("  " + " | ".join(_cell(v) for v in row) for row in rows)
    head = f"Answered from the semantic layer, metric {r['metric']} (its fixed definition).\n{r['message']}\n"
    sets = ("Settings: " + "; ".join(r["setting_lines"]) + ".\n") if r.get("setting_lines") else ""
    return head + sets + (body if len(rows) == 1 else f"{len(rows)} rows (columns: {', '.join(cols)}):\n{body}") + (f"\nUnit: {r['unit']}." if r["unit"] else "") + (f"\nCaveat: {r['caveat']}" if r["caveat"] else "")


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
_LEARNED = None
def learned_registry():
    """The knowledge layer's learned entries (learned.json), as normalised question -> entry: questions a check showed the records can
    answer in full or in part, with who decided. They live in the knowledge layer, so clearing the plan cache does not undo them."""
    global _LEARNED
    if _LEARNED is None: _LEARNED = {normalise(e["question"]): e for e in json.load(open(KNOWLEDGE.parent / "learned.json"))["entries"]}
    return _LEARNED


_READINGS = None
def reading_registry():
    """The knowledge layer's readings (readings.json) as normalised question -> entry: what the figures of an answered reply show, written once, with who decided."""
    global _READINGS
    if _READINGS is None: _READINGS = {normalise(e["question"]): e for e in json.load(open(KNOWLEDGE.parent / "readings.json"))["entries"]}
    return _READINGS


def apply_reading(question, e, reply):
    """The reply, then the extra figures the entry names, then its reading lines."""
    parts = [run_metric(question, x["metric"], x.get("settings")) for x in e.get("also_show", [])]
    text = reply + "".join("\nAlso: " + (render_metric(p) if p["decision"] == "answer" else p["message"]) for p in parts)
    return text + "".join("\nWhat the records show: " + line for line in e["reading"])


_NUM = None
def numbers_in(t):
    """The numbers in a text, as comparable strings: no thousands commas, no sign, no trailing zeros after a decimal point, no leading zeros (09 is 9)."""
    import re
    out = set()
    for n in re.findall(r"[-+]?\d[\d,]*(?:\.\d+)?", t):
        n = n.replace(",", "").lstrip("-+")
        n = n.rstrip("0").rstrip(".") if "." in n else n
        out.add(n.lstrip("0") or "0")
    return out


def reading_numbers_missing(question, e, reply):
    """Numbers in an entry's reading that its reply (with the extra figures) does not print and the question does not hold."""
    parts = [run_metric(question, x["metric"], x.get("settings")) for x in e.get("also_show", [])]
    shown = reply + "\n" + question + "".join("\n" + (render_metric(p) if p["decision"] == "answer" else p["message"]) for p in parts)
    have = numbers_in(shown)
    return sorted(n for line in e["reading"] for n in numbers_in(line) if n not in have)


def _old_reading_numbers_missing(question, e):
    """Numbers in an entry's reading that are not in the figures it shows (or in the question). A reading may not hold a number the records did not just print."""
    import re
    parts = [run_metric(question, x["metric"], x.get("settings")) for x in e["records_show"]]
    shown = "\n".join(render_metric(p) if p["decision"] == "answer" else p["message"] for p in parts) + "\n" + question
    num = lambda t: {n.replace(",", "").rstrip(".").lstrip("-+") for n in re.findall(r"[-+]?\d[\d,]*(?:\.\d+)?", t)}
    have = num(shown)
    return sorted(n for line in e.get("reading", []) for n in num(line) if n not in have and n.rstrip("0").rstrip(".") not in {h.rstrip("0").rstrip(".") for h in have})


def run_learned(question, e):
    """The reply for a learned entry: each metric it names, with the entry's fixed settings, then what the records do not hold, taken
    from the gap entry it points to. Nothing in the reply comes from the question's words."""
    parts = [run_metric(question, x["metric"], x.get("settings")) for x in e["records_show"]]
    ok = all(p["decision"] == "answer" for p in parts)
    text = "\n".join((f"Part {i + 1}: " if len(parts) > 1 else "") + (render_metric(p) if p["decision"] == "answer" else p["message"]) for i, p in enumerate(parts))
    for line in e.get("reading", []):    # a reading: what the figures above show, written once and checked (every number in it must be in the figures above or the question)
        text += "\nWhat the records show: " + line
    lim = e.get("records_do_not_show")
    if lim:
        g = gap_entry(lim["gap_n"]) if "gap_n" in lim else lim    # a gap on the list, or the entry's own text for what the records do not hold
        if g is None: ok = False; text += f"\nGap {lim['gap_n']} is not in the knowledge layer."
        else: text += "\nWhat the records do not hold: " + g["why_not"] + " To answer that, Store 014 would need: " + g["would_answer_it"] + "."
    return dict(decision="answer" if ok else "no_record", layers=sorted({p["layers"][0] for p in parts}), learned=e["id"], message=text), text


def gap_registry():
    """The knowledge layer's list of questions the records cannot answer, as normalised question -> gap number. A question on it is refused without asking a model."""
    global _GAPQ
    if _GAPQ is None: _GAPQ = {normalise(x["question"]): x["gap_n"] for x in json.load(open(KNOWLEDGE.parent / "gap-questions-in-benchmark.json"))}
    return _GAPQ


# ---- running any accepted plan
def run_plan_any(question, plan):
    """Run a stored plan the way the live path does: a metric id, a list of parts, a single plan, or a model's 'cannot'. Returns (result, reply_text)."""
    if not isinstance(plan, dict): r = dict(decision="no_record", layers=["schema"], failed_layer="schema", message=PREFIX + "no usable plan.", trace=[]); return r, P.render(question, r)
    if "metric" in plan:
        r = run_metric(question, plan["metric"], plan.get("settings")); return r, (render_metric(r) if r["decision"] == "answer" else r["message"])
    if "plans" in plan and plan["plans"] and all(isinstance(x, dict) and "metric" in x for x in plan["plans"]):
        parts = [run_metric(question, x["metric"], x.get("settings")) for x in plan["plans"]]
        text = "\n".join(f"Part {i + 1}: " + (render_metric(x) if x["decision"] == "answer" else x["message"]) for i, x in enumerate(parts))
        ok = all(x["decision"] == "answer" for x in parts)
        return dict(decision="answer" if ok else "no_record", layers=[x.get("layer") or "ontology" for x in parts], layer=parts[0].get("layer"), message=text, trace=[]), text
    if "gap" in plan:
        r = run_gap(question, plan["gap"]); return r, r["message"]
    if "cannot" in plan:
        r = dict(decision="no_record", layers=["knowledge"], failed_layer="knowledge", message=PREFIX + str(plan["cannot"]), trace=[]); return r, P.render(question, r)
    # the panel's rule: plans are run as checked; render() adds what is not recorded and the stand-ins used (knowledge layer as notes, not a veto)
    r = P.run_parts(question, plan["plans"]) if "plans" in plan else P.run_plan(question, plan)
    return r, P.render(question, r)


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
             reply_fingerprint=fingerprint(reply), data_fingerprint=data_fingerprint(), logic_fingerprint=logic_fingerprint())
    c["entries"][key_of(question)] = e; return e


def stored(question, cache=None):
    """The reply of the plan stored for this exact wording, or None. Same records and same logic: the reply must be the accepted one, or the
    plan is blocked. New records, same logic: the accepted steps run on the new records. Changed logic: not used until `refresh`."""
    c = cache if cache is not None else load(); k = key_of(question); e = c["entries"].get(k)
    if not e or e.get("logic_fingerprint") != logic_fingerprint():
        return None
    r, reply = run_plan_any(question, e["plan"])
    if e["data_fingerprint"] == data_fingerprint() and fingerprint(reply) != e["reply_fingerprint"]:
        return dict(reply=PREFIX + "this question's stored plan no longer gives its accepted answer on the same records, so it is not answered until it is accepted again.",
                    source="cache-mismatch", key=k, status="blocked", decision="no_record", layer=None)
    return dict(reply=reply, source="cache" if e["data_fingerprint"] == data_fingerprint() else "cache, new records", key=k, status=e["status"], decision=r["decision"], layer=e["layer"])


def answer(question, plan_fn=None, cache=None, save_new=True):
    """A question the knowledge layer learned from a check is answered from its entry; then the stored plan (no model). A question on
    the knowledge layer's gap list is refused. Else, when a planner is given, plan once,
    check, store, serve. deterministic_answer.py is the path with no planner at all."""
    c = cache if cache is not None else load(); k = key_of(question)
    why = scope_check(question)
    if why: return dict(reply=PREFIX + why, source="scope-check", key=k, status="checked", decision="no_record", layer="knowledge")
    e = learned_registry().get(normalise(question))
    if e is not None:    # the knowledge layer learned this one from a check: no plan, no model call
        r, reply = run_learned(question, e)
        return dict(reply=reply, source="knowledge-layer learned", key=k, status="checked", decision=r["decision"], layer="semantic")
    hit = stored(question, c)
    if hit: return hit
    n = gap_registry().get(normalise(question))
    if n is not None:    # on the knowledge layer's list: refuse outright, no model call
        new = put(c, question, {"gap": n}, status="checked", source="knowledge-layer gap list")
        if save_new and cache is None: save(c)
        r, reply = run_plan_any(question, {"gap": n})
        return dict(reply=reply, source="gap-list", key=k, status=new["status"], decision=r["decision"], layer=new["layer"])
    if plan_fn is None:
        return dict(reply=PREFIX + "no accepted plan for this question and no planner available.", source="none", key=k, status="none", decision="no_record", layer=None)
    plan = plan_fn(question)
    new = put(c, question, plan) if plan is not None else None
    if new is None: return dict(reply=PREFIX + "no usable plan was returned.", source="planned", key=k, status="none", decision="no_record", layer=None)
    if save_new and cache is None: save(c)
    r, reply = run_plan_any(question, plan)
    return dict(reply=reply, source="planned", key=k, status=new["status"], decision=r["decision"], layer=new["layer"])


def clear_unreviewed(c):
    """A clear that keeps what a person approved: every stored plan without a reviewer is removed; a plan with `reviewed_by` stays, with its accepted
    reply. Returns (kept, removed). Learned entries and the gap list are not plans and are never touched."""
    kept = {k: e for k, e in c["entries"].items() if e.get("reviewed_by")}
    removed = len(c["entries"]) - len(kept)
    c["entries"] = kept
    return len(kept), removed


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "seed":
        panel = json.load(open(ROOT / "refusal-bench/results/benchmark-v3-panel/panel-results.json")) if (ROOT / "refusal-bench/results/benchmark-v3-panel/panel-results.json").exists() else json.load(open("/tmp/moe/out/panel-results.json"))
        plans = {x: json.load(open(ROOT / f"refusal-bench/results/benchmark-v3-panel/plans-{x}.json")) for x in ("opus", "sonnet", "haiku")}
        c = {"entries": {}}; n = same = 0
        for p in panel:
            plan = plans[p["expert"]].get(p["id"]) if p.get("expert") else None
            if plan is None: continue
            e = put(c, p["question"], plan, status="checked", source=f"panel:{p['expert']}")
            if e: n += 1; same += (e["decision"] == p["decision"])
        save(c); print(n, "plans stored;", same, "give the same decision as the panel run")
    if cmd == "review":   # a person approves one stored plan: python3 plan_cache.py review "<question>" "<name>"   (only a person's approval may be recorded)
        c = load(); e = c["entries"].get(key_of(sys.argv[2])); name = sys.argv[3]
        if not e: print("no stored plan for that question"); sys.exit(1)
        e["reviewed_by"] = name; e["reviewed_on"] = __import__("datetime").date.today().isoformat(); save(c); print("recorded: reviewed by", name)
    if cmd == "clear":   # remove the plans nobody has reviewed; keep the reviewed ones
        c = load(); kept, removed = clear_unreviewed(c); save(c); print(kept, "reviewed plans kept;", removed, "unreviewed plans removed")
    if cmd == "refresh":   # after the logic changed, on the same records: keep a plan only if it gives exactly its accepted reply
        c = load(); kept = moved = 0; moved_ids = []
        for k, e in list(c["entries"].items()):
            r, reply = run_plan_any(e["question"], e["plan"])
            if fingerprint(reply) == e["reply_fingerprint"] and e["data_fingerprint"] == data_fingerprint(): e["logic_fingerprint"] = logic_fingerprint(); kept += 1
            else: moved += 1; moved_ids.append(k)
        save(c); print(kept, "plans re-stamped;", moved, "changed and left out until accepted again", moved_ids[:5])
    if cmd == "newrecords":   # the records changed, the logic did not: the accepted steps' replies on the new records become the ones to keep
        c = load(); n = 0
        for k, e in c["entries"].items():
            if e.get("logic_fingerprint") == logic_fingerprint() and e["data_fingerprint"] != data_fingerprint():
                r, reply = run_plan_any(e["question"], e["plan"]); e["reply_fingerprint"] = fingerprint(reply); e["data_fingerprint"] = data_fingerprint(); n += 1
        save(c); print(n, "plans re-stamped for the new records")
    if cmd == "check":
        c = load(); bad = []
        for k, e in c["entries"].items():
            r = stored(e["question"], c)
            if not r or r["source"] != "cache": bad.append((k, e["question"][:60], r["source"] if r else "not used"))
        print(len(c["entries"]), "cached plans;", "all give their accepted answer" if not bad else f"{len(bad)} do not: {bad[:5]}"); sys.exit(1 if bad else 0)
