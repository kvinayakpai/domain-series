"""Build the energy records (Petrobras 3W, real wells only) into one SQLite file.

    python3 -I datasets/energy-3w/build.py <3W clone folder> <out .sqlite>

Tables
  event_types     class, name, description (from dataset/dataset.ini)
  variables       column, description and unit (from dataset/dataset.ini)
  instances       one row per real instance file: well, the event class the experts filed it under, first and last
                  timestamp, number of observations, and seconds per observation label (normal, transient, steady event,
                  no label)
  readings_10min  10-minute means of every sensor per instance (NULL where the sensor was not recorded)

Only files named WELL-* are read: the simulated and hand-drawn instances are left out, because the point of this
repeat is real data. Nothing is invented: every number here is a count or a mean of the 3W files.
"""
from __future__ import annotations

import configparser
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

src = Path(sys.argv[1]) / "dataset"
out = Path(sys.argv[2])
out.unlink(missing_ok=True)

ini = configparser.ConfigParser(interpolation=None)
ini.optionxform = str
ini.read(src / "dataset.ini")


def col(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


con = sqlite3.connect(out)
names = [n.strip() for n in ini["EVENTS"]["NAMES"].replace("\n", " ").split(",")]
ev = pd.DataFrame([{"class": int(ini[n]["LABEL"]), "name": n.lower(), "description": ini[n]["DESCRIPTION"]} for n in names])
ev.to_sql("event_types", con, index=False)

props = ini["PARQUET_FILE_PROPERTIES"]
pd.DataFrame([{"column": col(k), "original_name": k, "description": v}
              for k, v in props.items() if k not in ("timestamp", "class", "state")]).to_sql("variables", con, index=False)

inst_rows = []
first = True
for f in sorted(src.glob("[0-9]/WELL-*.parquet")):
    label = int(f.parent.name)
    well, stamp = f.stem.split("_")
    d = pd.read_parquet(f)
    cls = d["class"].astype("Float64")
    steady = (cls == label) if label > 0 else pd.Series(False, index=d.index)
    inst_rows.append({
        "instance_id": f.stem, "well": well, "event_class": label,
        "start_ts": d.index.min().isoformat(sep=" "), "end_ts": d.index.max().isoformat(sep=" "),
        "n_obs": len(d),
        "obs_normal": int((cls == 0).sum()),
        "obs_transient": int((cls >= 100).sum()),
        "obs_steady_event": int(steady.sum()),
        "obs_no_label": int(cls.isna().sum()),
    })
    sensors = d.drop(columns=["class", "state"]).astype("float64")
    sensors.columns = [col(c) for c in sensors.columns]
    agg = sensors.resample("10min").mean()
    agg["n_obs"] = sensors.resample("10min").size()
    agg = agg[agg["n_obs"] > 0].reset_index().rename(columns={"timestamp": "bucket_start"})
    agg["bucket_start"] = agg["bucket_start"].dt.strftime("%Y-%m-%d %H:%M:%S")
    agg.insert(0, "well", well)
    agg.insert(0, "instance_id", f.stem)
    agg.to_sql("readings_10min", con, index=False, if_exists="replace" if first else "append")
    first = False

inst = pd.DataFrame(inst_rows)
inst.to_sql("instances", con, index=False)
con.execute("CREATE INDEX ix_r_inst ON readings_10min(instance_id)")
con.execute("CREATE INDEX ix_r_well ON readings_10min(well, bucket_start)")
con.commit()
print(len(inst), "instances,", con.execute("select count(*) from readings_10min").fetchone()[0], "10-minute rows ->", out)
con.execute("VACUUM")
con.close()
