"""The answer path with no model at answer time. The same question gives the same reply, byte for byte; and two wordings that read as the
same metric and settings, or the same record query, get the same reply too, because those replies are written from the meaning only.
Order (the first that applies wins; each step is code reading written-down knowledge):
  1 scope check     a store the records are not about -> refuse
  2 gap list        the knowledge layer's questions the records cannot answer -> refuse, with the layer's reason
  2b learned       the knowledge layer's entries learned from checks (learned.json) -> what the records show, and what they do not hold
  3 meaning         meaning.py: the question is one metric of the semantic layer with its settings (products, dates, values) -> run it
  4 resolver        resolver.py: the question is one record kind with filters and dates, matched to the ontology -> code writes the SQL
  5 stored plan     a plan accepted earlier for this exact wording (plan_cache.stored); other wordings of it do not reach it
  6 otherwise       a polite refusal that says what was missing (fail closed)
No step calls a model. A model may draft plans offline; a plan is served only after code checks it and it is stored.
    python3 deterministic_answer.py "question"
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import meaning
import plan_cache as C
import resolver as R

PREFIX = C.PREFIX
R_PREFIX = "I can't answer this from Store 014's records: "


def render_resolved(r):
    """The resolver's reply, from what it matched (subject, filters, dates) and the SQL it wrote: never from the question's words."""
    how = "; ".join(f"{layer}: {label}" for layer, label, *_ in r.get("trace", []) if label)
    return (f"Answered from the resolver's definitions (no model). Value: {r['value']}.\nHow it was found: {how}.\n"
            f"SQL: {r['sql']} with {tuple(r['params'])}." + (f"\nNote: {r['message']}" if r.get("message") else ""))


def refusal_text(why):
    why = why or "no accepted plan and no definition for the words of this question."
    for p in (PREFIX, R_PREFIX):
        if why.startswith(p):
            why = why[len(p):]
    return PREFIX + why


def _answer(question, cache=None):
    c = cache if cache is not None else C.load()
    k = C.key_of(question)
    why = C.scope_check(question)
    if why:
        return dict(reply=PREFIX + why, source="scope-check", key=k, decision="no_record")
    n = C.gap_registry().get(C.normalise(question))
    if n is not None:
        r, reply = C.run_plan_any(question, {"gap": n})
        return dict(reply=reply, source="gap-list", key=k, decision="no_record")
    e = C.learned_registry().get(C.normalise(question))
    if e is not None:
        r, reply = C.run_learned(question, e)
        return dict(reply=reply, source="knowledge-learned", key=k, decision=r["decision"], learned=e["id"])
    mr = meaning.read(question)
    if "metric" in mr:
        r = C.run_metric(question, mr["metric"], mr["settings"])
        if r["decision"] == "answer":
            r["setting_lines"] = r["setting_lines"] + mr.get("notes", [])
            return dict(reply=C.render_metric(r), source="meaning", key=k, decision="answer", meaning=mr)
        return dict(reply=refusal_text(r["message"]), source="meaning", key=k, decision="no_record", meaning=mr)
    rr = R.answer(question)
    if rr and rr["decision"] == "answer":
        return dict(reply=render_resolved(rr), source="resolver", key=k, decision="answer")
    hit = C.stored(question, c)
    if hit:
        return dict(reply=hit["reply"], source=hit["source"], key=k, decision=hit["decision"])
    best = mr["why"] if mr.get("why", "").startswith("the question could mean more than one metric") else (rr or {}).get("message")
    return dict(reply=refusal_text(best), source="refused", key=k, decision="no_record")


def answer(question, cache=None):
    """The answer path, then the knowledge layer's reading for the question if it has one (readings.json): extra figures it names, and what
    the figures show. A reading is added only to a reply that answered, never to a refusal, and may hold no number the reply does not print."""
    res = _answer(question, cache)
    e = C.reading_registry().get(C.normalise(question))
    if e is not None and res["decision"] == "answer":
        res["reply"], res["reading"] = C.apply_reading(question, e, res["reply"]), e["id"]
    return res


if __name__ == "__main__":
    print(answer(" ".join(sys.argv[1:]))["reply"])
