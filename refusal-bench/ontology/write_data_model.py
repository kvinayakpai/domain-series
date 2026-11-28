"""Write the Store 014 data model files from /tmp/moe/dm/data-model.json (derived by build_data_model.py).
python3 write_data_model.py IN.json OUTDIR"""
import json, sys, subprocess
from pathlib import Path
d = json.load(open(sys.argv[1])); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
T = d["tables"]; by = {v["short"]: k for k, v in T.items()}
# curated relationships (parent, parent cols, child, child cols, cardinality, note) - each was checked against the data
REL = [
 ("products","sku","daily_sales","sku","1:many","every row"),("products","sku","forecasts","sku","1:many","7 of 11 products forecast"),
 ("products","sku","fresh_deliveries","sku","1:many","4 fresh products"),("products","sku","inventory_book","sku","1:many",""),
 ("products","sku","shelf_audits","sku","1:many",""),("products","sku","stock_counts","sku","1:many",""),
 ("products","sku","store_orders","sku","1:many","7 products"),("products","sku","write_offs","sku","1:many","7 products"),
 ("products","sku","dc_stock_adjustments","sku","1:many",""),("products","sku","pos_lines","sku_scanned","1:many","what the till scanned"),
 ("products","gtin","pos_lines","gtin_scanned","1:many","barcode scanned"),("products","sku","shipping_notice_lines","sku","1:many",""),
 ("products","gtin","shipping_notice_lines","gtin","1:many",""),("products","sku","pick_confirmations","sku","1:many",""),
 ("products","sku","goods_receipts","asn_sku","1:many","SKU on the shipping notice"),("products","sku","goods_receipts","sku_booked","1:many","SKU actually booked at receipt"),
 ("store_orders","order_id + sku","shipping_notice_lines","order_id + sku","1:1","every order line is shipped as one notice line"),
 ("store_orders","order_id + sku","pick_confirmations","order_id + sku","1:1","every order line is picked once"),
 ("shipments","shipment_id","shipping_notice_lines","shipment_id","1:many","25 shipments, 70 notice lines"),
 ("shipments","shipment_id","pallets","shipment_id","1:many","30 pallets"),
 ("shipments","shipment_id","pick_confirmations","shipment_id","1:many",""),("shipments","shipment_id","goods_receipts","shipment_id","1:many",""),
 ("pallets","sscc","shipping_notice_lines","sscc","1:many","a pallet carries several lines"),("pallets","sscc","goods_receipts","sscc","1:many",""),
 ("shipping_notice_lines","shipment_id + line","goods_receipts","shipment_id + line","1:1","each notice line is received once"),
 ("shipping_notice_lines","shipment_id + line","pick_confirmations","shipment_id + line","1:1","each notice line comes from one pick"),
 ("pos_payments","bill_id","customer_complaints","bill_id","1:many","all 24 complaint bills are in payments"),
 ("pos_payments","bill_id","upi_refunds","bill_id","1:many","all 21 refund bills are in payments"),
 ("pos_payments","bill_id","pos_lines","bill_id","1:many","partial: lines hold only the followed items; 13,851 of 27,760 line bills have a payment row (payments are June only)"),
 ("psp_upi_report","rrn","pos_payments","rrn","1:1","every UPI payment with an rrn is in the bank report; the report has 48 more rrn values the till never recorded"),
 ("psp_upi_report","rrn","customer_complaints","rrn","1:1","all 26 complaints"),("psp_upi_report","rrn","upi_refunds","rrn","1:1","all 23 refunds"),
 ("upi_refunds","rrn","customer_complaints","rrn","1:1","23 of 26 complaints have a refund; 3 do not"),
]
for p,pc,c,cc,*_ in REL: assert p in by and c in by, (p,c)
LOOSE = [("upi_settlements","settlement_date","psp_upi_report","status_ts / initiated_ts","by day only: daily totals, no row link (upi_credits, gross_inr, refunds_inr, mdr_inr, net_inr)")]
ty = {"id":"text","time":"datetime","number":"number","code":"text (coded)","text":"text"}
def typ(c): 
    k = c["kind"]; return "date" if k=="time" and c.get("date_only") else ty[k]
# ---- markdown
L = ["# Store 014 data model","","Source: the 21 June tables of Store 014 (India grocery). Tables, columns and counts are read from the records; keys and links were found by testing the data (unique columns, and whether every value in one table exists in the other).","",
"- **Tables:** 21 in three areas: store (11), warehouse (5), payments (5)","- **Columns:** %d" % sum(len(t["columns"]) for t in T.values()),"- **Relationships:** %d checked links + 1 daily-total link" % len(REL),"",
"## How to read it","","- Key = columns whose values never repeat together.","- `1:many` = one parent row, many child rows. `1:1` = at most one each side.","- Two columns are EMPTY in every row: `psp_upi_report.bill_ref` and `pos_payments.note`. They exist in the model but hold nothing.","- Time columns marked *date* hold a day only, no time of day.","",
"## ER diagram","","![ER diagram](store-014-er-diagram.png)","","```mermaid","erDiagram"]
for p,pc,c,cc,card,_ in REL:
    L.append(f"  {p} {'||--o{' if card=='1:many' else '||--o|'} {c} : \"{pc} = {cc}\"")
L += ["```","","## Relationships",""," | Parent | Key | Child | Key | Cardinality | Note |"," |---|---|---|---|---|---|"]
for p,pc,c,cc,card,n in REL: L.append(f"| {p} | {pc} | {c} | {cc} | {card} | {n} |")
L += ["","Looser link:", ""] + [f"- {a}.{ac} ↔ {b} ({bc}): {n}" for a,ac,b,bc,n in LOOSE]
L += ["","## Joinable identifiers","","Columns holding the same identifier (the join groups the planner accepts): "+"; ".join(f"**{g}**: "+", ".join(c for c,gg in d['groups'].items() if gg==g) for g in sorted(set(d['groups'].values()))),""]
for area in ("store","warehouse","payments"):
    L += [f"## {area.title()} tables",""]
    for t,v in T.items():
        if v["area"]!=area: continue
        L += [f"### {v['short']}  ({v['rows']:,} rows)","",f"- Source file: `{t}`", f"- One row per: {v['grain']}", f"- Role: {v['role']}; date column: `{v['date_column']}`; covers {v['covers'][0]} to {v['covers'][1]}", "- Keys: "+("; ".join("(" + ", ".join(k) + ")" for k in v["keys"][:3]) or "none found"),"",
              "| Column | Type | Meaning / unit | Key | Empty cells | Distinct | Range or values |","|---|---|---|---|---|---|---|"]
        pk = set(v["keys"][0]) if v["keys"] else set()
        fk = {cc.split(" + ")[i]:p for p,pc,c,cc,*_ in REL if by[c]==t for i in range(len(cc.split(" + ")))}
        for cn,c in v["columns"].items():
            keyc = "PK" if cn in pk else ""; 
            if cn in fk: keyc = (keyc+" " if keyc else "")+f"FK→{fk[cn]}"
            if c["empty"]: rng="**empty in every row**"
            elif c.get("values"): rng=", ".join(map(str,c["values"]))
            elif c["kind"] in ("number","time"): rng=f"{c['min']} to {c['max']}"
            else: rng=f"e.g. {c['min']}"
            u = c["unit"] or ""; 
            if c["kind"]=="number": u = (u+", " if u else "")+("additive" if c["additive"] else "not additive")
            L.append(f"| {cn} | {typ(c)} | {u} | {keyc} | {c['nulls']:,} | {c['distinct']:,} | {rng} |")
        L.append("")
(out/"store-014-data-model.md").write_text("\n".join(L).replace("\n |","\n|"), encoding="utf-8")
# ---- json
json.dump(dict(tables=T, relationships=[dict(parent=p,parent_key=pc,child=c,child_key=cc,cardinality=card,note=n) for p,pc,c,cc,card,n in REL], loose=[dict(a=a,a_col=ac,b=b,b_col=bc,note=n) for a,ac,b,bc,n in LOOSE], join_groups=d["groups"]), open(out/"store-014-data-model.json","w"), indent=1, default=str)
# ---- sql ddl
sq = ["-- Store 014 data model (generated). SQLite types; foreign keys are declared but the source data has partial links noted in the comments.",""]
for t,v in T.items():
    cols=[]; pk=v["keys"][0] if v["keys"] else []
    for cn,c in v["columns"].items(): cols.append(f'  "{cn}" '+("REAL" if c["kind"]=="number" else "TEXT")+(" -- EMPTY in every row" if c["empty"] else (f" -- {c['unit']}" if c["unit"] else "")))
    body=",\n".join(x.replace(" --"," --",1) for x in cols)
    ddl=[]; 
    for i,x in enumerate(cols): ddl.append(x.split(" --")[0]+("," if i<len(cols)-1 or pk else "")+(" --"+x.split(" --")[1] if " --" in x else ""))
    if pk: ddl.append("  PRIMARY KEY ("+", ".join(f'"{k}"' for k in pk)+")")
    sq += [f'CREATE TABLE "{v["short"]}" ( -- {v["grain"]}']+ddl+[");",""]
for p,pc,c,cc,card,n in REL: sq.append(f"-- {c}({cc}) -> {p}({pc})  [{card}] {n}")
(out/"store-014-data-model.sql").write_text("\n".join(sq),encoding="utf-8")
# ---- graphviz
g=['digraph G {','rankdir=LR; node [shape=plain,fontname="Helvetica"]; edge [fontname="Helvetica",fontsize=9,color="#666666"];']
col={"store":"#dbeafe","warehouse":"#dcfce7","payments":"#fef3c7"}
for t,v in T.items():
    rows="".join(f'<TR><TD ALIGN="LEFT" PORT="{cn}"><FONT POINT-SIZE="9">{"<B>" if (v["keys"] and cn in v["keys"][0]) else ""}{cn}{"</B>" if (v["keys"] and cn in v["keys"][0]) else ""}</FONT></TD></TR>' for cn in v["columns"])
    g.append(f'{v["short"]} [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="2"><TR><TD BGCOLOR="{col[v["area"]]}"><B>{v["short"]}</B><BR/><FONT POINT-SIZE="8">{v["rows"]:,} rows</FONT></TD></TR>{rows}</TABLE>>];')
for p,pc,c,cc,card,n in REL: g.append(f'{p} -> {c} [label="{pc.split(" + ")[0]}",arrowhead={"crow" if card=="1:many" else "tee"}];')
g.append("}"); (out/"store-014-er-diagram.dot").write_text("\n".join(g))
subprocess.run(["dot","-Tpng","-Gdpi=70",str(out/"store-014-er-diagram.dot"),"-o",str(out/"store-014-er-diagram.png")],check=True)
print("ok")
