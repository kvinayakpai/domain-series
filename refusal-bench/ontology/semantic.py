"""Run a metric of the semantic layer with settings. A metric's SQL holds only places for what a question may set:
  {product:<column>}   becomes  <column> in (:p0, :p1, ...)   or 1=1 when no product is set (all products)
  {window:<column>}    becomes  substr(<column>,1,10) between :w_from and :w_to   (the dates asked, cut to the dates the records cover)
  :<name>              a value the question must give (a threshold, a rate); there is no default
Code writes these pieces and binds the values; nothing from a question is ever pasted into SQL. A metric that declares no setting
runs on everything the records hold, and a setting it does not declare is refused.

    import semantic as S;  S.run("units_per_day", {"product": ["ATTA-WW-5KG"], "window": ["2026-05-01", "2026-06-30"]})
"""
import json
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import planner as P
import resolver as R

DATA_MODEL = HERE.parent / "data-model" / "store-014-data-model.json"
_SHORT = None
_VIEWS = set()


def short_names():
    """short table name (pos_lines) -> file stem (pos-lines-may-june), from the data model."""
    global _SHORT
    if _SHORT is None:
        _SHORT = {t["short"]: stem for stem, t in json.load(open(DATA_MODEL))["tables"].items()}
    return _SHORT


def db():
    con = P.planner_db()
    if id(con) not in _VIEWS:
        for short, stem in short_names().items():
            con.execute(f'create view if not exists "{short}" as select * from "{stem}"')
        _VIEWS.add(id(con))
    return con


def coverage(metric):
    """(first, last) date the metric's dated sources cover, from the ontology: the overlap of its dated tables."""
    O = R.onto()
    spans = [(O.tables[short_names()[s]]["start"], O.tables[short_names()[s]]["end"]) for s in metric["sources"]
             if O.tables[short_names()[s]]["start"] and O.tables[short_names()[s]]["date"]]
    if not spans:
        return None
    return max(a for a, _ in spans), min(b for _, b in spans)


def window_table(metric):
    """The table whose date column the window filters: the source the {window:...} column belongs to (its first dated source)."""
    O = R.onto()
    for s in metric["sources"]:
        T = O.tables[short_names()[s]]
        if T["date"] and metric["settings"].get("window", "").split(".")[-1] == T["date"]:
            return T
    for s in metric["sources"]:   # a time column of a dated source other than its main date (for example arrival, not dispatch)
        T = O.tables[short_names()[s]]
        col = metric["settings"].get("window", "").split(".")[-1]
        if T["date"] and T["start"] and T["cols"].get(col, {}).get("kind") == "time":
            return T
    return None


def bind(metric, settings):
    """(sql, params, notes) or raises ValueError with the reason a setting cannot be used."""
    decl = metric.get("settings") or {}
    settings = dict(settings or {})
    extra = sorted(set(settings) - set(decl))
    if extra:
        raise ValueError(f"the metric '{metric['id']}' cannot be set by {', '.join(extra)}")
    sql, params, notes = metric["sql"], {}, []
    skus = sorted(settings.get("product") or [])
    def prod(mo):
        if not skus:
            return "1=1"
        return f"{mo.group(1)} in ({', '.join(':p%d' % i for i in range(len(skus)))})"
    sql = re.sub(r"\{product:([^}]+)\}", prod, sql)
    for i, s in enumerate(skus):
        params[f"p{i}"] = s
    excl = sorted(settings.get("exclude_dates") or [])
    if excl and "exclude_dates" not in decl:
        raise ValueError(f"the metric '{metric['id']}' cannot be set by exclude_dates")
    if "exclude_dates" in decl:     # days to leave out: {exclude:<column>} becomes  substr(<column>,1,10) not in (:x0, ...)  or 1=1 when none is named
        for i, d in enumerate(excl):
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d)):
                raise ValueError(f"exclude_dates takes dates written yyyy-mm-dd, not '{d}'")
            params[f"x{i}"] = str(d)
        sql = re.sub(r"\{exclude:([^}]+)\}", lambda mo: f"substr({mo.group(1)},1,10) not in ({', '.join(':x%d' % i for i in range(len(excl)))})" if excl else "1=1", sql)
        if excl:
            notes.append("days left out: " + ", ".join(excl))
    if "window" in decl:
        T = window_table(metric)
        cov = (T["start"], T["end"])
        asked = settings.get("window")
        lo, hi = (asked[0], asked[1]) if asked else cov
        lo, hi = max(lo, cov[0]), min(hi, cov[1])
        if lo > hi:
            raise ValueError(f"the {T['label']} records cover {cov[0]} to {cov[1]}, not {asked[0]} to {asked[1]}")
        if asked and (lo, hi) != (asked[0], asked[1]):
            notes.append(f"the {T['label']} records cover {cov[0]} to {cov[1]}, so the dates used are {lo} to {hi}")
        if not asked:
            notes.append(f"no dates named: all the {T['label']} records hold, {lo} to {hi}")
        sql = re.sub(r"\{window:([^}]+)\}", lambda mo: f"substr({mo.group(1)},1,10) between :w_from and :w_to", sql)
        params["w_from"], params["w_to"] = lo, hi
    for name, kind in sorted(decl.items()):
        if kind == "number":
            if settings.get(name) is None:
                raise ValueError(f"the metric '{metric['id']}' needs a value for {name.replace('_', ' ')}, and the question gives none")
            params[name] = float(settings[name])
    if re.search(r"\{(product|window):", sql):
        raise ValueError(f"the metric '{metric['id']}' has a place that was not filled")
    return sql, params, notes


def run(metric, settings=None):
    """dict(columns, rows, notes, settings) for one metric with its settings. Columns starting with _ only order rows and are dropped."""
    sql, params, notes = bind(metric, settings)
    cur = db().execute(sql, params)
    rows = cur.fetchall()
    cols = [c[0] for c in cur.description]
    if metric.get("agg") == "median":
        v = [r[0] for r in rows if r[0] is not None]
        cols, rows = ["median", "max", "n"], [[round(statistics.median(v), 2), round(max(v), 2), len(v)]] if v else [[None, None, 0]]
    keep = [i for i, c in enumerate(cols) if not c.startswith("_")]
    return dict(columns=[cols[i] for i in keep], rows=[[r[i] for i in keep] for r in rows], notes=notes, sql=sql, params=params)


def setting_text(metric, settings):
    """The settings in words, the same for every wording of the same question."""
    O = R.onto()
    names = {sku: label for sku, _, label in O.products}
    out = []
    if (metric.get("settings") or {}).get("product") is not None:
        skus = sorted((settings or {}).get("product") or [])
        out.append("products: " + (", ".join(names.get(s, s) for s in skus) if skus else "all products"))
    for name, kind in sorted((metric.get("settings") or {}).items()):
        if kind == "number":
            out.append(f"{name.replace('_', ' ')}: {format((settings or {}).get(name), 'g')}")
    return out
