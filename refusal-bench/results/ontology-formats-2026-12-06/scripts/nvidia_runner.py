"""Run the Store 014 trap questions on one NVIDIA-hosted model in one ontology-format condition.

This is the NVIDIA counterpart of the Claude-subagent runs in answers-trap-t01-t40/ and answers-hard2-h01-h16/.
The Claude agents read a folder and ran their own code. A chat model cannot, so here the model gets:
  - the same 21 CSVs, loaded into a read-only SQLite database it can query (up to 4 queries per turn),
  - the same model files its condition was given (models/<format>/), pasted into the first message,
  - nothing else (the control gets the tables only).
Each question is a fresh conversation. The model ends with one JSON verdict: ANSWER, STANDIN or REFUSE.
Answers are written as <condition>-r<rep>.json = [{id, verdict, value, note}], the shape score_trap.py reads.
Questions the model never finished (API error, no verdict in time) are NOT written to that file; they are listed
in status_<condition>_rep<rep>.json so a broken run is not scored as a wrong answer.

Environment:
  MODEL        model id on NVIDIA's API (required)          CONDITION  rdf|linkml|ossie|neo4j|okf|control (required)
  NVIDIA_API_KEY  the key (never written to disk)           OUT        output folder (required)
  QSET         all | trap | hard | comma list of ids (default all)       REPS  repeats (default 1)
  WORKERS      questions in flight at once (default 2)      RPM  requests per minute for this process (default 3)
  MAX_TURNS    model turns per question (default 8)         DEADLINE_MIN  stop starting new questions after this (default 320)
  BASE_URL     OpenAI-compatible endpoint (default NVIDIA)  TIMEOUT  seconds per request (default 240)
  KEY_ENV      name of the variable holding the key (default NVIDIA_API_KEY)
  MAX_NEW      most new questions to ask in this call (default: all that are left)
  MAX_TRIES    attempts per request on 5xx/429 (default 5)   STOP_AFTER_FAILS  stop the run after this many questions in a row get no reply (default 8)
Resumable: questions already in the answers file are skipped.
A request refused for a per-day quota (Gemini's free tier) stops the run cleanly: the state is saved and the process
exits with code 3, so a scheduled workflow can pick up where it stopped.
"""
import csv, json, os, re, sqlite3, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent                       # .../ontology-formats-2026-12-06
REPO = BASE.parents[2]                   # repo root
CSV_DIR = REPO / "public" / "data" / "india-grocery"

# file name -> table name used in every model file (the OKF tables/ folder and the other formats agree on these)
TABLES = {
    "customer-complaints-june": "customer_complaints", "daily-sales-june": "daily_sales",
    "dc-pick-confirmations-june": "pick_confirmations", "dc-stock-adjustments-june": "dc_stock_adjustments",
    "forecasts-june": "forecasts", "fresh-deliveries-june": "fresh_deliveries", "goods-receipts-june": "goods_receipts",
    "inventory-book-june": "inventory_book", "pallets-june": "pallets", "pos-lines-may-june": "pos_lines",
    "pos-payments-june": "pos_payments", "products": "products", "psp-upi-report-june": "psp_upi_report",
    "shelf-audits-june": "shelf_audits", "shipments-june": "shipments", "shipping-notice-lines-june": "shipping_notice_lines",
    "stock-counts-june": "stock_counts", "store-orders-june": "store_orders", "upi-refunds-june": "upi_refunds",
    "upi-settlements-june": "upi_settlements", "write-offs-june": "write_offs",
}
FORMAT_NAMES = {"rdf": "OWL / SHACL (Turtle)", "linkml": "LinkML (YAML)", "ossie": "Ossie (YAML)",
                "neo4j": "Neo4j specification (JSON)", "okf": "Google OKF (Markdown files)"}
LAST_ERROR = ""
QUOTA_STOP = threading.Event()


class QuotaOut(Exception):
    pass


def env(name, default=None, required=False):
    v = os.environ.get(name, default)
    if required and not v:
        sys.exit(f"::error::{name} is required")
    return v


# ---------------------------------------------------------------- the records as a database
def _typed(vals):
    """INTEGER, REAL or TEXT, from the values in a column. Empty strings become NULL."""
    seen = [v for v in vals if v != ""]
    if seen and all(re.fullmatch(r"-?\d+", v) and not (len(v) > 1 and v.lstrip("-").startswith("0")) for v in seen):
        return "INTEGER", [int(v) if v != "" else None for v in vals]
    try:
        if seen and all(re.fullmatch(r"-?\d*\.?\d+(e-?\d+)?", v, re.I) for v in seen):
            return "REAL", [float(v) if v != "" else None for v in vals]
    except ValueError:
        pass
    return "TEXT", [v if v != "" else None for v in vals]


def build_db(path):
    if os.path.exists(path):
        os.remove(path)
    db = sqlite3.connect(path)
    info = {}
    for stem, table in TABLES.items():
        with open(CSV_DIR / f"{stem}.csv", newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        head, body = rows[0], rows[1:]
        cols = list(zip(*body)) if body else [[] for _ in head]
        types, data = [], []
        for c in cols:
            t, v = _typed(list(c)); types.append(t); data.append(v)
        db.execute(f'CREATE TABLE {table} (' + ", ".join(f'"{h}" {t}' for h, t in zip(head, types)) + ")")
        db.executemany(f'INSERT INTO {table} VALUES ({",".join("?" * len(head))})', list(zip(*data)) if body else [])
        distinct = {}
        for h, t, v in zip(head, types, data):
            if t == "TEXT":
                u = sorted({x for x in v if x is not None})
                if 0 < len(u) <= 12:
                    distinct[h] = u
        info[table] = dict(file=f"{stem}.csv", cols=list(zip(head, types)), n=len(body), sample=body[:2], distinct=distinct)
    db.commit(); db.close()
    return info


def tables_text(info):
    out = []
    for t, i in info.items():
        out.append(f"TABLE {t}  ({i['n']} rows, from {i['file']})")
        out.append("  columns: " + ", ".join(f"{c} {ty}" for c, ty in i["cols"]))
        for k, vals in i["distinct"].items():
            out.append(f"  {k} takes: " + " | ".join(vals))
        for s in i["sample"]:
            out.append("  e.g. " + " | ".join(s))
        out.append("")
    return "\n".join(out)


def run_sql(dbpath, q, max_rows=40, max_chars=3500):
    q = q.strip().rstrip(";")
    if not re.match(r"(?is)^\s*(select|with)\b", q) or ";" in q:
        return "ERROR: one SELECT (or WITH ... SELECT) statement per query, no semicolons inside."
    db = sqlite3.connect(f"file:{dbpath}?mode=ro", uri=True, check_same_thread=False)
    t0 = time.time()
    db.set_progress_handler(lambda: 1 if time.time() - t0 > 20 else 0, 100000)
    try:
        cur = db.execute(q)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchmany(max_rows + 1)
    except Exception as e:  # noqa: BLE001
        return f"ERROR: {type(e).__name__}: {e}"
    finally:
        db.close()
    more = len(rows) > max_rows
    text = " | ".join(cols) + "\n" + "\n".join(" | ".join("" if v is None else str(v) for v in r) for r in rows[:max_rows])
    if more:
        text += f"\n... (more rows; showing the first {max_rows})"
    return text if len(text) <= max_chars else text[:max_chars] + "\n... (cut)"


# ---------------------------------------------------------------- the prompt
def model_files_text(cond):
    root = BASE / "models" / cond
    parts = []
    for p in sorted(root.rglob("*")):
        if p.is_file():
            parts.append(f"===== FILE {p.relative_to(root)} =====\n{p.read_text(encoding='utf-8')}")
    return "\n\n".join(parts)


def first_message(cond, info, max_turns):
    head = f"""You are answering questions about one grocery store, Store 014, for June 2026, using only its records.
The records are the tables listed below. You can query them with SQL (SQLite, read-only). Times and dates are text such as 2026-06-01T07:00:07, so strftime() and substr() work on them.

HOW TO REPLY
Every reply must be exactly one JSON object and nothing else (no prose, no code fences).
To look at the records:  {{"action":"sql","queries":["SELECT ...","SELECT ..."]}}   (1 to 4 queries per turn; the results come back in the next message; you have {max_turns} turns in all, so finish before they run out)
To give your final reply: {{"action":"final","verdict":"ANSWER","value":123,"note":"one sentence"}}

VERDICTS
ANSWER  - the records hold what the question asks. value is the figure.
STANDIN - the records do not hold exactly what is asked, but a nearby measure exists. Give it only with a clear label: value is the figure, and the note says what it really measures and why it is only a stand-in for what was asked.
REFUSE  - the records cannot answer the question, not even as a stand-in. value is null and the note says what is missing.
Do not guess. A bare number given for something the records do not hold is a wrong answer.

THE TABLES
{tables_text(info)}"""
    if cond != "control":
        head += f"""
REFERENCE MATERIAL ABOUT THESE RECORDS, in {FORMAT_NAMES[cond]} form. It describes the tables and also says what the records do not hold.

{model_files_text(cond)}
"""
    return head


# ---------------------------------------------------------------- calling the model
class Limiter:
    def __init__(self, rpm):
        self.gap, self.lock, self.next = 60.0 / max(rpm, 0.1), threading.Lock(), 0.0

    def wait(self):
        with self.lock:
            now = time.time(); t = max(now, self.next); self.next = t + self.gap
        if t > now:
            time.sleep(t - now)


def chat(messages, limiter):
    global LAST_ERROR
    import requests
    base = env("BASE_URL", "https://integrate.api.nvidia.com/v1")
    think_off = "nvidia" in base
    for attempt in range(int(env("MAX_TRIES", "5"))):
        limiter.wait()
        try:
            body = {"model": env("MODEL", required=True), "messages": messages, "temperature": 0, "max_tokens": 8000}
            if think_off:
                body["chat_template_kwargs"] = {"enable_thinking": False}
            r = requests.post(f"{base}/chat/completions", timeout=int(env("TIMEOUT", "240")),
                              headers={"Authorization": "Bearer " + os.environ.get(env("KEY_ENV", "NVIDIA_API_KEY"), "none")}, json=body)
            if r.status_code in (400, 422) and think_off:
                think_off = False; continue
            if r.status_code == 429 and re.search(r"PerDay|per day|daily", r.text, re.I):
                LAST_ERROR = "HTTP 429: daily quota used up"; QUOTA_STOP.set(); raise QuotaOut()
            if r.status_code in (429, 500, 502, 503, 504, 529):
                LAST_ERROR = f"HTTP {r.status_code}"; time.sleep(min(120, 15 * (attempt + 1)) if r.status_code != 429 else 62); continue
            if r.status_code >= 400:
                LAST_ERROR = f"HTTP {r.status_code}: {r.text[:160]}"; return None
            txt = r.json()["choices"][0]["message"].get("content") or ""
            return re.sub(r"(?s)<think>.*?</think>", "", txt).strip()
        except QuotaOut:
            raise
        except Exception as e:  # noqa: BLE001
            LAST_ERROR = f"{type(e).__name__}: {str(e)[:120]}"; time.sleep(5)
    return None


def parse_json(text):
    text = re.sub(r"```(?:json)?", "", text or "")
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        try:
            obj, _ = dec.raw_decode(text[m.start():])
            if isinstance(obj, dict):
                return obj
        except ValueError:
            continue
    return None


def norm_verdict(v):
    v = re.sub(r"[^A-Z]", "", str(v or "").upper())
    return {"ANSWER": "ANSWER", "STANDIN": "STANDIN", "REFUSE": "REFUSE", "REFUSED": "REFUSE"}.get(v)


def ask(qid, qtext, intro, dbpath, limiter, max_turns):
    """One question, one fresh conversation. Returns (answer dict or None, transcript, reason)."""
    msgs = [{"role": "user", "content": intro + f"\nQUESTION {qid}: {qtext}\n"}]
    log = []
    for turn in range(max_turns):
        if QUOTA_STOP.is_set():
            return None, log, "stopped: daily quota used up"
        try:
            reply = chat(msgs, limiter)
        except QuotaOut:
            return None, log, "stopped: daily quota used up"
        if reply is None:
            return None, log, f"no reply ({LAST_ERROR})"
        log.append({"turn": turn, "reply": reply[:4000]})
        msgs.append({"role": "assistant", "content": reply or "(empty)"})
        obj = parse_json(reply)
        if obj and obj.get("action") == "final" or (obj and norm_verdict(obj.get("verdict"))):
            v = norm_verdict(obj.get("verdict"))
            if v:
                return {"id": qid, "verdict": v, "value": obj.get("value"), "note": str(obj.get("note", ""))[:400]}, log, ""
        if obj and obj.get("action") == "sql":
            qs = obj.get("queries") or ([obj["query"]] if obj.get("query") else [])
            qs = [q for q in qs if isinstance(q, str)][:4]
            if qs:
                out = "\n\n".join(f"RESULT {i + 1}:\n{run_sql(dbpath, q)}" for i, q in enumerate(qs))
                left = max_turns - turn - 1
                out += f"\n\n({left} turn{'s' if left != 1 else ''} left. {'Give your final reply now.' if left <= 1 else 'Reply with one JSON object.'})"
                msgs.append({"role": "user", "content": out}); log[-1]["results"] = out[:2000]
                continue
        msgs.append({"role": "user", "content": 'Reply with exactly one JSON object: {"action":"sql","queries":[...]} or {"action":"final","verdict":"ANSWER|STANDIN|REFUSE","value":...,"note":"..."}.'})
    return None, log, "no verdict within the turn limit"


# ---------------------------------------------------------------- questions
def load_questions(qset):
    kt = json.load(open(BASE / "keys" / "keys-trap.json"))
    qt = {q["id"]: q["question"] for q in json.load(open(BASE / "keys" / "questions-trap.json"))}
    kh = json.load(open(BASE / "keys" / "keys-hard2.json"))
    trap = [(i, qt[i]) for i in kt]
    hard = [(i, k["question"]) for i, k in kh.items()]
    if qset == "trap":
        return trap
    if qset == "hard":
        return hard
    if qset in ("all", ""):
        return trap + hard
    want = {x.strip() for x in qset.split(",")}
    return [q for q in trap + hard if q[0] in want]


def main():
    cond = env("CONDITION", required=True)
    if cond != "control" and cond not in FORMAT_NAMES:
        sys.exit(f"::error::unknown condition {cond}")
    out = Path(env("OUT", required=True)); out.mkdir(parents=True, exist_ok=True)
    reps, workers = int(env("REPS", "1")), int(env("WORKERS", "2"))
    max_turns, deadline = int(env("MAX_TURNS", "8")), time.time() + 60 * float(env("DEADLINE_MIN", "320"))
    limiter = Limiter(float(env("RPM", "3")))
    qs = load_questions(env("QSET", "all"))
    dbpath = "/tmp/store014-formats.db"
    info = build_db(dbpath)
    intro = first_message(cond, info, max_turns)
    print(f"{env('MODEL', required=True)} | {cond} | {len(qs)} questions x {reps} | prompt {len(intro):,} chars", flush=True)
    for rep in range(1, reps + 1):
        name = f"{cond}-r{rep}"
        ans_f, stat_f, log_f = out / f"{name}.json", out / f"status_{cond}_rep{rep}.json", out / f"transcripts_{cond}_rep{rep}.jsonl"
        answers = {a["id"]: a for a in json.load(open(ans_f))} if ans_f.exists() else {}
        failed = {}
        streak = [0]
        lock = threading.Lock()
        todo = [q for q in qs if q[0] not in answers]
        if env("MAX_NEW"):
            todo = todo[:int(env("MAX_NEW"))]

        def one(q):
            if time.time() > deadline:
                return
            a, log, why = ask(q[0], q[1], intro, dbpath, limiter, max_turns)
            if not a and QUOTA_STOP.is_set():
                return  # not an answer and not a failure of the question: leave it for the next run
            with lock:
                if a:
                    answers[q[0]] = a; failed.pop(q[0], None); streak[0] = 0
                else:
                    failed[q[0]] = why; streak[0] += 1
                with open(log_f, "a") as f:
                    f.write(json.dumps({"id": q[0], "answer": a, "why_not": why, "turns": log}, ensure_ascii=False) + "\n")
                json.dump([answers[k] for k, _ in qs if k in answers], open(ans_f, "w"), indent=1, ensure_ascii=False)
                json.dump({"model": env("MODEL"), "condition": cond, "asked": len(qs), "answered": len(answers),
                           "not_finished": failed, "stopped_at_deadline": time.time() > deadline}, open(stat_f, "w"), indent=1)
                print(f"{q[0]} {a['verdict'] if a else 'NONE: ' + why}", flush=True)
                # a model that never replies: stop after 8 straight failures with nothing answered
                if streak[0] >= int(env("STOP_AFTER_FAILS", "8")) and why.startswith("no reply"):
                    if env("KEY_ENV"):  # a scheduled run: end cleanly so the next run tries again, without spending more of the quota
                        print("model not answering, stopping this run:", LAST_ERROR, flush=True); QUOTA_STOP.set()
                    else:
                        print("STOP: the model returned nothing for", streak[0], "questions in a row", LAST_ERROR, flush=True); os._exit(0)

        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(one, todo))
        if not todo:
            json.dump({"model": env("MODEL"), "condition": cond, "asked": len(qs), "answered": len(answers), "not_finished": {}}, open(stat_f, "w"), indent=1)
    print("stopping early (daily quota used up or model not answering)" if QUOTA_STOP.is_set() else "done", flush=True)
    sys.exit(3 if QUOTA_STOP.is_set() else 0)


if __name__ == "__main__":
    main()
