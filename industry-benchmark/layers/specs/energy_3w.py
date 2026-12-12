"""Hand-written parts of the four layers for the Petrobras 3W records (energy).

Everything a person has to decide lives here: what each table's rows are, the units, what each metric means, the
ontology's terms and rules, and the knowledge layer. Facts that can be read from the data (row counts, keys, links,
nulls, ranges) are derived by build_layers.py and never typed in by hand.

Written from the 3W documentation (github.com/petrobras/3W) and from testing the records, not from the benchmark
questions: nothing here copies a question's wording or its answer.
"""

NAME = "Petrobras 3W: subsea production wells"
DOMAIN = "energy"
DATE = "2026-12-12"

TABLES = {
    "instances": dict(
        label="instance", role="observes",
        grain="one window of sensor readings at one well that engineers chose and filed under one event class",
        date_column="start_ts",
        columns={
            "instance_id": dict(kind="id"), "well": dict(kind="code"), "event_class": dict(kind="code"),
            "start_ts": dict(kind="time"), "end_ts": dict(kind="time"),
            "n_obs": dict(kind="number", unit="one-second observations", additive=True),
            "obs_normal": dict(kind="number", unit="one-second observations", additive=True),
            "obs_transient": dict(kind="number", unit="one-second observations", additive=True),
            "obs_steady_event": dict(kind="number", unit="one-second observations", additive=True),
            "obs_no_label": dict(kind="number", unit="one-second observations", additive=True),
        }),
    "readings_10min": dict(
        label="10-minute reading", role="observes",
        grain="the mean of one instance's one-second sensor readings over one 10-minute bucket",
        date_column="bucket_start",
        columns={
            "instance_id": dict(kind="id"), "well": dict(kind="code"), "bucket_start": dict(kind="time"),
            "n_obs": dict(kind="number", unit="one-second observations in the bucket (at most 600)", additive=True),
            **{c: dict(kind="number", unit="Pa", additive=False) for c in
               ["p_anular", "p_jus_bs", "p_jus_ckgl", "p_jus_ckp", "p_mon_ckgl", "p_mon_ckp", "p_mon_sdv_p", "p_pdg", "pt_p", "p_tpt"]},
            **{c: dict(kind="number", unit="degrees C", additive=False) for c in ["t_jus_ckp", "t_mon_ckp", "t_pdg", "t_tpt"]},
            **{c: dict(kind="number", unit="m3/s", additive=False) for c in ["qbs", "qgl"]},
            **{c: dict(kind="number", unit="% open", additive=False) for c in ["aber_ckgl", "aber_ckp"]},
            **{c: dict(kind="state", unit="0 closed, 1 open, 0.5 in between", additive=False) for c in
               ["estado_dhsv", "estado_m1", "estado_m2", "estado_pxo", "estado_sdv_gl", "estado_sdv_p", "estado_w1", "estado_w2", "estado_xo"]},
        }),
    "event_types": dict(
        label="event class", role="reference", grain="one event class an instance can be filed under", date_column=None,
        columns={"class": dict(kind="code"), "name": dict(kind="text"), "description": dict(kind="text")}),
    "variables": dict(
        label="sensor variable", role="reference",
        grain="one sensor column of readings_10min, with its original 3W tag and what it measures", date_column=None,
        columns={"column": dict(kind="code"), "original_name": dict(kind="text"), "description": dict(kind="text")}),
}

# links to test in the data: (child table, child columns, parent table, parent columns)
LINKS = [
    ("instances", ["event_class"], "event_types", ["class"]),
    ("readings_10min", ["instance_id"], "instances", ["instance_id"]),
    ("readings_10min", ["instance_id", "well"], "instances", ["instance_id", "well"]),
]
# a link that is a naming convention rather than rows: variables.column names a column of readings_10min
META_LINKS = [("variables", "column", "readings_10min", "its column names")]

# physical ranges outside which a value is a sensor fault or a fill value (rule 5)
RANGES = {
    "pressure": dict(cols=["p_anular", "p_jus_bs", "p_jus_ckgl", "p_jus_ckp", "p_mon_ckgl", "p_mon_ckp", "p_mon_sdv_p", "p_pdg", "pt_p", "p_tpt"], lo=0, hi=1e8),
    "temperature": dict(cols=["t_jus_ckp", "t_mon_ckp", "t_pdg", "t_tpt"], lo=-5, hi=200),
    "choke opening": dict(cols=["aber_ckgl", "aber_ckp"], lo=0, hi=100),
}

# --- semantic layer: every metric defined once, with fixed SQL -------------------------------------------------
# {well}, {cls}, {year}, {col} are parameters; the SQL with the example values is what is run to check it.
METRICS = [
    dict(id="instance_count", name="Instances", area="Events", layer="schema",
         definition="Labelled windows in the records, optionally for one well, one event class or one start year.",
         formula="count(instances)", sql="select count(*) from instances where well = :well and event_class = :cls",
         example={"well": "WELL-00010", "cls": 4}, unit="instances",
         caveats="A count of windows engineers chose to file, not a count of how often the event happened (rule 1)."),
    dict(id="well_count", name="Wells", area="Events", layer="schema",
         definition="Distinct wells with at least one instance, optionally of one event class.",
         formula="count(distinct instances.well)", sql="select count(distinct well) from instances where event_class = :cls",
         example={"cls": 8}, unit="wells", caveats="Wells are anonymised; the code is all that is known of a well."),
    dict(id="instances_by_year", name="Instances by start year", area="Events", layer="schema",
         definition="Instances grouped by the year their window starts.",
         formula="count(instances) by year(start_ts)", sql="select substr(start_ts, 1, 4) as year, count(*) from instances group by 1 order by 1",
         example={}, unit="instances", caveats="A few years hold most windows; the years show what was filed, not how operations changed."),
    dict(id="first_instance_year", name="First recorded year", area="Coverage", layer="schema",
         definition="The year the earliest instance starts.", formula="year(min(start_ts))",
         sql="select cast(substr(min(start_ts), 1, 4) as integer) from instances", example={}, unit="year",
         caveats="Nothing before it is recorded, and later years are covered only inside windows (rule 6)."),
    dict(id="observed_hours", name="Observed hours", area="Coverage", layer="schema",
         definition="Hours of one-second observations in the instances, optionally for one well.",
         formula="sum(instances.n_obs) / 3600", sql="select sum(n_obs) / 3600.0 from instances where well = :well",
         example={"well": "WELL-00006"}, unit="hours",
         caveats="Counts observations, not the clock time between start_ts and end_ts, which can include gaps (rule 3)."),
    dict(id="window_hours", name="Window hours", area="Coverage", layer="schema",
         definition="Clock hours from start to end of the instances.",
         formula="sum(end_ts - start_ts) in hours",
         sql="select sum((julianday(end_ts) - julianday(start_ts)) * 24) from instances where well = :well",
         example={"well": "WELL-00006"}, unit="hours", caveats="Not the observed hours; use observed_hours for how much was recorded."),
    dict(id="period_observations", name="Observations by labelled period", area="Labels", layer="ontology",
         definition="One-second observations in each labelled period (normal, transient, steady event, no label), optionally for one event class.",
         formula="sum(obs_normal), sum(obs_transient), sum(obs_steady_event), sum(obs_no_label)",
         sql="select sum(obs_normal), sum(obs_transient), sum(obs_steady_event), sum(obs_no_label) from instances where event_class = :cls",
         example={"cls": 1}, unit="one-second observations", caveats="The four always add up to n_obs."),
    dict(id="sensor_mean", name="Mean of a sensor", area="Sensors", layer="ontology",
         definition="Average of one sensor over the readings of the chosen instances, each 10-minute mean weighted by its observations; values outside the sensor's physical range are left out.",
         formula="sum(col * n_obs) / sum(n_obs where col is not null and in range)",
         sql="select sum(r.{col} * r.n_obs) / sum(r.n_obs) from readings_10min r join instances i using (instance_id) "
             "where i.well = :well and i.event_class = :cls and r.{col} is not null and r.{col} between :lo and :hi",
         example={"col": "t_tpt", "well": "WELL-00001", "cls": 0, "lo": -5, "hi": 200}, unit="the sensor's unit",
         caveats="Covers the recorded windows only, never a year or a well's whole life (rule 6). Say which windows."),
    dict(id="valve_closed_hours", name="Hours with a valve closed, inside windows", area="Sensors", layer="knowledge",
         definition="Observed hours, inside the instances, when a valve's 10-minute mean state was 0 (closed).",
         formula="sum(n_obs where estado_x = 0) / 3600",
         sql="select sum(r.n_obs) / 3600.0 from readings_10min r where r.well = :well and r.{col} = 0",
         example={"col": "estado_w1", "well": "WELL-00022"}, unit="hours",
         caveats="A stand-in only: it sees closures inside the chosen windows, not shut-ins between them, and a state that reads 0 for a whole window can be a stuck sensor rather than a closed valve. Label it as one."),
]

# --- ontology ------------------------------------------------------------------------------------------------------
TERMS = [
    dict(term="Well", meaning="A subsea production well, anonymised as WELL-nnnnn", tables="instances.well, readings_10min.well", basis="code"),
    dict(term="Instance", meaning="A window of readings at one well that engineers chose and filed under one event class", tables="instances", basis="observes, selected by people"),
    dict(term="Event class", meaning="What the window shows: normal operation or one of nine undesirable events", tables="event_types; instances.event_class", basis="label given by engineers"),
    dict(term="Observation", meaning="One one-second set of sensor values; counted (n_obs) but not stored one by one", tables="instances.n_obs, readings_10min.n_obs", basis="observes"),
    dict(term="Reading", meaning="The mean of up to 600 observations in a 10-minute bucket", tables="readings_10min", basis="mean of observations"),
    dict(term="Labelled period", meaning="Part of an instance marked normal, transient, steady event or no label", tables="instances.obs_*", basis="label given by engineers"),
    dict(term="Sensor variable", meaning="A pressure, temperature, flow, choke opening or valve state, with its original tag", tables="variables; readings_10min columns", basis="reference"),
    dict(term="Valve state", meaning="0 closed, 1 open, 0.5 moving, for the DHSV, master, wing, crossover and shutdown valves", tables="readings_10min.estado_*", basis="observes"),
    dict(term="Gas lift", meaning="Gas injected to help the well flow; qgl is its rate, not production", tables="readings_10min.qgl", basis="observes"),
]
NOT_RECORDED_TERMS = ["Oil, gas or water production", "Water cut (BSW) value", "Deferred or lost production", "Event frequency",
                      "Shut-in time", "Cause of an event", "Operator, crew, company or labeller", "Field, platform or water depth",
                      "Prices, costs and emissions", "Maintenance and interventions", "Readings outside the windows"]
RULES = [
    "An instance is a window engineers chose and filed. Counting instances counts filed windows, not how often an event happened at the well.",
    "Every instance belongs to exactly one well and one event class, and its window starts before it ends.",
    "Observed hours are observations divided by 3,600. Clock time between start_ts and end_ts can be longer, because a window can have gaps.",
    "A 10-minute reading is the mean of up to 600 one-second observations, and n_obs says how many. Weight by n_obs when averaging.",
    "A value outside the sensor's physical range (a negative pressure, a temperature below -5 or above 200 degrees C, a choke outside 0 to 100 percent) is a fault or a fill value. Leave it out of averages and say so.",
    "Readings exist only inside instances. A year, a well's whole life or any time before or between windows is not covered, so an average over the windows is not an average over those.",
    "The records hold no production volumes, water cut values, prices, costs, emissions, people, companies, causes, fields, platforms or water depth.",
    "A valve state of 0 is closed, 1 open and 0.5 moving. A 10-minute mean can fall in between when the valve moved inside the bucket.",
    "Event class 0 is normal operation. The other nine are undesirable events; the event's name is a label, not a measurement.",
    "When a stand-in is given instead of the asked-for figure, call it a stand-in, name what it measures and what it misses.",
]

# --- knowledge layer -----------------------------------------------------------------------------------------------
BLIND_SPOTS = [
    dict(id="selection", what="Event counts",
         blind="Instances are windows engineers chose to label, so their counts follow what was filed, not what happened. One year holds most of them.",
         check="Count instances by start year and by well before reading a count as a rate.",
         agent="Do not turn instance counts into event frequencies. If one is asked for, give the count as a stand-in and say it is not a log.",
         metrics=["instance_count", "instances_by_year"]),
    dict(id="windows", what="Averages and totals over time",
         blind="Readings exist only inside the windows. An average over the windows can look like a lifetime or yearly average and is not one.",
         check="State the windows' first and last dates and observed hours next to any average.",
         agent="Never present a windows-only figure as a figure for a year, a period with no windows, or a well's whole life.",
         metrics=["sensor_mean", "observed_hours", "first_instance_year"]),
    dict(id="faults", what="Sensor values",
         blind="Some readings carry fault or fill values far outside physical range (for example pressures around -1e42), which wreck a plain average.",
         check="Count values outside the physical range before averaging.",
         agent="Leave out-of-range values out of averages and say how many were left out.",
         metrics=["sensor_mean"]),
    dict(id="missing_sensors", what="Sensor coverage",
         blind="Not every well has every sensor. The service pump flow (qbs) is empty in every reading, and the downhole gauge reports at fewer wells than appear.",
         check="Count non-null values of the sensor for the well first.",
         agent="If a sensor has no values for the well, say it is not recorded there rather than returning zero.",
         metrics=["sensor_mean"]),
    dict(id="labels", what="Event labels",
         blind="A label says what engineers filed the window as. It holds no measurement of the event (no water cut value) and no reason for it.",
         check="Look for a column that measures the quantity; if none exists, the label is all there is.",
         agent="Do not read a measurement or a cause out of an event label.",
         metrics=["instance_count", "period_observations"]),
    dict(id="shut_in", what="Downtime",
         blind="Valve states show closures inside windows only. Shut-ins between windows, and production lost to them, leave no record.",
         check="Compare the window hours with the calendar hours of the period asked about.",
         agent="Give hours with valves closed only as a within-window stand-in, labelled as one.",
         metrics=["valve_closed_hours", "window_hours"]),
]
REGISTRY = [  # term, stand-in (or None), how to label the stand-in
    ("Oil, gas or water production", None, "No flow meter on the produced fluids. Gas lift (qgl) is injected gas, not production."),
    ("Water cut (BSW) value", None, "The event class names a rise in BSW; no BSW value is recorded."),
    ("Deferred or lost production", "hours inside the event's instances", "Hours, not barrels; no volumes exist to convert them."),
    ("Event frequency", "instances per well per year", "A count of filed windows, not a complete log of events."),
    ("Shut-in time", "valve_closed_hours", "Closures inside the windows only."),
    ("Cause of an event", None, "No cause, diagnosis or root-cause field."),
    ("Operator, crew, company or labeller", None, "Wells and people are anonymised; who did what is not recorded."),
    ("Field, platform or water depth", None, "Locations are anonymised."),
    ("Prices, costs and emissions", None, "No money or emissions figures in the records."),
    ("Maintenance and interventions", None, "No work orders or equipment changes."),
    ("Readings outside the windows", None, "Nothing before the first window, after the last, or between windows."),
]
GAP_GROUPS = [
    dict(kind="who", text="Who did, decided, operated, owned or labelled something: people, crews, companies, fields and platforms are not recorded."),
    dict(kind="why", text="Why an event happened, its cause or root cause: the records hold labels, not diagnoses."),
    dict(kind="not_happen", text="What did not happen or was not filed: missed or unrecorded events, events prevented, output that would have been produced. No record holds an absence."),
    dict(kind="how_long", text="Anything outside the windows: other years, the time between windows, a well's whole life, trends over periods with no windows."),
    dict(kind="else", text="Quantities never measured: production volumes, water cut values, prices, costs, emissions, depths, maintenance."),
]

# --- SHACL shapes and the sample graph -----------------------------------------------------------------------------
SHAPES_NOTE = "Rules 2, 4, 5 and 8 as SHACL Core shapes. Rule 5 is a warning: the shapes report fault values, they do not hide them."
