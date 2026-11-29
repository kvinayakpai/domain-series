"""The fresh test: questions the system was not built on. An agent that had not seen the system reworded 50 benchmark questions (2 each)
and another wrote 40 new questions from the records' description alone. This runs them all through the no-model answer path.
    python3 fresh_test.py run      -> results/answer-by-meaning/fresh-replies.json, and the pairs and replies for checking
    python3 fresh_test.py summary  -> results/answer-by-meaning/fresh-test.json from the replies and the checkers' verdicts"""
import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent / "results" / "answer-by-meaning"
J = lambda p: json.load(open(p))


def run():
    import deterministic_answer as D
    rew, new = J(OUT / "fresh-rewordings-input.json"), J(OUT / "fresh-new-questions-input.json")
    pairs = []
    for x in rew:
        o = D.answer(x["original"])
        for j, q in enumerate(x["rewordings"]):
            r = D.answer(q)
            if o["reply"] == r["reply"]:
                kind = "same reply"
            elif o["decision"] != "answer" and r["decision"] != "answer":
                kind = "both refused"
            elif (o["decision"] == "answer") != (r["decision"] == "answer"):
                kind = "answered one way, refused the other"
            else:
                kind = "both answered, different text"
            pairs.append(dict(id=f'{x["id"]}-{j + 1}', original=x["original"], rewording=q, kind=kind, original_source=o["source"], rewording_source=r["source"],
                              original_reply=o["reply"], rewording_reply=r["reply"]))
    news = []
    for x in new:
        r = D.answer(x["question"])
        news.append(dict(id=x["id"], question=x["question"], decision=r["decision"], source=r["source"], reply=r["reply"]))
    json.dump(dict(pairs=pairs, new=news), open(OUT / "fresh-replies.json", "w"), indent=1, ensure_ascii=False)
    print(collections.Counter(p["kind"] for p in pairs)); print(collections.Counter((n["decision"], n["source"]) for n in news))


def summary():
    rep = J(OUT / "fresh-replies.json")
    pv = J(OUT / "fresh-verdicts-pairs.json")      # id -> {"verdict": "same answer" | "different numbers" | ..., "note"}
    nv = J(OUT / "fresh-verdicts-new.json")        # id -> {"verdict": "correct" | "partly" | "wrong" | "correct-refusal" | "wrongly-refused", "note"}
    pk = collections.Counter(p["kind"] for p in rep["pairs"])
    checked = collections.Counter(pv[p["id"]]["verdict"] for p in rep["pairs"] if p["id"] in pv)
    nk = collections.Counter(nv[n["id"]]["verdict"] for n in rep["new"] if n["id"] in nv)
    s = dict(rewordings=len(rep["pairs"]), originals=len({p["original"] for p in rep["pairs"]}), same_reply=pk["same reply"], both_refused=pk["both refused"],
             answered_one_way_refused_other=pk["answered one way, refused the other"], both_answered_different_text=pk["both answered, different text"],
             different_text_same_numbers=checked["same answer"], different_text_different_numbers=checked["different numbers"],
             different_text_other=sum(v for k, v in checked.items() if k not in ("same answer", "different numbers")),
             new_questions=len(rep["new"]), new_answered=sum(n["decision"] == "answer" for n in rep["new"]), new_refused=sum(n["decision"] != "answer" for n in rep["new"]),
             new_correct=nk["correct"], new_partly=nk["partly"], new_wrong=nk["wrong"], new_correct_refusal=nk["correct-refusal"], new_wrongly_refused=nk["wrongly-refused"])
    json.dump(dict(summary=s, pairs=rep["pairs"], new=rep["new"], verdicts_pairs=pv, verdicts_new=nv), open(OUT / "fresh-test.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    {"run": run, "summary": summary}[sys.argv[1]]()
