"""Cross-table agreement check, derived from the data itself (no per-question rules).
For a plan that counts distinct values of an id column inside a date window, count the same id in every table that has that column,
over the same window. If the tables disagree, say so with each count, so a reader is never handed one table's number as if it were the only one."""
import csv, re
from pathlib import Path
DATA = Path(__file__).resolve().parents[2] / "public" / "data" / "india-grocery"
_DATE = re.compile(r"^\d{4}-\d\d-\d\d")
_cache = {}

def _table(name):
    if name not in _cache:
        with open(DATA / f"{name}.csv", newline="") as f: _cache[name] = list(csv.DictReader(f))
    return _cache[name]

def _targets(plan):
    """(column, low, high) for each count-distinct select with a between window in a single plan."""
    out = []
    for s in plan.get("select", []):
        e = s.get("expr", {})
        if e.get("agg") != "count_distinct": continue
        col = e.get("arg", {}).get("col", "")
        win = next(((w["low"], w["high"]) for w in plan.get("where", []) if w.get("op") == "between" and "low" in w), None)
        name = col.split(".", 1)[-1]
        if "." in col and win and (name.endswith("_id") or name == "rrn"): out.append((name, win[0], win[1], col.split(".", 1)[0]))
    return out

def note(plan):
    plans = plan["plans"] if "plans" in plan else [plan]
    lines = []
    for p in plans:
        if not isinstance(p, dict): continue
        for col, lo, hi, own in _targets(p):
            counts = {}
            for f in sorted(DATA.glob("*.csv")):
                rows = _table(f.stem)
                if not rows or col not in rows[0]: continue
                dcol = next((c for c, v in rows[0].items() if _DATE.match(v or "")), None)
                if not dcol: continue
                vals = {r[col] for r in rows if lo <= (r[dcol] or "")[:10] <= hi}
                if vals: counts[f.stem] = len(vals)
            top = max(counts.values(), default=0)
            counts = {t: n for t, n in counts.items() if n >= 0.25 * top}   # only tables that cover a substantial share are competing readings
            if own in counts and len(set(counts.values())) > 1:
                lines.append(f"Check across records: the distinct {col} between {lo} and {hi} is not the same in every table that holds it: " + "; ".join(f"{t} {n}" for t, n in sorted(counts.items())) + ". The answer above reads only the table named in its plan.")
    return "\n".join(lines)
