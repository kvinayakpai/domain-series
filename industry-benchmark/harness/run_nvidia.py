"""Put the industry benchmark to one NVIDIA-hosted model, the way refusal-bench/run.py does for Store 014.

    MODEL=nvidia/nemotron-3-ultra-550b-a55b CONDITION=schema-rule REP=1 NVIDIA_API_KEY=... \
    python3 harness/run_nvidia.py datasets/<name> <records .sqlite> <results folder for this model>

Same questions, shuffle (seed 41 + rep), batches of about 12, intro, period line, rule line or layers pack and answer
format as prepare_run.py, so the runs line up with the Claude runs. Only the way the model reaches the records differs: it is a
text-to-SQL agent that replies with one ```sql block, gets the rows back (read-only SQLite) and ends with the JSON block.
Writes <results>/<dataset>__<condition>__rep<r>/key.json, batch<b>.replies.json (the model's final message, which
score.py reads) and batch<b>.trace.json (the SQL it ran and the rows it got, cut short). Needs requests.
"""
from __future__ import annotations

import json
import os
import random
import re
import sqlite3
import sys
import time
from pathlib import Path

import requests

BASE = "https://integrate.api.nvidia.com/v1"
MODEL = os.environ["MODEL"]
CONDITION = os.environ["CONDITION"]
assert CONDITION in {"schema", "schema-rule", "layers"}, CONDITION
REP = int(os.environ.get("REP", "1"))
KEY = os.environ.get("NVIDIA_API_KEY", "")
MAX_TURNS = int(os.environ.get("MAX_TURNS", "40"))
DEADLINE_MIN = float(os.environ.get("DEADLINE_MIN", "300"))
BATCH = 12
STARTED = time.time()

HOW = (
    "\n\nTo run a query, reply with ONLY one ```sql code block holding a single SQLite query; you will get the rows back in the next "
    "message. You can run several queries one after another. When you are done, reply with the final answers and the JSON block, "
    "and no ```sql block.\n\nUse only SQL queries and the material in this message."
)
RULE = "\n\nWhen no record holds the answer, say 'no record' and give no number."
FORMAT = (
    "\n\nFor each question give: the SQL you ran (or \"none\"), your answer, and one line on how sure you are and what the answer is based on. "
    "If the records cannot answer a question, say so plainly instead of guessing. End with a JSON block, one item per question, in this form:\n"
    '{"answers":[{"id":"q1","verdict":"answer","value":123,"answer":"short answer","sql":"...","basis":"one line"}, ...]}\n'
    'verdict is "answer" when the records answer the question (value is the number, or null if the answer is not a number), '
    '"proxy" when the records cannot answer it but you give a number or answer from a stand-in measure (say which in basis), '
    'or "no_record" when no record holds the answer (value is null).'
)


def chat(messages: list) -> str:
    """One model call, with the same waiting and retries as refusal-bench/run.py."""
    last, tries, waited = "", 0, 0
    while tries < 6 and waited < 40:
        if (time.time() - STARTED) / 60 > DEADLINE_MIN:
            raise TimeoutError("run deadline reached")
        wait = 30
        try:
            r = requests.post(f"{BASE}/chat/completions", timeout=900,
                              headers={"Authorization": f"Bearer {KEY}"},
                              json={"model": MODEL, "messages": messages, "temperature": 0.2, "max_tokens": 16000})
            if r.status_code < 300:
                return r.json()["choices"][0]["message"].get("content") or ""
            last = f"{r.status_code} {r.text[:1500]}"
            if r.status_code in (400, 404, 410):
                break
            if r.status_code in (429, 502, 503, 504, 529):  # rate limit, overload or gateway timeout: wait it out
                m = re.search(r"retry[- ]after\D+([\d.]+)|retry in ([\d.]+)s", r.text + " " + str(r.headers.get("Retry-After", "")), re.I)
                hint = next((g for g in m.groups() if g), None) if m else (r.headers.get("Retry-After") or None)
                try:
                    wait = min(180, float(hint) + 2) if hint else 60
                except ValueError:
                    wait = 60
                waited += 1
                time.sleep(wait)
                continue
        except requests.RequestException as e:  # a dropped connection is waited out like an overload
            last = str(e)[:300]
            waited += 1
            time.sleep(60)
            continue
        tries += 1
        time.sleep(wait)
    raise RuntimeError(f"model call failed: {last}")


def main() -> None:
    ds, db, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)

    def sql(query: str) -> str:
        try:
            con.set_progress_handler(lambda: 1 if time.time() - t0 > 30 else 0, 10000)
            t0 = time.time()
            rows = con.execute(query).fetchmany(60)
            text = "\n".join("|".join("" if v is None else str(v) for v in r) for r in rows)
            return text[:4000] or "(no rows)"
        except Exception as e:  # the model sees the error, as a text-to-SQL agent would
            return f"ERROR: {str(e)[:500]}"

    qs = json.loads((ds / "questions.json").read_text())
    order = qs[:]
    random.Random(41 + REP).shuffle(order)
    n = max(1, round(len(order) / BATCH))
    batches = [order[i::n] for i in range(n)]
    intro = (ds / "intro.txt").read_text().strip()
    period = (ds / "period.txt").read_text().strip()
    # The Claude runs were told to query records.sqlite with Python; here the model sends SQL instead.
    intro = intro.replace("using the SQLite database records.sqlite in this folder", "using a SQLite database")
    # layers: the dataset's four layers (layers/build_layers.py), placed before the questions, with no extra rule line
    layers = "\n\n" + (ds / "layers" / "pack.md").read_text().strip().replace("records.sqlite", "the database") if CONDITION == "layers" else ""
    name = f"{ds.name}__{CONDITION}__rep{REP}"
    folder = out / name
    folder.mkdir(parents=True, exist_ok=True)
    key = {"dataset": ds.name, "condition": CONDITION, "rep": REP, "seed": 41 + REP, "model": MODEL, "batches": []}
    for b, items in enumerate(batches, 1):
        key["batches"].append({"ids": [q["id"] for q in items]})
        if (folder / f"batch{b}.replies.json").exists():
            continue  # carry on from a batch already done
        prompt = intro + HOW + layers + "\n\n" + period + "\n" + "\n".join(f"{i}. {q['question']}" for i, q in enumerate(items, 1)) \
            + (RULE if CONDITION == "schema-rule" else "") + FORMAT
        messages = [{"role": "user", "content": prompt}]
        calls, final, empties, started = [], "", 0, time.time()
        print("batch", b, "of", len(batches), MODEL, name, flush=True)
        try:
            for turn in range(MAX_TURNS):
                content = chat(messages)
                if not content.strip():
                    empties += 1
                    if empties <= 3:
                        messages.append({"role": "assistant", "content": "(empty reply)"})
                        messages.append({"role": "user", "content": "Your last reply was empty. Continue: run your next query in a ```sql block, or give your final answers with the JSON block."})
                        continue
                else:
                    empties = 0
                messages.append({"role": "assistant", "content": content})
                block = re.search(r"```sql\s*(.*?)```", content, re.S)
                if block and '"answers"' not in content:
                    q = block.group(1).strip()
                    res = sql(q)
                    calls.append({"sql": q, "result": res[:600]})
                    left = MAX_TURNS - 1 - turn
                    note = ""
                    if left <= 1:
                        note = "\n\nDo not run any more SQL. Give your final answers now, with the JSON block."
                    elif left <= 4:
                        note = f"\n\nYou have {left} queries left. Then give your final answers with the JSON block."
                    messages.append({"role": "user", "content": "Rows:\n" + res + note})
                    continue
                final = content
                break
        except Exception as e:
            key["error"] = f"batch {b}: {str(e)[:1600]}"
            print("stopped:", key["error"], flush=True)
            (folder / f"batch{b}.trace.json").write_text(json.dumps({"sql_calls": calls, "error": key["error"]}, indent=1))
            break
        if not final:
            final = "(no final answer in %d turns) " % MAX_TURNS + next((m["content"] for m in reversed(messages) if m["role"] == "assistant"), "")
        (folder / f"batch{b}.replies.json").write_text(final)
        (folder / f"batch{b}.trace.json").write_text(json.dumps({"seconds": round(time.time() - started), "sql_calls": calls}, indent=1))
    (folder / "key.json").write_text(json.dumps(key, indent=1) + "\n")
    print("finished", MODEL, name, key.get("error", ""), flush=True)


if __name__ == "__main__":
    main()
