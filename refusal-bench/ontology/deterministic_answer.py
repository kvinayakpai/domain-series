"""The answer path with no model at answer time: same question, same answer, byte for byte.
Order (first that applies wins; each step is code reading written-down knowledge):
  1 scope check      a store the records are not about
  2 gap list         the knowledge layer's questions the records cannot answer -> refuse, with the layer's reason
  3 metric pin       a person-approved whole-June metric -> its fixed SQL
  4 accepted plan    a plan code checked and a person/verifier accepted, frozen against the normalised question
  5 resolver         resolver.py: matches the words to the ontology and writes the SQL itself, or refuses
  6 otherwise        a polite refusal: no accepted plan and no definition for these words (fail closed)
No step calls a model. A model may help write plans offline (plan_cache.put); a plan is served only after code accepts it.
    python3 deterministic_answer.py "question"
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import plan_cache as C
import resolver as R
PREFIX = C.PREFIX

def render_resolved(r):
    tr = "; ".join(f"{a}: {b}" for a, b, *_ in r.get("trace", []) if b)
    return f"Answered from the resolver's definitions (no model). Value: {r['value']}.\nHow it was found: {tr}.\nSQL: {r['sql']} with {tuple(r['params'])}."

def answer(question, cache=None):
    res = C.answer(question, plan_fn=None, cache=cache, save_new=False)
    if res["source"] in ("cache", "cache-mismatch", "scope-check", "gap-list", "metric-pin"): return res
    r = R.answer(question)
    if r and r["decision"] == "answer":
        return dict(reply=render_resolved(r), source="resolver", key=res["key"], status="checked", decision="answer", layer="schema/ontology")
    why = (r or {}).get("message") or "no accepted plan and no definition for the words of this question."
    return dict(reply=PREFIX + (why[len("Sorry, I'm not in a position to answer this from Store 014's records: "):] if why.startswith(PREFIX) else why), source="refused", key=res["key"], status="checked", decision="no_record", layer=None)

if __name__ == "__main__":
    print(answer(" ".join(sys.argv[1:]))["reply"])
