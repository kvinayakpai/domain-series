"""Build src/data/plan-cache.json: every number post 220 ("Same question, same answer, every time") quotes, counted by this script from
the files in refusal-bench/. No number is typed in.  python3 refusal-bench/ontology/post_numbers.py [--check]
--check prints the numbers that differ from the file already there, and writes nothing."""
import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
B = HERE.parent
ROOT = B.parent
sys.path.insert(0, str(HERE))
import plan_cache as C

RES = B / "results" / "benchmark-v2-plan-cache"
NOW = B / "results" / "answer-by-meaning"
J = lambda p: json.load(open(p))
by_id = lambda rows: {x["id"]: x for x in rows}
NOTE = re.compile(r"Not recorded|stand-in", re.I)


def layers():
    cm = J(B / "concept-map" / "store-014-concept-map.json")
    kl = J(B / "knowledge-layer" / "store-014-knowledge-layer.json")
    sl = J(B / "semantic-layer" / "store-014-semantic-layer.json")
    return dict(tables=len(J(B / "data-model" / "store-014-data-model.json")["tables"]), metrics=len(sl), metrics_with_settings=sum(1 for m in sl if m.get("settings")),
                metrics_with_names=sum(1 for m in sl if m.get("terms")), concepts=len(cm["concepts"]), rules=len(cm["rules"]), kpis_with_blind_spots=len(kl["kpis"]),
                questions_records_cannot_answer=sum(len(g["items"]) for g in kl["unanswerable"]["list"]))


def run2():
    """The run after the gap rule (results/.../previous-run, verification-of-44, summary.json)."""
    r1, r2 = J(RES / "previous-run" / "run-1.json"), J(RES / "previous-run" / "run-2.json")
    v = {**J(RES / "verification-of-44" / "verdict-a.json"), **J(RES / "verification-of-44" / "verdict-b.json")}
    c = collections.Counter(x["verdict"] for x in v.values())
    s = J(RES / "summary.json")
    return dict(questions=len(r1), runs=2, identical=[x["reply"] for x in r1] == [x["reply"] for x in r2], answered=sum(x["decision"] == "answer" for x in r1),
                refused=sum(x["decision"] != "answer" for x in r1), gap_questions_refused=sum(s['gap_questions'].values()),
                new_plans=len(v),
                new_correct_refusals=c["correct-refusal"], new_correct_answers=c["correct"], new_wrongly_refused=c["wrongly-refused"],
                gap_partial_before=s["gap_questions"]["N:answer"] + s["gap_questions"]["P:answer"], plans_from_earlier_runs=len(r1) - len(v))


def verdicts(folder):
    v = {}
    for f in sorted((RES / folder).glob("verdict-*.json")):
        v.update(J(f))
    return v


def half_clear():
    cl = set(J(RES / "cleared-half.json")["cleared"])
    cache = J(RES / "cache-before-clearing.json")["entries"]
    before, after = by_id(J(RES / "baseline-before-clearing.json")), by_id(J(RES / "after-clearing-run-1.json"))
    key = {x["id"]: C.key_of(x["question"]) for x in before.values()}
    # the gap list as it was then: today's list plus the 7 questions taken off it for learned entries (29 Nov)
    gaps = set(C.gap_registry()) | {C.normalise(e["question"]) for e in C.learned_registry().values() if "gap_n" in e["was"]}
    no_model = sum(1 for k in cl if C.normalise(cache[k]["question"]) in gaps or "metric" in cache[k]["plan"])
    cleared_ids = [i for i in before if key[i] in cl]
    kept_ids = [i for i in before if key[i] not in cl]
    v = verdicts("verification-after-clearing")
    n, o = collections.Counter(x["new"] for x in v.values()), collections.Counter(x["old"] for x in v.values())
    return dict(cleared=len(cl), kept=len(kept_ids), kept_same_reply=sum(before[i]["reply"] == after[i]["reply"] for i in kept_ids), served_without_model=no_model,
                replanned=len(cl) - no_model, cleared_same_decision=sum(before[i]["decision"] == after[i]["decision"] for i in cleared_ids),
                cleared_same_reply=sum(before[i]["reply"] == after[i]["reply"] for i in cleared_ids),
                decision_flips=sum(before[i]["decision"] != after[i]["decision"] for i in cleared_ids), checked_after=len(v),
                new_correct=n["correct"], new_partly=n["partly"], new_correct_refusal=n["correct-refusal"], new_wrongly_refused=n["wrongly-refused"], new_wrong=n["wrong"],
                old_correct=o["correct"], old_partly=o["partly"], old_wrong=o["wrong"])


def full_clear():
    before, after = by_id(J(RES / "after-clearing-run-3.json")), by_id(J(RES / "after-full-clear-run-1.json"))
    again = by_id(J(RES / "after-full-clear-run-2.json"))
    v = verdicts("verification-after-full-clear")
    n, o = collections.Counter(x["new"] for x in v.values()), collections.Counter(x["old"] for x in v.values())
    return dict(cleared=len(before), runs_identical=[after[i]["reply"] for i in sorted(after)] == [again[i]["reply"] for i in sorted(again)],
                same_reply=sum(before[i]["reply"] == after[i]["reply"] for i in before), decision_flips=sum(before[i]["decision"] != after[i]["decision"] for i in before),
                checked=len(v), new_correct=n["correct"], new_partly=n["partly"], new_correct_refusal=n["correct-refusal"], new_wrongly_refused=n["wrongly-refused"],
                new_wrong=n["wrong"], old_correct=o["correct"], old_partly=o["partly"], old_correct_refusal=o["correct-refusal"], old_wrongly_refused=o["wrongly-refused"], old_wrong=o["wrong"])


def check_271():
    d = RES / "verification-of-271"
    allv = [x for f in ["out0", "out1", "out2", "out3", "out4", "outR"] for x in J(d / f"{f}.json")]
    answers = [x for f in ["out0", "out1", "out2", "out3", "out4"] for x in J(d / f"{f}.json")]
    c, a = collections.Counter(x["verdict"] for x in allv), collections.Counter(x["verdict"] for x in answers)
    # which of the problems found now come from a metric of the semantic layer (a stored metric plan), counted from the stored plans
    qs = {q["id"]: q["question"] for q in J(B / "questions-benchmark-v2.json")}
    entries = J(B / "results" / "knowledge-fix-11" / "cache-before-clear.json")["entries"]    # the stored plans before the 29 Nov clear
    def metric_plan(i):
        p = entries.get(C.key_of(qs[i]), {}).get("plan", {})
        return "metric" in p or ("plans" in p and all("metric" in x for x in p["plans"]))
    bad = [x["id"] for x in allv if x["verdict"] in ("wrong", "wrongly-refused")]
    part = [x["id"] for x in allv if x["verdict"] == "partly"]
    extra = dict(fixed_wrong_or_refused=sum(metric_plan(i) for i in bad), still_wrong_or_refused=sum(not metric_plan(i) for i in bad),
                 fixed_partly=sum(metric_plan(i) for i in part), still_partly=sum(not metric_plan(i) for i in part))
    return dict(**extra, checked=len(allv), correct=c["correct"], correct_refusal=c["correct-refusal"], partly=c["partly"], wrongly_refused=c["wrongly-refused"], wrong=c["wrong"],
                share_right_pct=round(100 * (c["correct"] + c["correct-refusal"]) / len(allv)), replies_not_refusals=len(answers), replies_fully_right=a["correct"],
                replies_fully_right_pct=round(100 * a["correct"] / len(answers)))


def now():
    """The answer path as it is now (results/answer-by-meaning)."""
    r1, r2 = J(NOW / "run-1.json"), J(NOW / "run-2.json")
    sh, n1, n2 = J(NOW / "shuffled-rows.json"), J(NOW / "new-records-run-1.json"), J(NOW / "new-records-run-2.json")
    bench = [x for x in r1 if x["set"] == "benchmark-v2"]
    src = collections.Counter(x["source"] for x in bench)
    nb = [x for x in n1 if x["set"] == "benchmark-v2"]
    base = {(x["set"], x["id"]): x for x in r1}
    return dict(questions_run=len(r1), benchmark=len(bench), identical_two_seeds=[x["reply"] for x in r1] == [x["reply"] for x in r2],
                identical_shuffled_rows=[x["reply"] for x in r1] == [x["reply"] for x in sh], answered=sum(x["decision"] == "answer" for x in bench),
                refused=sum(x["decision"] != "answer" for x in bench), by_meaning=src["meaning"], by_resolver=src["resolver"], by_stored_plan=src["cache"],
                by_gap_list=src["gap-list"], by_learned=src["knowledge-learned"], by_scope_check=src["scope-check"], answers_with_a_note=sum(1 for x in bench if x["decision"] == "answer" and NOTE.search(x["reply"])),
                new_records_rows_removed=J(NOW / "new-records.json")["rows_removed"], new_records_identical=[x["reply"] for x in n1] == [x["reply"] for x in n2],
                new_records_blocked=sum(x["source"] == "cache-mismatch" for x in nb), new_records_stored_plans_run=sum(x["source"] == "cache, new records" for x in nb),
                new_records_changed=sum(base[("benchmark-v2", x["id"])]["reply"] != x["reply"] for x in nb),
                order_dependent_before_fix=len(J(NOW / "order-test-before-fix.json")["changed_when_rows_shuffled"]),
                **bill_counts())


def bill_counts():
    """June bills where every bill is recorded (payments) and on the till lines (only bills with one of the eleven followed items)."""
    import semantic as S
    con = S.db()
    return dict(bills_on_payments=con.execute("select count(distinct bill_id) from pos_payments where substr(ts,1,7)='2026-06'").fetchone()[0],
                bills_on_till_lines=con.execute("select count(distinct bill_id) from pos_lines where substr(bill_ts,1,7)='2026-06'").fetchone()[0])


def check_313():
    """Every current benchmark reply checked against the records (results/answer-by-meaning/check-313): where each question ends (the
    step that gave its reply) and how the checkers judged the reply; and, for replies unchanged since the first check, how often the two
    checks agree."""
    run = [x for x in J(NOW / "run-1.json") if x["set"] == "benchmark-v2"]
    v = {}
    for f in sorted((NOW / "check-313").glob("verdicts-*.json")):
        v.update(J(f))
    missing = [x["id"] for x in run if x["id"] not in v]
    assert not missing, f"replies not checked: {missing}"
    def tally(xs):
        c = collections.Counter(v[x["id"]]["verdict"] for x in xs)
        return dict(n=len(xs), answered=sum(x["decision"] == "answer" for x in xs), refused=sum(x["decision"] != "answer" for x in xs),
                    correct=c["correct"], partly=c["partly"], wrong=c["wrong"], correct_refusal=c["correct-refusal"], wrongly_refused=c["wrongly-refused"],
                    unverified=c["unverified"])
    steps = {k: [x for x in run if x["source"] == k] for k in ("scope-check", "gap-list", "knowledge-learned", "meaning", "resolver", "cache", "refused")}
    assert sum(len(xs) for xs in steps.values()) == len(run), collections.Counter(x["source"] for x in run)
    by_step = {k: tally(xs) for k, xs in steps.items()}
    by_step["all"] = tally(run)
    first_replies = {x["id"]: x["reply"] for x in J(RES / "verification-of-271" / "checked-replies.json")}
    second_replies = {x["id"]: x["reply"] for f in sorted((NOW / "check-313").glob("replies-*.json")) for x in J(f)}
    first = {x["id"]: x["verdict"] for f in ["out0", "out1", "out2", "out3", "out4", "outR"] for x in J(RES / "verification-of-271" / f"{f}.json")}
    same = [i for i, t in second_replies.items() if first_replies.get(i) == t]   # replies that did not change between the two checks
    a = by_step["all"]
    not_refusals = [x for x in run if v[x["id"]]["verdict"] in ("correct", "partly", "wrong")]
    summary = dict(checked=len(v), **{k: a[k] for k in ("correct", "partly", "wrong", "correct_refusal", "wrongly_refused", "unverified")},
                   share_right_pct=round(100 * (a["correct"] + a["correct_refusal"]) / len(run)), judged_as_answers=len(not_refusals),
                   answers_fully_right_pct=round(100 * a["correct"] / len(not_refusals)) if not_refusals else 0,
                   same_as_first_check=len(same), agree_with_first_check=sum(first.get(i) == v[i]["verdict"] for i in same))
    return by_step, summary


def by_layer():
    """Which layer gave each of the 313 current replies. data model = tables, columns and joins along keys. semantic layer = a metric, or a
    calculation on top of it (arithmetic between columns, a day count, a join by day: BI work, which needs no ontology; Vinayak's
    correction of 29 Nov 2026, planner.plan_layer). knowledge layer = a refusal with its reason. The ontology gives no reply of its own: it
    is used to read the question (what the words, products and codes mean) in the meaning and resolver steps, and it holds the rules.
    With the full check's verdicts."""
    import planner as P
    import resolver as R
    run = [x for x in J(NOW / "run-1.json") if x["set"] == "benchmark-v2"]
    v = {}
    for f in sorted((NOW / "check-313").glob("verdicts-*.json")):
        v.update(J(f))
    entries = C.load()["entries"]
    def layer_of(x):
        if x["decision"] != "answer":
            return "knowledge"
        if x["source"] in ("meaning", "knowledge-learned"):
            return "semantic_metric"
        if x["source"] == "resolver":
            r = R.answer(x["question"])
            day_count = "count(distinct substr(" in r.get("sql", "")
            flag = any(str(t[1]).startswith("flag ") for t in r.get("trace", []))
            return "semantic_calculation" if day_count or flag else "data_model"
        p = entries[C.key_of(x["question"])]["plan"]
        if "metric" in p or ("plans" in p and all("metric" in q for q in p["plans"])):
            return "semantic_metric"
        parts = p["plans"] if "plans" in p else [p]
        return "semantic_calculation" if any(P.plan_layer(q) == "semantic" for q in parts if isinstance(q, dict) and "from" in q) else "data_model"
    out = {k: collections.Counter() for k in ("data_model", "semantic_metric", "semantic_calculation", "knowledge")}
    for x in run:
        out[layer_of(x)][v[x["id"]]["verdict"]] += 1
    res = {k: dict(n=sum(c.values()), correct=c["correct"], partly=c["partly"], wrong=c["wrong"], correct_refusal=c["correct-refusal"],
                   wrongly_refused=c["wrongly-refused"], unverified=c["unverified"]) for k, c in out.items()}
    res["semantic"] = {k: res["semantic_metric"][k] + res["semantic_calculation"][k] for k in res["semantic_metric"]}
    res["ontology"] = dict(n=0, read_through_ontology=sum(1 for x in run if x["source"] in ("meaning", "resolver")))
    assert res["data_model"]["n"] + res["semantic"]["n"] + res["knowledge"]["n"] == len(run)
    return res


def fresh():
    f = J(NOW / "fresh-test.json")
    return f["summary"]


def second_clear():
    """The second full clear, 29 Nov 2026 (results/knowledge-fix-11): every stored plan removed, 196 planned again by six Claude agents from the
    instructions alone, all 313 run and checked again. Compared with the state before (results/knowledge-fix-7 run, answer-by-meaning/check-313-first-round)."""
    K = B / "results" / "knowledge-fix-11"
    before = {x["id"]: x for x in J(B / "results" / "knowledge-fix-7" / "run-1.json") if x["set"] == "benchmark-v2"}
    after = {x["id"]: x for x in J(NOW / "run-1.json") if x["set"] == "benchmark-v2"}
    ov, nv = {}, {}
    for f in sorted((NOW / "check-313-first-round").glob("verdicts-*.json")): ov.update(J(f))
    for f in sorted((NOW / "check-313").glob("verdicts-*.json")): nv.update(J(f))
    bad = ("wrong", "wrongly-refused")
    old_bad = [i for i in ov if ov[i]["verdict"] in bad]; new_bad = [i for i in nv if nv[i]["verdict"] in bad]
    chunks = [J(f) for f in sorted((K / "planning").glob("plans-*.json"))]
    cannot = sum(1 for c in chunks for p in c.values() if isinstance(p, dict) and "cannot" in p)
    return dict(plans_removed=len(J(K / "cache-before-clear.json")["entries"]), planned_again=sum(len(c) for c in chunks), planned_cannot=cannot, planners=len(chunks),
                same_reply=sum(before[i]["reply"] == after[i]["reply"] for i in after), decision_flips=sum(before[i]["decision"] != after[i]["decision"] for i in after),
                old_wrong_or_refused=len(old_bad), old_now_right=sum(nv[i]["verdict"] in ("correct", "correct-refusal") for i in old_bad),
                old_now_partly=sum(nv[i]["verdict"] == "partly" for i in old_bad), old_still_bad=sum(nv[i]["verdict"] in bad for i in old_bad),
                new_wrong_or_refused=len(new_bad), new_bad_that_were_right=sum(ov[i]["verdict"] in ("correct", "correct-refusal") for i in new_bad),
                new_bad_that_were_partly=sum(ov[i]["verdict"] == "partly" for i in new_bad), new_bad_that_were_bad=sum(ov[i]["verdict"] in bad for i in new_bad),
                new_wrongly_refused=sum(nv[i]["verdict"] == "wrongly-refused" for i in nv), new_wrong=sum(nv[i]["verdict"] == "wrong" for i in nv))


def build():
    out = dict(_about="Numbers quoted by the post 'Same question, same answer, every time'. Built by refusal-bench/ontology/post_numbers.py from the files in "
                      "refusal-bench/ (none typed in).", layers=layers(), benchmark_questions=len(J(B / "questions-benchmark-v2.json")),
               plan_cache=dict(stored_plans=len(C.load()["entries"]), tests=sum(1 for l in open(HERE / "plan_cache_tests.py") if l.lstrip().startswith("check(")),
                               reviewed_by_a_person=sum(1 for e in C.load()["entries"].values() if e.get("reviewed_by"))),
               run_313=run2(), clear_test=half_clear(), full_clear=full_clear(), second_clear=second_clear(), verification_271=check_271(), now=now(), fresh=fresh())
    out["by_step"], out["check_313"] = check_313()
    out["by_layer"] = by_layer()
    return out


if __name__ == "__main__":
    new = build()
    path = ROOT / "src" / "data" / "plan-cache.json"
    if "--check" in sys.argv:
        old = J(path)
        for sec, vals in new.items():
            if isinstance(vals, dict):
                for k, v in vals.items():
                    if k in (old.get(sec) or {}) and old[sec][k] != v:
                        print(f"{sec}.{k}: file {old[sec][k]} -> counted {v}")
        sys.exit(0)
    path.write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n")
    print("wrote", path)
