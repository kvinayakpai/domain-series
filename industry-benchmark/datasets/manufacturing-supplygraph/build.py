"""Build the manufacturing records (SupplyGraph, a real FMCG maker in Bangladesh, Jan to Aug 2023) into one SQLite file.

    python3 -I datasets/manufacturing-supplygraph/build.py <SupplyGraph clone folder> <out .sqlite>

Tables
  products        product code, group code, sub-group code (the source gives codes only, no names)
  product_sites   which plant and storage location hold each product (distinct rows of the source's node table)
  daily_flows     one row per product, day and flow: production, factory_issue, sales_order, delivery_to_distributor,
                  with the quantity in units and in weight exactly as the source gives them (the source does not state
                  the weight unit inside the files)

The raw files stay out of git (see README for the licence question); run fetch.sh first.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pandas as pd

root = Path(sys.argv[1]) / "Raw Dataset" / "Homogenoeus"
out = Path(sys.argv[2])
out.unlink(missing_ok=True)
con = sqlite3.connect(out)

p = pd.read_csv(root / "Nodes" / "Node Types (Product Group and Subgroup).csv")
p.columns = ["product", "group_code", "subgroup_code"]
p.to_sql("products", con, index=False)

s = pd.read_csv(root / "Nodes" / "Nodes Type (Plant & Storage).csv").drop_duplicates()
s.columns = ["product", "plant", "storage_location"]
s["storage_location"] = s["storage_location"].astype("Int64")
s.sort_values(["product", "plant", "storage_location"]).to_sql("product_sites", con, index=False)

FLOWS = {"production": ("Production .csv", "Production .csv"),
         "factory_issue": ("Factory Issue.csv", "Factory Issue.csv"),
         "sales_order": ("Sales Order.csv", "Sales Order .csv"),
         "delivery_to_distributor": ("Delivery To distributor.csv", "Delivery to Distributor.csv")}
frames = []
for flow, (unit_file, weight_file) in FLOWS.items():
    u = pd.read_csv(root / "Temporal Data" / "Unit" / unit_file).melt(id_vars="Date", var_name="product", value_name="units")
    w = pd.read_csv(root / "Temporal Data" / "Weight" / weight_file).melt(id_vars="Date", var_name="product", value_name="weight")
    m = u.merge(w, on=["Date", "product"], how="outer")
    m["flow"] = flow
    frames.append(m)
d = pd.concat(frames)
d["date"] = pd.to_datetime(d["Date"]).dt.strftime("%Y-%m-%d")
d = d[["date", "product", "flow", "units", "weight"]].sort_values(["flow", "product", "date"])
d["units"] = d["units"].round(4)
d["weight"] = d["weight"].round(6)
d.to_sql("daily_flows", con, index=False)
con.execute("CREATE INDEX ix_f ON daily_flows(flow, product, date)")
con.commit()
print(len(p), "products,", len(s), "product sites,", len(d), "daily rows,", d["date"].min(), "to", d["date"].max(), "->", out)
con.close()
