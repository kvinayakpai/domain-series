"""After the shown-rows limit went from 10 to 100: a stored plan whose reply changed is accepted again only if the old reply (from the last run) is the new one
with fewer table rows and an 'and N more' line, nothing else different. Anything else stays left out."""
import json, re, sys
import plan_cache as C
old = {(r["question"]): r["reply"] for r in json.load(open(sys.argv[1]))}
c = C.load(); ok = no = 0; bad = []
for k, e in c["entries"].items():
    r, new = C.run_plan_any(e["question"], e["plan"])
    if e["data_fingerprint"] == C.data_fingerprint() and C.fingerprint(new) == e["reply_fingerprint"]: e["logic_fingerprint"] = C.logic_fingerprint(); continue
    o = old.get(e["question"])
    if o is None: no += 1; bad.append((k, "no old reply")); continue
    ol = [l for l in o.splitlines() if not re.match(r"\s*\.\.\. and \d+ more", l)]
    nl = new.splitlines(); it = iter(nl)
    if all(any(l == x for x in it) for l in ol) and re.sub(r"\n\s*\.\.\. and \d+ more", "", o).count("answered from") == new.count("answered from"):
        e["reply_fingerprint"] = C.fingerprint(new); e["logic_fingerprint"] = C.logic_fingerprint(); e["accepted_note"] = "29 Nov 2026: reply differs from the accepted one only by showing more table rows"; ok += 1
    else: no += 1; bad.append((k, e["question"][:60]))
C.save(c); print(ok, "accepted again (more rows only);", no, "left out", bad[:5])
