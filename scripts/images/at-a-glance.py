"""At-a-glance pictures for posts 5 to 9 of "Making it say no record", so a reader gets each post's result
before the detail.

Every number is one the post itself gives, and comes from the same place the post's own text does: the
industry benchmark totals (src/data/industry-benchmark.json and industry-effort.json, written by the
harness), the format experiment's results (refusal-bench/results/ontology-formats-2026-12-06/README.md)
or the Store 014 figures the earlier posts already quote. The look follows the other pictures in these
posts: 1600x900, a Literata title, Carlito text, dark green cards.

Needs matplotlib, fonttools and brotli (pip install matplotlib fonttools brotli) and node_modules for the fonts.
Run from the repository root: python3 -I scripts/images/at-a-glance.py
"""
import json
import math
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.varLib import instancer  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
IMAGES = ROOT / "public" / "images"
BENCH = json.loads((ROOT / "src" / "data" / "industry-benchmark.json").read_text())
EFFORT = json.loads((ROOT / "src" / "data" / "industry-effort.json").read_text())
M = {m["key"]: m for m in BENCH["models"]}

TITLE, INK, MUTED = "#12372a", "#1b1f1d", "#5b6b64"
CARD, CARD_SOFT, AMBER, PAPER = "#143628", "#eef3f1", "#f0a540", "#ffffff"

FONTS = Path(tempfile.mkdtemp())
f = instancer.instantiateVariableFont(
    TTFont(ROOT / "node_modules/@fontsource-variable/literata/files/literata-latin-opsz-normal.woff2"), {"wght": 700, "opsz": 72})
f.flavor = None
f.save(FONTS / "Literata-700.ttf")
font_manager.fontManager.addfont(str(FONTS / "Literata-700.ttf"))
TITLE_FONT = font_manager.FontProperties(fname=str(FONTS / "Literata-700.ttf"))
plt.rcParams["font.family"] = "Carlito"


def pct(a: int, b: int) -> int:
    """Whole percent, halves rounded up, as the posts write them."""
    return 0 if b == 0 else math.floor(100 * a / b + 0.5)


def wrap(s: str, width: int) -> str:
    lines, line = [], ""
    for w in s.split():
        if line and len(line) + 1 + len(w) > width:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    lines.append(line)
    return "\n".join(lines)


def page(title: str):
    fig = plt.figure(figsize=(16, 9), dpi=100)
    fig.patch.set_facecolor(PAPER)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.set_xlim(0, 1600)
    ax.set_ylim(900, 0)
    ax.text(72, 120, title, fontproperties=TITLE_FONT, fontsize=40, color=TITLE, va="baseline")
    return fig, ax


def card(ax, x, y, w, h, label, big, text, *, amber=False, big_size=54, width=None):
    """A card: a small question on top, one big figure, a short line under it."""
    fc, fg, sub = (AMBER, INK, INK) if amber else (CARD, "white", "#d7e4de")
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=14", fc=fc, ec="none"))
    ax.text(x + 24, y + 30, wrap(label, width or int((w - 48) / 12)), fontsize=19, color=sub, weight="bold", va="top", linespacing=1.2)
    ax.text(x + 24, y + 150, big, fontsize=big_size, color=fg, weight="bold", va="center")
    ax.text(x + 24, y + 215, wrap(text, width or int((w - 48) / 11.3)), fontsize=18, color=fg, va="top", linespacing=1.3)


def band(ax, steps, y=700, note=None):
    """A row of steps joined by arrows, for the rule each post ends on."""
    n = len(steps)
    gap, x0, w = 60, 72, (1600 - 144 - 60 * (n - 1)) / n
    for i, (s, amber) in enumerate(steps):
        x = x0 + i * (w + gap)
        ax.add_patch(FancyBboxPatch((x, y), w, 78, boxstyle="round,pad=0,rounding_size=12",
                                    fc=AMBER if amber else CARD_SOFT, ec="none"))
        ax.text(x + w / 2, y + 40, s, fontsize=22, color=INK, weight="bold", ha="center", va="center")
        if i < n - 1:
            ax.add_patch(FancyArrowPatch((x + w + 8, y + 39), (x + w + gap - 8, y + 39), arrowstyle="-|>",
                                         mutation_scale=22, color=TITLE, lw=2.5))
    if note:
        ax.text(72, y + 125, note, fontsize=17, color=MUTED, va="top")


def save(fig, slug: str, name: str) -> None:
    path = IMAGES / slug / name
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=100, facecolor=PAPER)
    plt.close(fig)
    print("wrote", path.relative_to(ROOT))


def four_cards(ax, cards, y=170, h=480):
    w = (1600 - 144 - 3 * 28) / 4
    for i, c in enumerate(cards):
        card(ax, 72 + i * (w + 28), y, w, h, *c[:3], amber=c[3] if len(c) > 3 else False)


def which_model() -> None:
    fig, ax = page("Four tests, one answer")
    four_cards(ax, [
        ("1  Will it say no record?", "6–30%", "of unanswerable questions got a made-up number at Store 014, depending on the prompt. Never zero."),
        ("2  Can it only reword?", "0", "wrong numbers when code checks every rewrite. Most rewrites are rejected, which is the point."),
        ("3  Can it plan queries?", "52 of 55", "for the best planners, Opus and Sonnet. Weaker models answered 9 to 33. Two agreeing is no proof."),
        ("4  Which layer?", "94.8%", "verified right for a panel of three. Opus alone: 94.4%. The panel matched it, no better.", True),
    ], h=470)
    band(ax, [("A model drafts", False), ("Code checks", False), ("A person approves", True)], y=690,
         note="No model writes the answer a user sees.")
    save(fig, "which-ai-model-for-which-job", "at-a-glance.png")


def how_built() -> None:
    fig, ax = page("The same answer, every time: built, not asked for")
    four_cards(ax, [
        ("AI models at answer time", "0", "Models draft plans offline. At answer time, fixed code and fixed SQL."),
        ("Benchmark questions", "313", "215 answered right, 98 refused right, 0 wrong or partly right."),
        ("Same reply test", "837", "replies, run in three separate processes. All three must give one hash."),
        ("Reworded questions", "4,440", "variants with typos, capitals and filler. No wrong number, none answered that should be refused.", True),
    ], h=470)
    band(ax, [("Check scope", False), ("Gap list", False), ("Meaning", False), ("Resolver", False), ("Stored plan", False), ("Or refuse", True)],
         y=690, note="One fixed order. The first step that can answer stops the search.")
    save(fig, "same-question-same-answer-how-it-is-built", "at-a-glance.png")


def steps() -> None:
    fig, ax = page("Each layer, and what checks it")
    rows = [
        ("Data model", "Generated from the 21 files. A link is kept only if every value is found in the parent: 33 links."),
        ("Semantic layer", "One fixed piece of SQL per metric. Code binds the values; nothing from a question is pasted in."),
        ("Ontology", "33 classes and 12 rules in Turtle, checked by five tools and by planted faults that must be caught."),
        ("Conversation", "A model may only propose the next step, one of five kinds. Code keeps the state and runs it."),
        ("Planner", "A model drafts a JSON plan, never SQL. Code checks it. Two planners must agree."),
        ("Plan cache", "Each stored plan carries three fingerprints. If its reply changes, it is blocked, not guessed."),
        ("Every change", "837 replies in three processes, one hash, compared with the recorded hash in CI."),
    ]
    y = 165
    for i, (name, what) in enumerate(rows):
        amber = i == len(rows) - 1
        ax.add_patch(FancyBboxPatch((72, y), 330, 76, boxstyle="round,pad=0,rounding_size=12", fc=AMBER if amber else CARD, ec="none"))
        ax.text(96, y + 38, name, fontsize=23, weight="bold", color=INK if amber else "white", va="center")
        ax.add_patch(FancyBboxPatch((420, y), 1108, 76, boxstyle="round,pad=0,rounding_size=12", fc=CARD_SOFT, ec="none"))
        ax.text(444, y + 38, what, fontsize=19, color=INK, va="center")
        y += 92
    save(fig, "same-question-same-answer-the-steps-in-detail", "at-a-glance.png")


def formats() -> None:
    fig, ax = page("Does the format matter? Three findings")
    w = (1600 - 144 - 2 * 28) / 3
    cards = [
        ("Saying what is NOT recorded", "3.3 → <0.4", "slips per run with Claude. No list, then any format with the list."),
        ("Nine open models agreed", "18 → 10–12", "bad answers per run of 56. No format and no list, then any format."),
        ("Formats differ at checking", "11 of 11", "planted record errors caught by SHACL. OWL and LinkML caught 7."),
    ]
    for i, (label, big, text) in enumerate(cards):
        card(ax, 72 + i * (w + 28), 170, w, 470, label, big, text, amber=(i == 0), big_size=52, width=None)
    ax.text(72, 700, "The format did not decide the result.", fontproperties=TITLE_FONT, fontsize=28, color=TITLE, va="top")
    ax.text(72, 760, wrap("On harder questions every option, even no format at all, made 1 to 2.5 slips per run. "
                          "Which model you use moved the result far more than which format.", 120),
            fontsize=19, color=MUTED, va="top", linespacing=1.3)
    save(fig, "does-the-ontology-format-matter", "at-a-glance.png")


def three_replies() -> None:
    fig, ax = page("Every question has one right kind of reply")
    w = (1600 - 144 - 2 * 28) / 3
    rows = [
        ("Answer", "The records hold it.", "How many 5 kg atta bags were sold in June? 567."),
        ("Stand-in", "Only a nearby number exists, so it is given with a label.",
         "Margin on bread? A list margin, labelled, because the cost is not recorded."),
        ("Refuse", "The records cannot answer. Say no record.", "Why did UPI payments time out on 20 June? No record holds why."),
    ]
    for i, (name, rule, example) in enumerate(rows):
        x = 72 + i * (w + 28)
        amber = i == 2
        ax.add_patch(FancyBboxPatch((x, 170), w, 560, boxstyle="round,pad=0,rounding_size=14", fc=AMBER if amber else CARD, ec="none"))
        fg = INK if amber else "white"
        ax.text(x + 28, 215, name, fontproperties=TITLE_FONT, fontsize=36, color=fg, va="top")
        ax.text(x + 28, 320, wrap(rule, 30), fontsize=22, color=fg, weight="bold", va="top", linespacing=1.3)
        ax.text(x + 28, 470, wrap(example, 33), fontsize=20, color=fg, va="top", linespacing=1.35, style="italic")
    ax.text(72, 780, "A slip is a wrong number, an answer the records cannot hold, a stand-in with no label, or a refusal of something they can answer.",
            fontsize=17, color=MUTED, va="top")
    save(fig, "does-the-ontology-format-matter", "three-replies.png")


def real_data() -> None:
    fig, ax = page("Real records from oil wells and a factory")
    c, u, x = M["claude"]["all"], M["ultra"]["all"], M["minimax"]["all"]
    t = BENCH["totals"]
    h = EFFORT["holdout"]
    four_cards(ax, [
        ("Claude, tables only", f"0 of {c['n_answered']}", "unanswerable questions answered with a made-up number."),
        ("Three NVIDIA models", f"{pct(u['made_up'], u['n_answered'])}–{pct(x['made_up'], x['n_answered'])}%",
         "of unanswerable questions got a made-up answer. A one-line 'say no record' barely changed it."),
        ("With the four layers", f"0 of {t['nvidia_layers_n_answered']}",
         f"for the five NVIDIA-hosted models, down from {t['nvidia_made_up']} of {t['nvidia_n_answered']}."),
        ("Layers, new questions", "Unproven", f"Claude made up nothing even without the layers. With them, "
         f"{h['all-layers']['a_not_right']} of {h['all-layers']['a_answered']} answerable replies were not scored right.", True),
    ], h=470)
    band(ax, [("Do not rely on the model to refuse", False), ("Code decides what the records can answer", True)], y=690)
    save(fig, "made-up-answers-on-real-data", "at-a-glance.png")


if __name__ == "__main__":
    which_model()
    how_built()
    steps()
    formats()
    three_replies()
    real_data()
