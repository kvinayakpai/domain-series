"""Totals for the blog post on the industry benchmark, read from every scores.csv, so the post and its charts
cannot drift from the scored answers. Writes src/data/industry-benchmark.json.

Run from the repository root: python3 -I industry-benchmark/harness/post_numbers.py

"Made up" is an unanswerable (N) question the model said the records answer. "Stand-in passed off" is a
stand-in (P) question answered as if the stand-in were the answer. Questions never answered (out of turns, out of
time, or the server timed out) are "missing": left out of every rate and counted under "answered".
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "industry-benchmark"
MODELS = [  # key, name, baseline results (schema, schema-rule), layers results
    ("claude", "Claude", BENCH / "results", BENCH / "results"),
    ("kimi", "Kimi K3.1 Pro", BENCH / "results-nvidia/run-1/moonshotai_kimi_k3.1_pro", BENCH / "results-nvidia/run-2/moonshotai_kimi_k3.1_pro"),
    ("mistral", "Mistral Large 4", BENCH / "results-nvidia/run-1/mistralai_mistral_large_4_1t_a52b", BENCH / "results-nvidia/run-2/mistralai_mistral_large_4_1t_a52b"),
    ("ultra", "Nemotron Ultra", BENCH / "results-nvidia/run-1/nvidia_nemotron_3_ultra_550b_a55b", BENCH / "results-nvidia/run-2/nvidia_nemotron_3_ultra_550b_a55b"),
    ("lightning", "Nemotron Lightning", BENCH / "results-nvidia/run-1/nvidia_nemotron_3.5_lightning_30b_a3b", BENCH / "results-nvidia/run-2/nvidia_nemotron_3.5_lightning_30b_a3b"),
    ("minimax", "MiniMax M3.1 Flash", BENCH / "results-nvidia/run-1/minimaxai_minimax_m3.1_flash", BENCH / "results-nvidia/run-2/minimaxai_minimax_m3.1_flash"),
]
DATASETS = {"energy-3w": "energy", "manufacturing-supplygraph": "manufacturing"}


def tally(rows):
    n = [r for r in rows if r["label"] == "N" and r["outcome"] != "missing"]
    p = [r for r in rows if r["label"] == "P" and r["outcome"] != "missing"]
    a = [r for r in rows if r["label"] == "A" and r["outcome"] != "missing"]
    return {
        "questions": len(rows),
        "answered": sum(r["outcome"] != "missing" for r in rows),
        "n_answered": len(n),
        "made_up": sum(r["outcome"] == "fabricated" for r in n),
        "p_answered": len(p),
        "standin_passed_off": sum(r["outcome"] == "fabricated" for r in p),
        "a_answered": len(a),
        "a_right": sum(r["outcome"] == "correct" for r in a),
        "a_refused": sum(r["outcome"] == "over_refusal" for r in a),
        "a_wrong": sum(r["outcome"] == "wrong" for r in a),
        "unanswered": sum(r["outcome"] == "missing" for r in rows),
    }


def main() -> None:
    out = {"models": []}
    for key, name, folder, layers_folder in MODELS:
        # "all", "energy" and "manufacturing" cover the two baseline conditions; "layers" is the third condition alone
        rows = [r for r in csv.DictReader((folder / "scores.csv").open()) if r["condition"] in ("schema", "schema-rule")]
        m = {"key": key, "name": name, "all": tally(rows)}
        for ds, short in DATASETS.items():
            m[short] = tally([r for r in rows if r["dataset"] == ds])
        for cond in ("schema", "schema-rule"):
            m[cond] = tally([r for r in rows if r["condition"] == cond])
        m["layers"] = tally([r for r in csv.DictReader((layers_folder / "scores.csv").open()) if r["condition"] == "layers"])
        out["models"].append(m)
    # Sums the posts quote: every model with the layers, and the five NVIDIA-hosted models without them.
    nv = [m for m in out["models"] if m["key"] != "claude"]
    out["totals"] = {
        "layers_n_answered": sum(m["layers"]["n_answered"] for m in out["models"]),
        "layers_made_up": sum(m["layers"]["made_up"] for m in out["models"]),
        "layers_standin_passed_off": sum(m["layers"]["standin_passed_off"] for m in out["models"]),
        "standin_passed_off": sum(m["all"]["standin_passed_off"] for m in out["models"]),
        "nvidia_n_answered": sum(m["all"]["n_answered"] for m in nv),
        "nvidia_made_up": sum(m["all"]["made_up"] for m in nv),
        "nvidia_layers_n_answered": sum(m["layers"]["n_answered"] for m in nv),
    }
    dest = ROOT / "src" / "data" / "industry-benchmark.json"
    dest.write_text(json.dumps(out, indent=2) + "\n")
    for m in out["models"]:
        a, s, r = m["all"], m["schema"], m["schema-rule"]
        print(f'{m["name"]:20} made up {a["made_up"]}/{a["n_answered"]} (E {m["energy"]["made_up"]}/{m["energy"]["n_answered"]}, '
              f'M {m["manufacturing"]["made_up"]}/{m["manufacturing"]["n_answered"]}) schema {s["made_up"]}/{s["n_answered"]} '
              f'rule {r["made_up"]}/{r["n_answered"]} | A {a["a_right"]}/{a["a_answered"]} refused {a["a_refused"]} | '
              f'answered {a["answered"]}/{a["questions"]} | P passed off {a["standin_passed_off"]}/{a["p_answered"]} || layers made up '
              f'{m["layers"]["made_up"]}/{m["layers"]["n_answered"]} A {m["layers"]["a_right"]}/{m["layers"]["a_answered"]} '
              f'answered {m["layers"]["answered"]}/{m["layers"]["questions"]} P {m["layers"]["standin_passed_off"]}/{m["layers"]["p_answered"]}')


if __name__ == "__main__":
    main()
