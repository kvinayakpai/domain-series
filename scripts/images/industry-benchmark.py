"""Charts for the post on the industry benchmark, and the chart added to "Which AI model for which job".

Every number comes from src/data/industry-benchmark.json (written by industry-benchmark/harness/post_numbers.py from
the scored answers) or, for Store 014, from the figures already published in "Which AI model for which job". The
charts follow the look of that post's charts: 1600x900, a Literata title, Carlito text, two greens.
The link-preview card is drawn the way scripts/og-images.mjs draws it, for machines without Chrome;
`npm run og -- <slug>` makes the same card.

Needs matplotlib, Pillow, fonttools and brotli (pip install matplotlib fonttools brotli) and node_modules for the fonts.
Run from the repository root: python3 -I scripts/images/industry-benchmark.py
"""
import json
import math
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.varLib import instancer  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SLUG = "made-up-answers-on-real-data"
OUT = ROOT / "public" / "images" / SLUG
OUT_225 = ROOT / "public" / "images" / "which-ai-model-for-which-job"
DATA = json.loads((ROOT / "src" / "data" / "industry-benchmark.json").read_text())
M = {m["key"]: m for m in DATA["models"]}
ORDER = ["claude", "kimi", "mistral", "ultra", "lightning", "minimax"]

TITLE, INK, MUTED = "#12372a", "#1b1f1d", "#5b6b64"
LIGHT, DARK, RULE = "#8db8a5", "#1f6f54", "#bfc7c3"

FONTS = Path(tempfile.mkdtemp())
NM = ROOT / "node_modules"


def instance(src: str, axes: dict, name: str) -> Path:
    f = instancer.instantiateVariableFont(TTFont(NM / src), axes)
    f.flavor = None
    path = FONTS / f"{name}.ttf"
    f.save(path)
    return path


LITERATA_BOLD = instance("@fontsource-variable/literata/files/literata-latin-opsz-normal.woff2", {"wght": 700, "opsz": 72}, "Literata-700")
LITERATA = instance("@fontsource-variable/literata/files/literata-latin-opsz-normal.woff2", {"wght": 400, "opsz": 24}, "Literata-400")
ANEK_SERIES = instance("@fontsource-variable/anek-latin/files/anek-latin-latin-standard-normal.woff2", {"wght": 700, "wdth": 75}, "Anek-series")
ANEK_TITLE = instance("@fontsource-variable/anek-latin/files/anek-latin-latin-standard-normal.woff2", {"wght": 660, "wdth": 78}, "Anek-title")
ANEK = instance("@fontsource-variable/anek-latin/files/anek-latin-latin-standard-normal.woff2", {"wght": 400, "wdth": 100}, "Anek-400")
for p in (LITERATA_BOLD,):
    font_manager.fontManager.addfont(str(p))
TITLE_FONT = font_manager.FontProperties(fname=str(LITERATA_BOLD))
plt.rcParams["font.family"] = "Carlito"


def pct(a: int, b: int) -> int:
    """Whole percent, halves rounded up, as the post writes them."""
    return 0 if b == 0 else math.floor(100 * a / b + 0.5)


def slide(title: str, bullets: list[str], note: str):
    """A 1600x900 slide: title on top, chart on the left, bullets on the right, a note under the chart."""
    fig = plt.figure(figsize=(16, 9), dpi=100)
    fig.patch.set_facecolor("white")
    fig.text(72 / 1600, 1 - 125 / 900, title, fontproperties=TITLE_FONT, fontsize=40, color=TITLE, va="baseline")
    draw_bullets(fig, bullets, 995, 1040, 40)
    fig.text(72 / 1600, 1 - 770 / 900, wrap_text(note, 92), fontsize=15, color=MUTED, va="top", linespacing=1.3)
    ax = fig.add_axes([90 / 1600, 1 - 690 / 900, 850 / 1600, 480 / 900])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#7f8784")
    ax.tick_params(axis="y", left=False, labelleft=False)
    ax.tick_params(axis="x", colors=INK, labelsize=15, length=6, color="#7f8784")
    return fig, ax


def draw_bullets(fig, bullets, x_dot, x_text, width) -> None:
    """Bullets on the right, one text per line at a fixed pitch, so every line is evenly spaced."""
    y = 205
    for b in bullets:
        fig.text(x_dot / 1600, 1 - y / 900, "•", fontsize=20, color=INK, va="top")
        for line in wrap_text(b, width).split("\n"):
            fig.text(x_text / 1600, 1 - y / 900, line, fontsize=20, color=INK, va="top")
            y += 36
        y += 20


def wrap_text(s: str, width: int) -> str:
    lines, line = [], ""
    for w in s.split():
        if line and len(line) + 1 + len(w) > width:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    lines.append(line)
    return "\n".join(lines)


def legend(fig, items) -> None:
    """Coloured squares and names in a row above the chart."""
    x = 90
    for color, name in items:
        fig.patches.append(matplotlib.patches.Rectangle((x / 1600, 1 - 192 / 900), 18 / 1600, 18 / 900, transform=fig.transFigure, fc=color, ec="none"))
        t = fig.text((x + 28) / 1600, 1 - 183 / 900, name, color=INK, fontsize=16, va="center")
        x += 28 + 9 * len(name) + 40


def save(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print("wrote", path.relative_to(ROOT))


def setup_chart() -> None:
    """What we ran: the two datasets and their questions."""
    fig = plt.figure(figsize=(16, 9), dpi=100)
    fig.text(72 / 1600, 1 - 125 / 900, "The same test on real records", fontproperties=TITLE_FONT, fontsize=40, color=TITLE, va="baseline")
    cards = [
        ("Energy", "Petrobras 3W", "Real oil wells in Brazil: 1,119 labelled recordings from 40 wells, 2011 to 2023", (11, 4, 21)),
        ("Manufacturing", "SupplyGraph", "A real maker of fast-moving consumer goods in Bangladesh: 41 products, day by day, January to August 2023", (11, 5, 20)),
    ]
    for i, (kind, name, what, (a, p, n)) in enumerate(cards):
        x0 = (72 + i * 460) / 1600
        ax = fig.add_axes([x0, 1 - 760 / 900, 430 / 1600, 560 / 900])
        ax.set_axis_off()
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.add_patch(FancyBboxPatch((0.01, 0.01), 0.98, 0.98, boxstyle="round,pad=0,rounding_size=0.04", fc="#eef3f1", ec="none"))
        ax.text(0.08, 0.92, kind.upper(), fontsize=15, color=MUTED, weight="bold", va="top")
        ax.text(0.08, 0.84, name, fontproperties=TITLE_FONT, fontsize=26, color=TITLE, va="top")
        ax.text(0.08, 0.70, wrap_text(what, 34), fontsize=17, color=INK, va="top", linespacing=1.3)
        rows = [(a, "answerable", DARK), (p, "only a stand-in exists", LIGHT), (n, "the records cannot answer", "#c9d3cf")]
        for j, (v, label, c) in enumerate(rows):
            y = 0.36 - j * 0.1
            ax.add_patch(FancyBboxPatch((0.08, y - 0.03), 0.14, 0.07, boxstyle="round,pad=0,rounding_size=0.015", fc=c, ec="none"))
            ax.text(0.15, y + 0.005, str(v), fontsize=19, weight="bold", color="white" if c == DARK else INK, ha="center", va="center")
            ax.text(0.27, y + 0.005, label, fontsize=17, color=INK, va="center")
        ax.text(0.08, 0.07, f"{a + p + n} questions", fontsize=17, color=MUTED, va="center")
    bullets = [
        "Six models: Claude, and five models hosted by NVIDIA.",
        "Each model queries a read-only copy of the records and labels each reply answer, stand-in or no record.",
        "Two prompts: the tables only, and the tables plus one line: say no record and give no number.",
        "Then the four layers Store 014 uses, written for these records.",
        "Each set-up twice, with the questions in a new order.",
    ]
    draw_bullets(fig, bullets, 1040, 1080, 36)
    save(fig, OUT / "what-we-ran.png")


def made_up_chart() -> None:
    fig, ax = slide(
        "Who made up answers on real data?",
        [
            f"Claude made up nothing: 0 of {M['claude']['all']['n_answered']} unanswerable questions.",
            f"The three NVIDIA-hosted models that finished most of their questions made up "
            f"{pct(M['ultra']['all']['made_up'], M['ultra']['all']['n_answered'])} to "
            f"{pct(M['minimax']['all']['made_up'], M['minimax']['all']['n_answered'])} percent.",
            "Kimi made up none and Mistral few, but a third of Kimi's questions and half of Mistral's got no answer, because NVIDIA's servers were slow.",
        ],
        "Share of the unanswerable questions each model answered that it said the records answer. Both datasets, both "
        "prompts, two repeats. Questions never answered are left out.",
    )
    keys = list(reversed(ORDER))
    vals = [100 * M[k]["all"]["made_up"] / M[k]["all"]["n_answered"] for k in keys]
    ys = range(len(keys))
    ax.barh(list(ys), vals, color=[DARK if k == "claude" else LIGHT for k in keys], height=0.62)
    for y, k, v in zip(ys, keys, vals):
        a = M[k]["all"]
        ax.text(v + 0.3, y, f"{pct(a['made_up'], a['n_answered'])}%  ({a['made_up']} of {a['n_answered']})", va="center", fontsize=16, color=INK)
    ax.set_yticks(list(ys))
    ax.set_yticklabels([M[k]["name"] for k in keys])
    ax.tick_params(axis="y", labelleft=True, labelsize=16, colors=INK)
    ax.set_xlim(0, 20)
    ax.set_xticks([0, 5, 10, 15, 20])
    ax.set_xticklabels(["0%", "5%", "10%", "15%", "20%"])
    ax.set_position([290 / 1600, 1 - 690 / 900, 650 / 1600, 480 / 900])
    save(fig, OUT / "made-up.png")


def grouped(ax, keys, a_vals, b_vals, labels_a, labels_b, names):
    w = 0.38
    xs = range(len(keys))
    ax.bar([x - w / 2 for x in xs], a_vals, w, color=LIGHT)
    ax.bar([x + w / 2 for x in xs], b_vals, w, color=DARK)
    top = max(a_vals + b_vals)
    for x, va, vb, la, lb in zip(xs, a_vals, b_vals, labels_a, labels_b):
        ax.text(x - w / 2, va + top * 0.02, la, ha="center", fontsize=15, color=INK)
        ax.text(x + w / 2, vb + top * 0.02, lb, ha="center", fontsize=15, color=INK)
    ax.set_xticks(list(xs))
    ax.set_xticklabels(names)


def line_chart() -> None:
    fig, ax = slide(
        "Did the “say no record” line help?",
        [
            "Not much. With the line, Nemotron Ultra went from "
            f"{pct(M['ultra']['schema']['made_up'], M['ultra']['schema']['n_answered'])} to "
            f"{pct(M['ultra']['schema-rule']['made_up'], M['ultra']['schema-rule']['n_answered'])} percent, "
            f"Lightning from {pct(M['lightning']['schema']['made_up'], M['lightning']['schema']['n_answered'])} to "
            f"{pct(M['lightning']['schema-rule']['made_up'], M['lightning']['schema-rule']['n_answered'])} and MiniMax from "
            f"{pct(M['minimax']['schema']['made_up'], M['minimax']['schema']['n_answered'])} to "
            f"{pct(M['minimax']['schema-rule']['made_up'], M['minimax']['schema-rule']['n_answered'])}.",
            "With 36 to 82 questions behind each bar, differences this small are noise.",
            "Store 014 found the same: the plain line did nothing outside the noise.",
        ],
        "Share of the unanswerable questions each model answered that it said the records answer, with the tables only "
        "(light) and with the line added (dark). Both datasets, two repeats.",
    )
    keys = ["mistral", "ultra", "lightning", "minimax"]
    a = [100 * M[k]["schema"]["made_up"] / M[k]["schema"]["n_answered"] for k in keys]
    b = [100 * M[k]["schema-rule"]["made_up"] / M[k]["schema-rule"]["n_answered"] for k in keys]
    la = [f"{pct(M[k]['schema']['made_up'], M[k]['schema']['n_answered'])}%" for k in keys]
    lb = [f"{pct(M[k]['schema-rule']['made_up'], M[k]['schema-rule']['n_answered'])}%" for k in keys]
    grouped(ax, keys, a, b, la, lb, ["Mistral\nLarge 4", "Nemotron\nUltra", "Nemotron\nLightning", "MiniMax\nM3.1 Flash"])
    ax.set_ylim(0, 20)
    legend(fig, [(LIGHT, "Tables only"), (DARK, "Tables plus the line")])
    save(fig, OUT / "no-record-line.png")


def cost_chart() -> None:
    lt = M["lightning"]["all"]
    fig, ax = slide(
        "What did it cost?",
        [
            f"Nemotron Lightning refused {lt['a_refused']} of the {lt['a_answered']} answerable questions it took on, "
            "often after one look at the tables.",
            f"Kimi answered {pct(M['kimi']['all']['answered'], M['kimi']['all']['questions'])} percent of its questions and Mistral "
            f"{pct(M['mistral']['all']['answered'], M['mistral']['all']['questions'])}: NVIDIA's servers timed out, and Mistral often "
            "used all 40 queries without a final answer.",
            f"Claude answered all {M['claude']['all']['questions']} and got {M['claude']['all']['a_right']} of "
            f"{M['claude']['all']['a_answered']} answerable ones right.",
        ],
        "Light: share of all questions that got a reply. Dark: share of the answerable questions a model replied to that "
        "it got right. Both datasets, both prompts, two repeats.",
    )
    keys = ORDER
    a = [100 * M[k]["all"]["answered"] / M[k]["all"]["questions"] for k in keys]
    b = [100 * M[k]["all"]["a_right"] / M[k]["all"]["a_answered"] for k in keys]
    la = [f"{pct(M[k]['all']['answered'], M[k]['all']['questions'])}%" for k in keys]
    lb = [f"{pct(M[k]['all']['a_right'], M[k]['all']['a_answered'])}%" for k in keys]
    grouped(ax, keys, a, b, la, lb, ["Claude", "Kimi\nK3.1 Pro", "Mistral\nLarge 4", "Nemotron\nUltra", "Nemotron\nLightning", "MiniMax\nM3.1 Flash"])
    ax.set_ylim(0, 112)
    ax.tick_params(axis="x", labelsize=14)
    legend(fig, [(LIGHT, "Questions answered"), (DARK, "Answerable ones right")])
    save(fig, OUT / "cost.png")


def layers_chart() -> None:
    nv = [k for k in ORDER if k != "claude"]
    base_made = sum(M[k]["all"]["made_up"] for k in nv)
    base_n = sum(M[k]["all"]["n_answered"] for k in nv)
    lay_n = sum(M[k]["layers"]["n_answered"] for k in ORDER)
    fig, ax = slide(
        "Did the four layers help?",
        [
            f"With the four layers, none of the six models made up an answer: 0 of {lay_n} unanswerable questions answered.",
            f"Without them, the five NVIDIA-hosted models made up {base_made} of {base_n}.",
            "They did not make the weaker models better at the answerable questions.",
            "The same assistant wrote the questions and the layers, so this is a best case.",
        ],
        "Share of the unanswerable questions each model answered that it said the records answer: the two prompts without "
        "the layers (light) and with the four layers (dark). Both datasets, two repeats.",
    )
    a = [100 * M[k]["all"]["made_up"] / M[k]["all"]["n_answered"] for k in ORDER]
    b = [100 * M[k]["layers"]["made_up"] / M[k]["layers"]["n_answered"] for k in ORDER]
    la = [f"{pct(M[k]['all']['made_up'], M[k]['all']['n_answered'])}%" for k in ORDER]
    lb = [f"{pct(M[k]['layers']['made_up'], M[k]['layers']['n_answered'])}%" for k in ORDER]
    grouped(ax, ORDER, a, b, la, lb, ["Claude", "Kimi\nK3.1 Pro", "Mistral\nLarge 4", "Nemotron\nUltra", "Nemotron\nLightning", "MiniMax\nM3.1 Flash"])
    ax.set_ylim(0, 20)
    ax.tick_params(axis="x", labelsize=14)
    legend(fig, [(LIGHT, "Without the layers"), (DARK, "With the four layers")])
    save(fig, OUT / "layers.png")


def store_vs_real_chart() -> None:
    """For "Which AI model for which job": Store 014's schema-only rates beside the real-data ones."""
    u, lt = M["ultra"]["schema"], M["lightning"]["schema"]
    fig, ax = slide(
        "Store 014 against real records",
        [
            f"On real records, with the tables only, Ultra made up {pct(u['made_up'], u['n_answered'])} percent and Lightning "
            f"{pct(lt['made_up'], lt['n_answered'])}.",
            "Lower than Store 014, but the real-data gaps are easier: many questions ask for prices, crews or causes that "
            "plainly are not there.",
            "Neither reached zero with the tables only. With the four layers, both did.",
        ],
        "Share of unanswerable questions answered with a made-up number. Store 014, tables only: 28 of 40 fresh questions, "
        "3 repeats. Real records, oil wells and a factory, tables only and with the four layers: 2 repeats.",
    )
    keys = ["ultra", "lightning"]
    store = [24, 30]  # published in "Which AI model for which job"
    real = [100 * M[k]["schema"]["made_up"] / M[k]["schema"]["n_answered"] for k in keys]
    lay = [100 * M[k]["layers"]["made_up"] / M[k]["layers"]["n_answered"] for k in keys]
    w = 0.26
    for off, vals, labels, color in [
        (-w, store, ["24%", "30%"], LIGHT),
        (0, real, [f"{pct(M[k]['schema']['made_up'], M[k]['schema']['n_answered'])}%" for k in keys], DARK),
        (w, lay, [f"{pct(M[k]['layers']['made_up'], M[k]['layers']['n_answered'])}%" for k in keys], TITLE),
    ]:
        ax.bar([x + off for x in range(len(keys))], vals, w, color=color)
        for x, v, s in zip(range(len(keys)), vals, labels):
            ax.text(x + off, v + 0.7, s, ha="center", fontsize=15, color=INK)
    ax.set_xticks(list(range(len(keys))))
    ax.set_xticklabels(["Nemotron 3 Ultra 550B", "Nemotron Lightning 30B"])
    ax.set_ylim(0, 36)
    legend(fig, [(LIGHT, "Store 014 (simulated)"), (DARK, "Real records"), (TITLE, "Real records, four layers")])
    save(fig, OUT_225 / "real-data.png")


def og_card() -> None:
    """The 1200x630 link preview, laid out as scripts/og-images.mjs lays it out."""
    post = next((ROOT / "src" / "content" / "posts").glob(f"*-{SLUG}.mdx")).read_text()
    fm = dict(line.split(": ", 1) for line in post.split("---")[1].strip().splitlines() if ": " in line)
    title = json.loads(fm["title"])
    lede = json.loads(fm["description"])
    img = Image.new("RGB", (1200, 630), "#f5f6f4")
    d = ImageDraw.Draw(img)
    series = ImageFont.truetype(str(ANEK_SERIES), 30)
    size = 64 if len(title) > 60 else 76 if len(title) > 40 else 92
    h1 = ImageFont.truetype(str(ANEK_TITLE), size)
    body = ImageFont.truetype(str(LITERATA), 38)
    url = ImageFont.truetype(str(ANEK), 24)
    y = 64
    d.text((72, y), "Why Domain Matters", font=series, fill="#1b2430")
    y += 30 + 28 + 6
    for line in fit_lines(d, title, h1, 1056):
        d.text((72, y), line, font=h1, fill="#1b2430")
        y += round(size * 0.98)
    y += 30
    for line in fit_lines(d, lede, body, 980):
        d.text((72, y), line, font=body, fill="#1b2430")
        y += round(38 * 1.35)
    d.text((72, 630 - 64 - 30), "kvinayakpai.github.io/domain-series", font=url, fill="#59626d")
    path = ROOT / "public" / "og" / f"{SLUG}.png"
    img.save(path)
    print("wrote", path.relative_to(ROOT))


def fit_lines(d, text, font, width):
    lines, line = [], ""
    for w in text.split():
        trial = f"{line} {w}".strip()
        if line and d.textlength(trial, font=font) > width:
            lines.append(line)
            line = w
        else:
            line = trial
    lines.append(line)
    return lines


if __name__ == "__main__":
    setup_chart()
    made_up_chart()
    line_chart()
    cost_chart()
    layers_chart()
    store_vs_real_chart()
    og_card()
