"""The same-reply check as one command, for people and for CI.
Runs deterministic_eval.py in three separate processes (hash seeds 1, 2 and 3, rows shuffled with seed 7), over every question set, and requires
(1) one hash on all three runs and (2) that hash to equal the one in refusal-bench/expected-reply-hash.txt.
When replies change on purpose (a metric, a reading, a learned entry), run this, read the new hash and write it to that file in the same pull request.
    python3 repeat_hash_check.py
"""
import os, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
EXPECTED = (HERE.parent / "expected-reply-hash.txt").read_text().strip()
hashes = []
for seed in ("1", "2", "3"):
    out = Path(tempfile.mkdtemp()) / "eval.json"
    r = subprocess.run([sys.executable, "-I", str(HERE / "deterministic_eval.py"), str(out)], capture_output=True, text=True,
                       env={**os.environ, "PYTHONHASHSEED": seed, "STORE_SHUFFLE_SEED": "7"}, cwd=str(HERE))
    line = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]
    print(f"seed {seed}: {line}")
    hashes.append(line.split()[1] if line.startswith("hash") else None)
ok = len(set(hashes)) == 1 and hashes[0] == EXPECTED
print("same on all three seeds:", len(set(hashes)) == 1, "| equals expected", EXPECTED + ":", hashes[0] == EXPECTED)
sys.exit(0 if ok else 1)
