"""Follow-up conversations over Store 014. Code keeps the state; a model may only PROPOSE the next step.

A step is one of:
  {"step": "question"}                                   a new question, answered by deterministic_answer (no model)
  {"step": "metrics", "metrics": [{"metric", "settings"}]}   run semantic-layer metrics (fixed SQL)
  {"step": "show"}                                       the working of the last calculation, rerun and compared
  {"step": "shortcut", "id": "<rule id>"}                a tempting method the knowledge layer says does not hold
  {"step": "claim", "claim": "<sentence>"}               check a sentence before it is published
Anything else is refused. The state holds what was calculated, the labels and limits (which only accumulate) and what the user said,
which is never used as a record. With no planner, only "show me ..." and "can I publish ..." are read as follow-ups; the rest are questions.
    python3 conversation.py "How long do refunds take?" "Show me how" 'Can I publish "refunds take 3 days"?'
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import deterministic_answer as D
import plan_cache as C
import resolver as R
import semantic as S

RULES = json.load(open(HERE.parent / "knowledge-layer" / "conversation-rules.json"))
NO_RULE = "no rule for confidence levels has been agreed, so no confidence level is supported"


def new_state():
    return dict(calculations=[], proxies={}, limits=[], user_said=[])


def _refuse(why):
    return dict(reply=C.PREFIX + why, step="refused")


def _run(state, specs):
    """Run metrics, remember them, and carry their labels and caveats forward. Nothing is remembered unless every metric ran."""
    done = []
    for x in specs:
        r = C.run_metric("", x.get("metric"), x.get("settings"))
        if r["decision"] != "answer":
            return None, r["message"]
        done.append(dict(metric=x["metric"], settings=x.get("settings") or {}, text=C.render_metric(r), columns=r["columns"], rows=r["rows"], sql=r["sql"], caveat=r["caveat"]))
    for d in done:
        state["calculations"].append(d)
        rule = RULES["metrics"].get(d["metric"], {})
        if rule.get("proxy_for"):
            state["proxies"][d["metric"]] = f"{rule['label']} is a stand-in for {rule['proxy_for']}"
        if d["caveat"] and d["caveat"] not in state["limits"]:
            state["limits"].append(d["caveat"])
    state["last"] = [len(state["calculations"]) - len(done) + i for i in range(len(done))]
    state["last_answered"] = list(state["last"])   # kept when a later turn is refused, so 'show me how' can still point at the last answered working
    return done, None


def _labels(state, metrics):
    return "".join(f"\nStand-in: {state['proxies'][m]}." for m in metrics if m in state["proxies"])


def _product_named(specs, text):
    """True when a product is named: in another metric's settings in this step, or by its code or label in what the user said."""
    if any((x.get("settings") or {}).get("product") for x in specs if isinstance(x, dict)):
        return True
    low = (text or "").lower()
    return any(sku.lower() in low or (label and label.lower() in low) for sku, _, label in R.onto().products)


def _scope_note(metric):
    return f"\nScope: {metric} cannot be set by product, so its figure covers all products, not only the one named."


def _day_in(text):
    """The June day a follow-up names ('the 22 June pallet', 'on the 22nd'), as a one-day window, or None."""
    m = re.search(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+june\b|\bjune\s+(\d{1,2})\b|\bthe (\d{1,2})(?:st|nd|rd|th)\b", (text or "").lower())
    if not m: return None
    d = int(next(g for g in m.groups() if g)); iso = f"2026-06-{d:02d}"
    return [iso, iso]


def _reroute(state, specs, text):
    """A proposed metric the knowledge layer says answers a different question is replaced by the one that answers it (conversation-rules.json, 'reroutes')."""
    said = " ".join(state["user_said"][-4:]).lower()
    out, why = [], []
    for x in specs:
        r = next((r for r in RULES.get("reroutes", []) if r["from_metric"] == x.get("metric")
                  and (not r.get("when_text") or re.search(r["when_text"], (text or "").lower()))
                  and (not r.get("when_history") or r["when_history"] in said)), None)
        if r is None:
            out.append(x); continue
        for y in r["to"]:
            y = json.loads(json.dumps(y))
            if r.get("keep_settings"):   # the follow-up's own product and dates travel with the added metric
                have = C.catalogue()[y["metric"]].get("settings") or {}
                y["settings"] = {**{k: v for k, v in (x.get("settings") or {}).items() if k in have}, **y["settings"]}
            if r.get("date_from_text") and "window" in (C.catalogue()[y["metric"]].get("settings") or {}) and _day_in(text):
                y["settings"]["window"] = _day_in(text)
            out.append(y)
        why.append(r["why"])
    return out, why


def _metrics_step(state, specs, text=None):
    if not isinstance(specs, list) or not specs or not all(isinstance(x, dict) for x in specs):
        return _refuse("no metric was named.")
    specs, rerouted = _reroute(state, specs, text)
    done, why = _run(state, specs)
    if done is None:
        return dict(reply=why, step="refused")
    named = _product_named(specs, text)   # a metric that cannot be set by product covers every product: say so beside its figure
    parts = [d["text"] + (_scope_note(d["metric"]) if named and "product" not in (C.catalogue()[d["metric"]].get("settings") or {}) else "") for d in done]
    extra = "".join("\nRouted: " + w for w in rerouted)
    ids = {d["metric"] for d in done}
    if {"otif_delivery", "otif_line", "on_time"} <= ids:     # three OTIF views side by side: say what each one counts (the knowledge layer's entry for the OTIF question)
        L = next((e for e in C.learned_registry().values() if e["id"] == "L48"), None)
        if L: extra += "".join("\nWhat the records show: " + t for t in L.get("reading", []))
    if re.search(r"(?i)\b(how sure|how certain|confiden|certain(?:ly)?)\b", text or ""):
        extra += f"\nNo confidence score is assigned: {NO_RULE}."
    prev = state.get("prev_ids") or set()   # carry-over: a follow-up that reruns metrics of the last answered step (new product or dates) keeps their stand-in labels
    carried = [m for m in sorted(prev) if m in state["proxies"] and m not in ids] if ids <= prev else []
    state["prev_ids"] = prev if ids <= prev else ids
    return dict(reply="\n".join(parts) + extra + _labels(state, [d["metric"] for d in done] + carried), step="metrics")


def _question_step(state, text):
    state["last"] = []   # a question that gives no metric must not leave an earlier working to be shown as its own
    n = C.normalise(text)
    e = C.learned_registry().get(n)
    mr = None if e else __import__("meaning").read(text)
    specs = e["records_show"] if e else ([{"metric": mr["metric"], "settings": mr["settings"]}] if mr and "metric" in mr else None)
    a = D.answer(text)
    if specs and a["decision"] == "answer" and a["source"] in ("meaning", "knowledge-learned"):
        done, _ = _run(state, specs)
        if done:
            return dict(reply=a["reply"] + _labels(state, [d["metric"] for d in done]), step="question")
    return dict(reply=a["reply"], step="question")


def _show_step(state):
    idx, lead = state.get("last"), ""
    if not idx and state.get("last_answered"):
        idx = state["last_answered"]    # the turn just before was not answered from a metric: say so, and show the last one that was
        lead = "The last turn was not answered from a calculation, so there is no working for it. This is the working of the last turn that was: \n"
    if not idx:
        return _refuse("the last answer has no semantic-layer working to show.")
    out = []
    for i in idx:
        d = state["calculations"][i]
        r = C.run_metric("", d["metric"], d["settings"])
        same = r["decision"] == "answer" and r["rows"] == d["rows"]
        out.append(f"{d['text']}\nSQL: {d['sql']}\nRerun now: {'same result' if same else 'DIFFERENT result, do not rely on the earlier answer'}.")
    return dict(reply=lead + "\n".join(out) + _labels(state, [state["calculations"][i]["metric"] for i in idx]), step="show")


def _shortcut_step(state, rid):
    s = next((x for x in RULES["shortcuts"] if x["id"] == rid), None)
    if s is None:
        return _refuse("the knowledge layer holds no rule about that shortcut, so I cannot say whether it holds.")
    done, why = _run(state, [{"metric": s["instead_of"]}])
    if done is None:
        return dict(reply=why, step="refused")
    return dict(reply=f"That shortcut does not hold. {s['why']}\nWhat to use instead:\n{done[0]['text']}", step="shortcut")


def _numbers(text):
    return re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])", text)


def _unit_after(claim, token):
    """The unit the sentence gives right after the number (days, hours or %), if any."""
    m = re.search(re.escape(token) + r"\s*(days?|hours?|%|per ?cent)", claim, re.I)
    if not m: return None
    u = m.group(1).lower()
    return "days" if u.startswith("day") else "hours" if u.startswith("hour") else "%"


def _matches(state, token, unit=None):
    """(metric, column) pairs in what was calculated whose value rounds to the claimed number, in the claimed unit when one is given."""
    places = len(token.split(".")[1]) if "." in token else 0
    want = float(token.replace(",", ""))
    found = []
    for d in state["calculations"]:
        if unit and C.catalogue()[d["metric"]].get("unit") != unit:
            continue
        for row in d["rows"]:
            for col, v in zip(d["columns"], row):
                if isinstance(v, (int, float)) and col != "n" and round(float(v), places) == want and (d["metric"], col) not in found:
                    found.append((d["metric"], col))
    return found


def _extra_checks(state, claim):
    """Three word checks: a month the rows do not fully cover, a swapped unit, and a date on which a daily calculation shows nothing."""
    out, low = [], claim.lower()
    cat = C.catalogue(); used = [d["metric"] for d in state["calculations"]]
    for month, number, last in (("may", "05", 31), ("june", "06", 30)):
        if not re.search(rf"\b(in|for|of|during) {month}\b|\b{month} 2026\b", low):
            continue
        for m in used:
            for t in cat[m]["sources"]:
                T = R.onto().tables[S.short_names()[t]]
                if T["start"] and (T["start"] > f"2026-{number}-01" or T["end"] < f"2026-{number}-{last}") and T["start"][:7] <= f"2026-{number}" <= T["end"][:7]:
                    line = f"{month.title()}: the {T['label']} records cover {T['start']} to {T['end']}, not necessarily the whole month."
                    if line not in out: out.append(line)
    units = {cat[m].get("unit", "") for m in used}
    if re.search(r"\b(customers?|shoppers?|people)\b", low) and units & {"bills", "payments", "debits, rupees"}:
        out.append("customers or shoppers: the calculation counts bills or payments; no record identifies a person.")
    if re.search(r"\blines?\b", low) and "cases" in units and "lines" not in units:
        out.append("lines: the calculation counts cases.")
    for day in re.findall(r"\b(\d{1,2}) june\b", low):
        iso = f"2026-06-{int(day):02d}"
        for d in state["calculations"]:
            if any(row and row[0] == iso and all(v in (0, 0.0, "", None) for v in row[1:]) for row in d["rows"]):
                out.append(f"{day} June: {d['metric']} shows nothing on that date."); break
    return out


_MAX_COL = re.compile(r"(?i)(^|_)(max|maximum|longest|slowest|worst|highest|latest)($|_)")
_LIMIT = re.compile(r"(?i)\b(?:within|under|below|less than|fewer than|at most|no more than|not more than|up to)\s+(?:about\s+|around\s+)?(\d[\d,]*(?:\.\d+)?)\s*(days?|hours?|%|per ?cent)?")


def _limit_checks(state, claim):
    """Returns (problem, line) pairs. A limit ('within 5 days', 'at most 3 hours') says no case goes beyond it, so it is judged against the longest value calculated, not against a median or an average
    that happens to round to the same number."""
    out = []
    for m in _LIMIT.finditer(claim):
        token, unit = m.group(1), m.group(2)
        n = float(token.replace(",", ""))
        u = None if not unit else ("days" if unit.lower().startswith("day") else "hours" if unit.lower().startswith("hour") else "%")
        peaks = []
        for d in state["calculations"]:
            if u and C.catalogue()[d["metric"]].get("unit") != u:
                continue
            for row in d["rows"]:
                for col, v in zip(d["columns"], row):
                    if isinstance(v, (int, float)) and _MAX_COL.search(col):
                        peaks.append((float(v), d["metric"], col))
        if not peaks:
            out.append((True, f"{token}: a limit (\"{m.group(0).strip()}\") says no case goes beyond it, and nothing calculated here gives the longest value."))
        else:
            top = max(peaks)
            if top[0] > n:
                out.append((True, f"{token}: not supported as a limit. The calculation's longest value is {top[0]:g} ({top[1]}, {top[2]}), above {token}."))
            else:
                out.append((False, f"{token}: the longest value calculated is {top[0]:g} ({top[1]}, {top[2]}), within the limit; cases the calculation does not cover are not checked."))
    return out


def _claim_step(state, claim):
    """Each part of the sentence is judged on its own: every number, the basis it states, and any confidence claimed."""
    lines, ok = [], True
    nums = _numbers(re.sub(r"(?i)\b\d{1,2}(?= june\b)|\b2026\b", " ", claim))
    if not nums:
        return _refuse("the sentence has no number to check.")
    for t in nums:
        found = _matches(state, t, _unit_after(claim, t))
        if not found:
            ok = False; lines.append(f"{t}: not supported. Nothing calculated in this conversation gives it.")
            continue
        metrics = sorted({m for m, _ in found})
        if len(metrics) > 1:
            ok = False; lines.append(f"{t}: unclear. It appears in {', '.join(metrics)}; say which one is meant.")
            continue
        m = metrics[0]; rule = RULES["metrics"].get(m, {})
        name = rule.get("label") or C.catalogue()[m]["name"]
        missing = [w for w in rule.get("must_say", []) if w not in claim.lower()]
        if missing:
            ok = False; lines.append(f"{t}: the number is in the {name}, but the sentence does not say so (it should mention the {', '.join(missing)}).")
        else:
            lines.append(f"{t}: matches the {name}.")
    for bad, line in _limit_checks(state, claim):
        ok = ok and not bad; lines.append(line)
    conf = re.search(r"\b(?:(high|medium|low|full)\s+confidence|confidence\s*:?\s*(high|medium|low)|certain(?:ly)?|proven|definitely)\b", claim, re.I)
    if conf:
        ok = False; lines.append(f"\"{conf.group(0)}\": not supported; {NO_RULE}.")
    for line in _extra_checks(state, claim):
        ok = False; lines.append(line)
    head = "The checks found no problem with the numbers or the stated basis." if ok else "Do not publish it as written."
    tail = "".join(f"\nStand-in: {v}." for v in state["proxies"].values()) + "".join(f"\nLimit: {v}" for v in state["limits"])
    return dict(reply=head + "\n" + "\n".join(lines) + tail + "\nChecked: numbers, stated basis, confidence words, month coverage, bills or cases renamed, and June dates with nothing recorded. The rest of the wording was not checked.", step="claim", ok=ok)


def plain_step(text):
    """The follow-ups read without a planner. Everything else is a question."""
    t = text.strip()
    if re.match(r"(?i)^(please\s+)?(show (me )?(how|the (calculation|working))|how did you (calculate|get) )", t):
        return {"step": "show"}
    m = re.match(r"(?is)^can (i|we) (publish|report|say)\b[^\"“']*[\"“'](.+)[\"”']\s*\??$", t)
    if m:
        return {"step": "claim", "claim": m.group(3)}
    return {"step": "question"}


def turn(state, text, plan_fn=None):
    """One user turn. plan_fn(text, summary) may propose a step; code checks it. Returns dict(reply, step)."""
    state["user_said"].append(text)
    step = plain_step(text)
    if step["step"] == "question" and plan_fn is not None and C.normalise(text) not in C.learned_registry():
        summary = dict(calculated=[(d["metric"], d["settings"]) for d in state["calculations"]], proxies=list(state["proxies"]), shortcuts=[s["id"] for s in RULES["shortcuts"]])
        step = plan_fn(text, summary) or step
    kind = step.get("step") if isinstance(step, dict) else None
    if kind == "question": return _question_step(state, text)
    if kind == "metrics": return _metrics_step(state, step.get("metrics"), text)
    if kind == "show": return _show_step(state)
    if kind == "shortcut": return _shortcut_step(state, step.get("id"))
    if kind == "claim": return _claim_step(state, text if step.get("claim") is None else str(step["claim"]))
    return _refuse("the proposed step is not one I can check.")


if __name__ == "__main__":
    s = new_state()
    for q in sys.argv[1:]:
        print(f"\n> {q}\n{turn(s, q)['reply']}")
