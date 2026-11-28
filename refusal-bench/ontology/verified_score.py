"""Verified accuracy per model from the verifiers' verdicts (against the records).
python3 verified_score.py   -> /tmp/moe/verify/verified-scorecard.json
Disputed questions and the sampled unanimous ones use the verifier's label for the model's answer group; the other unanimous questions are counted as correct (assumed)."""
import json, glob
from collections import Counter, defaultdict
V = "/tmp/moe/verify/"
qs = {q["id"]: q for q in json.load(open("../questions-step2-v1.json"))}
verdict, key = {}, {}
for k in range(1, 7):
    verdict.update(json.load(open(f"{V}verdicts-{k}.json"))); key.update(json.load(open(f"{V}key-{k}.json")))
assert set(verdict) == set(key), (len(verdict), len(key))
labels = defaultdict(dict)  # model -> id -> label
unan_sample = Counter(); bad = []
for qid, groups in key.items():
    v = verdict[qid]
    if len(groups) == 1: unan_sample[v.get("A", "?")] += 1
    for letter, g in groups.items():
        lab = v.get(letter)
        if lab is None: bad.append((qid, letter)); continue
        for name in g["names"]: labels[name][qid] = lab
models = ["panel", "opus", "sonnet", "haiku"]
card = {}
for m in models:
    c = Counter(); by_layer = defaultdict(Counter)
    for qid, q in qs.items():
        lab = labels[m].get(qid, "correct (assumed, all agreed)")
        c[lab] += 1; by_layer[q["layer"]][lab.split(" (")[0]] += 1
    good = c["correct"] + c["correct (assumed, all agreed)"] + c["correct-refusal"]
    card[m] = dict(verified_good=good, pct=round(100 * good / len(qs), 1), labels=dict(c), by_layer={k: dict(v) for k, v in by_layer.items()})
json.dump(dict(card=card, unanimous_sample=dict(unan_sample), missing=bad), open(V + "verified-scorecard.json", "w"), indent=1)
print("unanimous sample (24):", dict(unan_sample), "missing labels:", bad)
for m in models: print(m, card[m]["verified_good"], f"{card[m]['pct']}%", card[m]["labels"])
