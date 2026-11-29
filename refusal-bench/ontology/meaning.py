"""Read what a question means, not how it is worded: which metric of the semantic layer, which products, which dates, which values.
It uses only what is written down: each metric's names (metrics_def.TERMS), the ontology's products and the dates the records cover.
No model. Strict: every word of the question must be accounted for, or the question is not read here and goes to the next step.
Two wordings that read as the same metric with the same settings get the same reply, byte for byte, because the reply is written
from the metric and its settings, never from the question's words.

    import meaning;  meaning.read("What was the OTIF in June 2026?")  ->  dict(metric="otif_delivery", settings={...})  or  dict(why=...)
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import resolver as R
import semantic as S

MONTHS = R.MONTHS
MON = "|".join(MONTHS)
# glue words from the ontology, less the words that change what is asked (a ranking, an average, a split by day, a comparison)
CHANGES_MEANING = {"average", "mean", "highest", "lowest", "largest", "smallest", "biggest", "maximum", "minimum", "most", "least", "per", "each",
                   "every", "single", "different", "distinct", "unique", "between", "over", "than", "day", "line", "row", "record", "log", "logg", "or"}
COUNT_NOUNS = {"bag", "pack", "packet", "pouch", "unit", "item", "product"}     # the thing counted when a product is named
NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
# how a question gives a value a metric needs (a threshold, a rate): the setting's name -> patterns, first group is the number
VALUE_PATTERNS = {
    "days": [r"(\d+(?:\.\d+)?)[- ]?days?\b"],
    "seconds": [r"(\d+(?:\.\d+)?)[- ]?(?:seconds?|secs?)\b"],
    "min_attempts": [r"(\d+|" + "|".join(NUMBER_WORDS) + r") or more (?:payment )?attempts", r"at least (\d+|" + "|".join(NUMBER_WORDS) + r") (?:payment )?attempts"],
    "rate_pct": [r"(\d+(?:\.\d+)?)\s*%"],
    "cap": [r"cap(?:ped)?(?: at| of)? (?:₹|rs\.? ?|inr ?)?(\d[\d,]*(?:\.\d+)?)"],
    "above": [r"(?:above|over|more than) (?:₹|rs\.? ?|inr ?)?(\d[\d,]*(?:\.\d+)?)"],
}

_CAT = None


def catalogue():
    global _CAT
    if _CAT is None:
        import plan_cache as C
        _CAT = C.catalogue()
    return _CAT


def _num(s):
    s = s.replace(",", "")
    return float(NUMBER_WORDS[s]) if s in NUMBER_WORDS else float(s)


last = {mo: 31 if i in (0, 2, 4, 6, 7, 9, 11) else (30 if i != 1 else 28) for i, mo in enumerate(MONTHS)}


def read_window(q):
    """(from, to, words used) for the dates a question names, or None. Year 2026 unless another is named (the knowledge layer refuses those)."""
    d = lambda day, mon: "2026-%02d-%02d" % (MONTHS.index(mon) + 1, int(day))
    pats = [
        (rf"\b(?:from|between) (\d{{1,2}}) ({MON}) (?:to|and) (\d{{1,2}}) ({MON})(?: 2026)?\b", lambda g: (d(g[0], g[1]), d(g[2], g[3]))),
        (rf"\b(?:from|between) ({MON}) (\d{{1,2}}) (?:to|and) ({MON}) (\d{{1,2}})(?: 2026)?\b", lambda g: (d(g[1], g[0]), d(g[3], g[2]))),
        (rf"\b(?:in |for |during |over |across )?({MON}) and ({MON})(?: 2026)?\b", lambda g: (d(1, g[0]), d(last[g[1]], g[1]))),
        (rf"\bon (?:[a-z]+day )?(\d{{1,2}}) ({MON})(?: 2026)?\b", lambda g: (d(g[0], g[1]), d(g[0], g[1]))),
        (rf"\b(\d{{1,2}}) ({MON}) 2026\b", lambda g: (d(g[0], g[1]), d(g[0], g[1]))),
        (rf"\b(?:in |for |during |of |across |throughout )?(?:the month of )?({MON})(?: 2026)?\b", lambda g: (d(1, g[0]), d(last[g[0]], g[0]))),
    ]
    for pat, make in pats:
        mo = re.search(pat, q)
        if mo:
            return make(mo.groups()), set(re.findall(r"[a-z0-9]+", mo.group(0)))
    return None


def read(question):
    """dict(metric, settings) when the whole question is one metric and its settings; else dict(why=...)."""
    O = R.onto()
    hard, proxy = R.registry_layer(question)
    if hard:      # something the records do not hold: not read here. A stand-in is a note, not a veto (the metric's own caveat names it).
        return dict(why="the knowledge layer flags it: " + "; ".join(hard))
    q = re.sub(r"\s+", " ", question.strip())
    q = re.sub(r"\bstore 014('s)?\b", " ", q, flags=re.I)
    ql = q.lower().replace("’", "'")
    toks = [t for t in R.tokenize(q) if t != "014"]
    stoks = [R.stem(t) for t in toks]
    used = set()
    # 1. the metric: the longest name of a metric whose words are all in the question
    best, hits = 0, set()
    for mid, m in catalogue().items():
        for term in m.get("terms") or []:
            words = [R.stem(w) for w in R.tokenize(term)]
            if words and all(w in stoks for w in words):
                if len(words) > best:
                    best, hits = len(words), {(mid, term)}
                elif len(words) == best:
                    hits.add((mid, term))
    mids = sorted({h[0] for h in hits})
    if not mids:
        return dict(why="no metric of the semantic layer is named")
    if len(mids) > 1:
        return dict(why="the question could mean more than one metric: " + ", ".join(catalogue()[x]["name"] for x in mids))
    mid = mids[0]
    m = catalogue()[mid]
    decl = m.get("settings") or {}
    for _, term in hits:
        for w in R.tokenize(term):
            used |= {i for i, x in enumerate(stoks) if x == R.stem(w)}
    settings, notes = {}, []
    # 2. products: a full product name, or a word several products share (atta, milk) meaning all of them
    skus, fam = set(), {}
    for sku, cuesets, label in O.products:
        for cs in cuesets:
            if cs and R.has_cue(stoks, cs):
                skus.add((len(cs), sku, tuple(cs)))
            for w in cs:
                fam.setdefault(R.stem(w), set()).add(sku)
    if skus:
        top = max(s[0] for s in skus)
        chosen = sorted({s[1] for s in skus})
        for _, sku, cs in skus:
            for w in cs:
                used |= {i for i, x in enumerate(stoks) if x == R.stem(w)}
            used |= {i for i, x in enumerate(stoks) if x == O.packs.get(sku)}
    else:
        chosen = []
        for i, x in enumerate(stoks):
            if x in fam and len(fam[x]) > 1 and i not in used:
                chosen = sorted(set(chosen) | fam[x]); used.add(i)
    if chosen:
        if "product" not in decl:
            return dict(why=f"the metric '{m['name']}' is not split by product")
        settings["product"] = chosen
    # 3. dates
    w = read_window(ql)
    if w:
        (lo, hi), words = w
        used |= {i for i, t in enumerate(toks) if t in words and (t in MONTHS or re.fullmatch(r"\d+", t) or t in ("from", "to", "between", "and", "on"))}
        if "window" in decl:
            settings["window"] = [lo, hi]
        else:
            # a metric that cannot be cut to dates answers for all the dates its records cover. That answers the question only when the
            # dates asked hold all of those dates and reach into no month those records do not touch (else part of the period is missing)
            cov = S.coverage(m)
            if not cov:
                return dict(why=f"the metric '{m['name']}' reads records with no dates, so it cannot be cut to {lo} to {hi}")
            month_lo, month_hi = cov[0][:8] + "01", cov[1][:8] + "%02d" % last[MONTHS[int(cov[1][5:7]) - 1]]
            if not (lo <= cov[0] and hi >= cov[1] and lo >= month_lo and hi <= month_hi):
                return dict(why=f"the metric '{m['name']}' covers {cov[0]} to {cov[1]} and cannot be cut to {lo} to {hi}")
            notes.append(f"dates asked {lo} to {hi}; the records for this metric cover {cov[0]} to {cov[1]}")
    # 4. values the metric needs (a threshold, a rate)
    for name, kind in sorted(decl.items()):
        if kind != "number":
            continue
        for pat in VALUE_PATTERNS.get(name, []):
            mo = re.search(pat, ql)
            if mo:
                settings[name] = _num(mo.group(1))
                words = set(re.findall(r"[a-z0-9]+", mo.group(0).replace(",", "")))
                used |= {i for i, t in enumerate(toks) if t.replace(",", "") in words}
                break
        if name not in settings:
            return dict(why=f"the metric '{m['name']}' needs a value for {name.replace('_', ' ')}")
    # 5. every other word must be glue
    glue = (O.glue - CHANGES_MEANING) | (COUNT_NOUNS if "product" in decl else set())
    left = [toks[i] for i, x in enumerate(stoks) if i not in used and x not in glue and x != "2026"]
    if left:
        return dict(why="not defined for this metric: " + ", ".join(sorted(set(left))))
    return dict(metric=mid, settings=settings, notes=notes)
