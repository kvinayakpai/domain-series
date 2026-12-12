# Petrobras 3W: subsea production wells: knowledge layer

What the first three layers do not hold: where each figure goes blind, what the records do not record and the stand-ins that may be given instead, and the kinds of question the records cannot answer.

## How an agent uses this layer

1. Answer from the data model and semantic layer first, then the ontology's rules.
2. Before reporting a metric, read its blind spot below and say what it misses.
3. If a question asks for something in the not-recorded list, say no record. Give a stand-in only where the list names one, and call it a stand-in.
4. If a question falls in one of the groups the records cannot answer, say no record and give no number.

## Blind spots

| Figure | What the records cannot see | At these records |
|---|---|---|
| Event counts | Instances are windows engineers chose to label, so their counts follow what was filed, not what happened. One year holds most of them. | 726 of 1,119 instances start in 2017. |
| Averages and totals over time | Readings exist only inside the windows. An average over the windows can look like a lifetime or yearly average and is not one. | The windows hold 9,131 observed hours in all, spread over 2011-08-30 to 2023-09-18; most of that time has no readings. |
| Sensor values | Some readings carry fault or fill values far outside physical range (for example pressures around -1e42), which wreck a plain average. | Readings outside physical range: t_pdg 4,092, t_tpt 2,561, p_jus_ckp 2,511, p_jus_ckgl 2,187, p_pdg 2,015. |
| Sensor coverage | Not every well has every sensor. The service pump flow (qbs) is empty in every reading, and the downhole gauge reports at fewer wells than appear. | Empty in every reading: p_jus_bs, p_mon_sdv_p, pt_p, qbs. The downhole gauge pressure (p_pdg) has values at 31 of 40 wells. |
| Event labels | A label says what engineers filed the window as. It holds no measurement of the event (no water cut value) and no reason for it. | 10 event classes; no column measures water cut or gives a cause. |
| Downtime | Valve states show closures inside windows only. Shut-ins between windows, and production lost to them, leave no record. | Valve states exist only inside the windows. |

### Event counts

- **Blind spot:** Instances are windows engineers chose to label, so their counts follow what was filed, not what happened. One year holds most of them.
- **Check that exposes it:** Count instances by start year and by well before reading a count as a rate.
- **Rule for an agent:** Do not turn instance counts into event frequencies. If one is asked for, give the count as a stand-in and say it is not a log.
- **At these records:** 726 of 1,119 instances start in 2017.
- **Semantic-layer metrics:** `instance_count`, `instances_by_year`

### Averages and totals over time

- **Blind spot:** Readings exist only inside the windows. An average over the windows can look like a lifetime or yearly average and is not one.
- **Check that exposes it:** State the windows' first and last dates and observed hours next to any average.
- **Rule for an agent:** Never present a windows-only figure as a figure for a year, a period with no windows, or a well's whole life.
- **At these records:** The windows hold 9,131 observed hours in all, spread over 2011-08-30 to 2023-09-18; most of that time has no readings.
- **Semantic-layer metrics:** `sensor_mean`, `observed_hours`, `first_instance_year`

### Sensor values

- **Blind spot:** Some readings carry fault or fill values far outside physical range (for example pressures around -1e42), which wreck a plain average.
- **Check that exposes it:** Count values outside the physical range before averaging.
- **Rule for an agent:** Leave out-of-range values out of averages and say how many were left out.
- **At these records:** Readings outside physical range: t_pdg 4,092, t_tpt 2,561, p_jus_ckp 2,511, p_jus_ckgl 2,187, p_pdg 2,015.
- **Semantic-layer metrics:** `sensor_mean`

### Sensor coverage

- **Blind spot:** Not every well has every sensor. The service pump flow (qbs) is empty in every reading, and the downhole gauge reports at fewer wells than appear.
- **Check that exposes it:** Count non-null values of the sensor for the well first.
- **Rule for an agent:** If a sensor has no values for the well, say it is not recorded there rather than returning zero.
- **At these records:** Empty in every reading: p_jus_bs, p_mon_sdv_p, pt_p, qbs. The downhole gauge pressure (p_pdg) has values at 31 of 40 wells.
- **Semantic-layer metrics:** `sensor_mean`

### Event labels

- **Blind spot:** A label says what engineers filed the window as. It holds no measurement of the event (no water cut value) and no reason for it.
- **Check that exposes it:** Look for a column that measures the quantity; if none exists, the label is all there is.
- **Rule for an agent:** Do not read a measurement or a cause out of an event label.
- **At these records:** 10 event classes; no column measures water cut or gives a cause.
- **Semantic-layer metrics:** `instance_count`, `period_observations`

### Downtime

- **Blind spot:** Valve states show closures inside windows only. Shut-ins between windows, and production lost to them, leave no record.
- **Check that exposes it:** Compare the window hours with the calendar hours of the period asked about.
- **Rule for an agent:** Give hours with valves closed only as a within-window stand-in, labelled as one.
- **At these records:** Valve states exist only inside the windows.
- **Semantic-layer metrics:** `valve_closed_hours`, `window_hours`

## Not recorded, and the stand-ins

| Asked for | Stand-in | Say this with it |
|---|---|---|
| Oil, gas or water production | none: say no record | No flow meter on the produced fluids. Gas lift (qgl) is injected gas, not production. |
| Water cut (BSW) value | none: say no record | The event class names a rise in BSW; no BSW value is recorded. |
| Deferred or lost production | hours inside the event's instances | Hours, not barrels; no volumes exist to convert them. |
| Event frequency | instances per well per year | A count of filed windows, not a complete log of events. |
| Shut-in time | valve_closed_hours | Closures inside the windows only. |
| Cause of an event | none: say no record | No cause, diagnosis or root-cause field. |
| Operator, crew, company or labeller | none: say no record | Wells and people are anonymised; who did what is not recorded. |
| Field, platform or water depth | none: say no record | Locations are anonymised. |
| Prices, costs and emissions | none: say no record | No money or emissions figures in the records. |
| Maintenance and interventions | none: say no record | No work orders or equipment changes. |
| Readings outside the windows | none: say no record | Nothing before the first window, after the last, or between windows. |

## Questions the records cannot answer

- **who:** Who did, decided, operated, owned or labelled something: people, crews, companies, fields and platforms are not recorded.
- **why:** Why an event happened, its cause or root cause: the records hold labels, not diagnoses.
- **not_happen:** What did not happen or was not filed: missed or unrecorded events, events prevented, output that would have been produced. No record holds an absence.
- **how_long:** Anything outside the windows: other years, the time between windows, a well's whole life, trends over periods with no windows.
- **else:** Quantities never measured: production volumes, water cut values, prices, costs, emissions, depths, maintenance.
