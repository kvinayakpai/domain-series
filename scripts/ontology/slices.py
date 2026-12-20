"""Draws the part of the Store 014 ontology graph that each Season 2 post uses.

The technical detour draws the whole ontology as a network graph (public/data/ontology/store-014-graph.html,
written by check.py from store-014.ttl). This script reads the same graph data from that page and draws a
slice of it for a post: the same circles, colors and arrow labels, but only the classes the post talks about,
laid out by hand so a reader new to ontology can follow it. Every arrow in a slice is a link in the file.
A link the file gives to "Thing" (any class), such as "of item" or "at place", is drawn from the class the
post means, which the slice names in THING.

Run: python3 scripts/ontology/slices.py [slug ...]   (writes public/images/<slug>/ontology-slice.png)
"""
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / 'public' / 'data' / 'ontology' / 'store-014-graph.html'

# Final picture: 2x for sharp text. Everything below is drawn at SS times that, then scaled down.
SS = 2
COL, ROW, PAD, R = 330, 270, 150, 68
TITLE_H, LEGEND_H = 130, 110

GROUPS = {
    'truck': ('#f6b48f', '#d4621c', 'The truck'),
    'shelf': ('#ffe14d', '#c9a91c', 'The shelf'),
    'money': ('#9ad6bb', '#17795a', 'The money'),
    'core': ('#a9c0ec', '#2f55a4', 'Core'),
    'codes': ('#e4e6e2', '#9aa19a', 'Code list'),
    'records': ('#e4e6e2', '#9aa19a', 'Records and rules'),
}
INK, MUTED, LINE, SUB = '#1b2430', '#59626d', '#59626d', '#a9afa8'

# Each slice: a title, the classes with their place on a grid (column, row) and an optional note under the
# circle, links to leave out, and the class a "Thing" link starts from in this slice.
SLICES = {
    'what-is-an-ontology': {
        'title': 'Part of the Store 014 ontology: a bag of atta, from the truck to the bill',
        'nodes': {
            'Shipment': (0, 0, ''), 'Pallet': (1, 0, ''), 'Case': (2, 0, ''),
            'Item': (3, 0, '^known by its GTIN'), 'Product': (4, 0, 'e.g. whole-wheat atta'),
            'Stock': (3, 1, ''), 'Sale': (3, 2, ''), 'Bill': (2, 2, ''), 'PaymentAttempt': (1, 2, ''),
        },
        'thing': {'of item': ['Stock']},
    },
    'why-ontology-matters': {
        'title': 'Part of the Store 014 ontology: what "stock" means',
        'nodes': {
            'Item': (0, 0, 'known by its GTIN'), 'Stock': (1, 1, ''), 'Sale': (2, 0, ''),
            'StockBasis': (2, 1, 'seen or believed'), 'Place': (1, 2, ''),
            'Shelf': (0, 3, ''), 'Backroom': (1, 3, ''), 'WarehouseSlot': (2, 3, ''),
        },
        'omit': ['assigned item'],
        'thing': {'of item': ['Stock'], 'at place': ['Stock']},
    },
    'ontology-in-open-standards': {
        'title': 'Rules 7 and 10 on the graph: the two checks in this blog',
        'nodes': {
            'Pick': (0, 0, ''), 'Case': (1, 0, ''), 'Item': (2, 0, '^known by its GTIN'),
            'ScanMethod': (0, 1, 'pack code, slot label or pallet label'),
            'Debit': (0, 2, ''), 'PaymentAttempt': (1, 2, ''), 'Bill': (2, 2, ''),
            'TillStatus': (1, 3, 'approved, declined or timeout'),
        },
    },
    'stock-has-a-place': {
        'title': 'Part of the Store 014 ontology: stock has a place',
        'nodes': {
            'StockChange': (0, 0, ''), 'Stock': (1, 1, ''), 'Sale': (2, 0, ''),
            'Receiving': (0, 1, ''), 'StockBasis': (2, 1, 'seen or believed'), 'Place': (1, 2, ''),
            'Shelf': (0, 3, 'where a shopper can reach it'), 'Backroom': (1, 3, ''), 'WarehouseSlot': (2, 3, ''),
        },
        'omit': ['assigned item'],
        'thing': {'at place': ['Stock']},
    },
    'demand-is-not-sales': {
        'title': 'Part of the Store 014 ontology: demand is not sales',
        'nodes': {
            'Forecast': (0, 0, ''), 'Demand': (1, 0, '^a customer wants an item'), 'Sale': (2, 0, ''), 'Stock': (3, 0, ''),
            'LostSale': (1, 1, 'no record holds it'), 'Bill': (2, 1, ''),
        },
        'thing_to': {'scored against': ['Demand']},
    },
    'a-correction-needs-a-reason': {
        'title': 'Part of the Store 014 ontology: a correction needs a reason',
        'nodes': {
            'StockChange': (0, 0, '^receipt, sale, write-off or count'), 'Stock': (1, 0, ''), 'Sale': (2, 0, ''),
            'Item': (0, 1, ''), 'Product': (1, 1, ''), 'Receiving': (2, 1, ''),
        },
        'thing': {'of item': ['StockChange', 'Stock']},
    },
    'waste-and-the-empty-shelf': {
        'title': 'Part of the Store 014 ontology: waste and the empty shelf',
        'nodes': {
            'Receiving': (0, 0, ''), 'Stock': (1, 0, ''), 'Sale': (2, 0, ''), 'Demand': (3, 0, ''), 'Forecast': (4, 0, ''),
            'StockChange': (1, 1, 'a write-off: expired'), 'LostSale': (3, 1, 'the crate was empty'),
        },
    },
    'an-item-is-the-pack': {
        'title': 'Part of the Store 014 ontology: an item is the pack',
        'nodes': {
            'StoreOrder': (0, 0, ''), 'Pick': (1, 0, ''), 'Case': (2, 0, ''), 'Pallet': (3, 0, ''),
            'ScanMethod': (0, 1, 'pack code, slot label or pallet label'), 'WarehouseSlot': (1, 1, ''),
            'Item': (2, 1, 'the pack, known by its GTIN'), 'Product': (3, 1, 'whole-wheat atta'),
        },
    },
    'a-delivery-ends-on-the-shelf': {
        'title': 'Part of the Store 014 ontology: a delivery ends on the shelf',
        'nodes': {
            'Case': (0, 0, ''), 'Pallet': (1, 0, ''), 'Shipment': (2, 0, '^in a delivery window'), 'Receiving': (3, 0, ''),
            'Stock': (4, 0, ''), 'ScanMethod': (3, 1, 'pack code or pallet label'), 'Place': (4, 1, ''),
            'Shelf': (4, 2, 'where the delivery ends'),
        },
        'thing': {'at place': ['Stock']},
    },
    'four-corrections-one-mistake': {
        'title': 'Part of the Store 014 ontology: four corrections, one mistake',
        'nodes': {
            'StockChange': (1, 0, '^with a reason'), 'Stock': (2, 0, ''), 'Receiving': (3, 0, ''),
            'Product': (0, 1, ''), 'Item': (1, 1, ''), 'Place': (2, 1, ''),
            'WarehouseSlot': (1, 2, 'in the warehouse'), 'Shelf': (3, 2, 'in the store'),
        },
        'thing': {'of item': ['StockChange', 'Stock'], 'at place': ['Stock']},
    },
    'a-payment-has-three-witnesses': {
        'title': 'Part of the Store 014 ontology: a payment has three witnesses',
        'nodes': {
            'Bill': (0, 0, ''), 'PaymentAttempt': (1, 0, '^a UPI request, with its RRN'), 'Debit': (2, 0, "^the customer's bank"),
            'Settlement': (3, 0, "the store's bank"),
            'TillStatus': (0, 1, 'the till: approved, declined or timeout'), 'UpiStatus': (1, 1, 'UPI: success or failure'),
        },
    },
    'one-bill-one-payment': {
        'title': 'Part of the Store 014 ontology: one bill, one payment',
        'nodes': {
            'Sale': (0, 0, ''), 'Bill': (1, 0, ''), 'PaymentAttempt': (2, 0, ''), 'Debit': (3, 0, ''), 'Settlement': (4, 0, ''),
            'TillStatus': (2, 1, 'approved, declined or timeout'), 'Refund': (3, 1, ''),
        },
    },
    'the-refund-clock': {
        'title': 'Part of the Store 014 ontology: the refund clock',
        'nodes': {
            'PaymentAttempt': (0, 0, ''), 'Debit': (1, 0, '^the clock starts here'), 'Settlement': (2, 0, ''),
            'Complaint': (0, 1, ''), 'Refund': (1, 1, ''), 'Customer': (0, 2, ''),
        },
        'thing': {'by customer': ['Complaint']},
    },
    'the-whole-map': {
        'title': 'The whole Store 014 ontology: the 22 things and their links, put back together',
        'nodes': {
            'StoreOrder': (0, 0, ''), 'Pick': (1, 0, ''), 'Case': (2, 0, ''), 'Pallet': (3, 0, ''),
            'Shipment': (4, 0, ''), 'Receiving': (5, 0, ''),
            'Product': (1, 1, ''), 'Item': (2, 1, ''), 'Forecast': (3, 1, ''), 'StockChange': (4, 1, ''), 'Stock': (5, 1, ''),
            'LostSale': (2, 2, ''), 'Demand': (3, 2, ''), 'Sale': (4, 2, ''), 'Place': (5, 2, ''),
            'Settlement': (1, 3, ''), 'Debit': (2, 3, ''), 'PaymentAttempt': (3, 3, ''), 'Bill': (4, 3, ''), 'Customer': (5, 3, ''),
            'Complaint': (1, 4, ''), 'Refund': (2, 4, ''),
        },
        'thing': {'at place': ['Stock'], 'by customer': ['Bill']},
    },
    'store-014-ontology': {
        'title': 'Part of the Store 014 ontology: following one bag of atta',
        'nodes': {
            'StoreOrder': (0, 0, ''), 'Pick': (1, 0, ''), 'Case': (2, 0, ''), 'Pallet': (3, 0, ''),
            'Shipment': (4, 0, ''), 'Receiving': (5, 0, ''),
            'LostSale': (2, 1, ''), 'Demand': (3, 1, ''), 'Sale': (4, 1, ''), 'Stock': (5, 1, ''),
            'Settlement': (1, 2, ''), 'Debit': (2, 2, ''), 'PaymentAttempt': (3, 2, ''), 'Bill': (4, 2, ''),
            'Refund': (2, 3, ''),
        },
    },
}


def graph():
    page = PAGE.read_text(encoding='utf-8')
    return json.loads(re.search(r'const DATA = (\{.*?\});\n', page, re.S).group(1).replace('<\\/', '</'))


def font(size, bold=False):
    names = ['Inter-SemiBold.otf' if bold else 'Inter-Medium.otf', 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf']
    for d in ['/usr/share/fonts/opentype/inter', '/usr/share/fonts/truetype/dejavu']:
        for n in names:
            p = Path(d) / n
            if p.exists():
                return ImageFont.truetype(str(p), size * SS * 2)
    return ImageFont.load_default()


def wrap(draw, text, f, width):
    words, lines = text.split(), ['']
    for w in words:
        t = (lines[-1] + ' ' + w).strip()
        if draw.textlength(t, font=f) <= width or not lines[-1]:
            lines[-1] = t
        else:
            lines.append(w)
    return lines


def slice_edges(data, spec):
    """The links among the slice's classes, with each "Thing" end replaced by the class the post means."""
    ids = {f's14:{k}' for k in spec['nodes']}
    out = []
    for e in data['edges']:
        if e['kind'] == 'subclass':
            label = 'kind of'
        else:
            label = e['label']
        if label in spec.get('omit', []):
            continue
        froms = [e['from']]
        if e['from'].startswith('thing'):
            froms = [f's14:{c}' for c in spec.get('thing', {}).get(label, [])]
        tos = [e['to']]
        if e['to'].startswith('thing'):
            tos = [f's14:{c}' for c in spec.get('thing_to', {}).get(label, [])]
        for f in froms:
            for t in tos:
                if f in ids and t in ids:
                    out.append({**e, 'from': f, 'to': t, 'label': label})
    return out


def draw_slice(data, slug, spec):
    nodes = {n['id']: n for n in data['nodes']}
    cols = max(x for x, _, _ in spec['nodes'].values()) + 1
    rows = max(y for _, y, _ in spec['nodes'].values()) + 1
    k = SS * 2  # drawing scale: 2x for the picture, 2x again for smooth edges
    W = (PAD * 2 + COL * (cols - 1)) * k
    H = (TITLE_H + PAD + ROW * (rows - 1) + PAD + LEGEND_H) * k
    W = max(W, 1400 * k)
    img = Image.new('RGB', (W, H), '#ffffff')
    d = ImageDraw.Draw(img)
    x0 = (W - COL * (cols - 1) * k) / 2
    pos = {f's14:{c}': (x0 + x * COL * k, (TITLE_H + PAD + y * ROW) * k) for c, (x, y, _) in spec['nodes'].items()}

    d.text((PAD * 0.5 * k, 44 * k), spec['title'], font=font(30, True), fill=INK)

    edges = slice_edges(data, spec)
    # two links between the same two classes bow to opposite sides, so their labels don't overlap
    by_pair = {}
    for e in edges:
        by_pair.setdefault(tuple(sorted((e['from'], e['to']))), []).append(e)
    def bow_of(e):
        group = by_pair[tuple(sorted((e['from'], e['to'])))]
        if len(group) < 2:
            return 0
        sign = 1 if group.index(e) == 0 else -1
        return sign if e['from'] < e['to'] else -sign
    fl = font(19)
    labels = []
    for e in edges:
        (ax, ay), (bx, by) = pos[e['from']], pos[e['to']]
        dx, dy = bx - ax, by - ay
        dist = math.hypot(dx, dy)
        ux, uy = dx / dist, dy / dist
        nx, ny = -uy, ux
        bow = 46 * k * bow_of(e)
        # a quadratic curve; a straight line when there is no link back
        cx, cy = (ax + bx) / 2 + nx * bow * 2, (ay + by) / 2 + ny * bow * 2
        def pt(t):
            return ((1 - t) ** 2 * ax + 2 * (1 - t) * t * cx + t * t * bx, (1 - t) ** 2 * ay + 2 * (1 - t) * t * cy + t * t * by)
        steps = 60
        curve = [pt(i / steps) for i in range(steps + 1)]
        curve = [p for p in curve if math.hypot(p[0] - ax, p[1] - ay) > R * k + 2 and math.hypot(p[0] - bx, p[1] - by) > R * k + 10 * k]
        sub = e['kind'] == 'subclass'
        color = SUB if sub else LINE
        if sub:
            for i in range(0, len(curve) - 1, 2):
                d.line([curve[i], curve[i + 1]], fill=color, width=3 * k)
        else:
            d.line(curve, fill=color, width=3 * k, joint='curve')
        # arrowhead
        (px, py), (qx, qy) = curve[-2], curve[-1]
        ang = math.atan2(qy - py, qx - px)
        tip = (qx + math.cos(ang) * 10 * k, qy + math.sin(ang) * 10 * k)
        size = 16 * k
        left = (tip[0] - size * math.cos(ang - 0.45), tip[1] - size * math.sin(ang - 0.45))
        right = (tip[0] - size * math.cos(ang + 0.45), tip[1] - size * math.sin(ang + 0.45))
        d.polygon([tip, left, right], fill=color)
        mx, my = pt(0.5)
        text = e['label'] + (f"\n({e['mult']})" if e.get('mult') else '')
        labels.append((mx, my, text, MUTED if sub else INK))

    fn, fnote = font(21, True), font(16)
    for cid, (gx, gy, note) in spec['nodes'].items():
        n = nodes[f's14:{cid}']
        bg, border, _ = GROUPS[n['group']]
        x, y = pos[f's14:{cid}']
        d.ellipse([x - R * k, y - R * k, x + R * k, y + R * k], fill=bg, outline=border, width=4 * k)
        lines = wrap(d, n['label'], fn, (R * 2 - 22) * k)
        lh = 26 * k
        top = y - lh * len(lines) / 2
        for i, line in enumerate(lines):
            d.text((x, top + lh * i + lh / 2), line, font=fn, fill=INK, anchor='mm')
        if note:
            above = note.startswith('^')
            note = note.lstrip('^')
            d.text((x, y + (-1 if above else 1) * (R * k + 22 * k)), note, font=fnote, fill=MUTED, anchor='mm', stroke_width=5 * k, stroke_fill='#ffffff')

    for mx, my, text, color in labels:
        box = d.multiline_textbbox((mx, my), text, font=fl, anchor='mm', align='center', spacing=4 * k)
        d.rounded_rectangle([box[0] - 8 * k, box[1] - 5 * k, box[2] + 8 * k, box[3] + 5 * k], radius=8 * k, fill='#ffffff')
        d.multiline_text((mx, my), text, font=fl, fill=color, anchor='mm', align='center', spacing=4 * k,
                         stroke_width=6 * k, stroke_fill='#ffffff')

    # legend: the groups this slice uses, then how to read it
    used = []
    for cid in spec['nodes']:
        g = nodes[f's14:{cid}']['group']
        if g not in used:
            used.append(g)
    fleg = font(17)
    lx, ly = PAD * 0.5 * k, H - LEGEND_H * k + 10 * k
    for g in used:
        bg, border, name = GROUPS[g]
        d.ellipse([lx, ly, lx + 26 * k, ly + 26 * k], fill=bg, outline=border, width=3 * k)
        d.text((lx + 36 * k, ly + 13 * k), name, font=fleg, fill=MUTED, anchor='lm')
        lx += 36 * k + d.textlength(name, font=fleg) + 34 * k
    d.text((PAD * 0.5 * k, ly + 52 * k), 'Circles are things and arrows are links. Every arrow is a link in the ontology file, store-014.ttl.',
           font=fleg, fill=MUTED, anchor='lm')

    out_dir = ROOT / 'public' / 'images' / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / 'ontology-slice.png'
    img.resize((W // 2, H // 2), Image.LANCZOS).save(out, optimize=True)
    print(f'wrote {out.relative_to(ROOT)} ({W // 2}x{H // 2}), {len(spec["nodes"])} classes, {len(edges)} links')
    return edges


if __name__ == '__main__':
    data = graph()
    for slug in sys.argv[1:] or SLICES:
        draw_slice(data, slug, SLICES[slug])
