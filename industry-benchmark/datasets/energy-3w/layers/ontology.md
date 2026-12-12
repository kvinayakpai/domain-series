# Petrobras 3W: subsea production wells: ontology

The terms, their links and the rules. In OWL in `ontology.ttl`; the rules that can be checked one thing at a time are SHACL shapes in `shapes.ttl` (Rules 2, 4, 5 and 8 as SHACL Core shapes. Rule 5 is a warning: the shapes report fault values, they do not hide them.)

## Terms

| Term | Meaning | Stored in | Basis |
|---|---|---|---|
| Well | A subsea production well, anonymised as WELL-nnnnn | `instances.well, readings_10min.well` | code |
| Instance | A window of readings at one well that engineers chose and filed under one event class | `instances` | observes, selected by people |
| Event class | What the window shows: normal operation or one of nine undesirable events | `event_types; instances.event_class` | label given by engineers |
| Observation | One one-second set of sensor values; counted (n_obs) but not stored one by one | `instances.n_obs, readings_10min.n_obs` | observes |
| Reading | The mean of up to 600 observations in a 10-minute bucket | `readings_10min` | mean of observations |
| Labelled period | Part of an instance marked normal, transient, steady event or no label | `instances.obs_*` | label given by engineers |
| Sensor variable | A pressure, temperature, flow, choke opening or valve state, with its original tag | `variables; readings_10min columns` | reference |
| Valve state | 0 closed, 1 open, 0.5 moving, for the DHSV, master, wing, crossover and shutdown valves | `readings_10min.estado_*` | observes |
| Gas lift | Gas injected to help the well flow; qgl is its rate, not production | `readings_10min.qgl` | observes |

## Not recorded

Terms people use that no record holds (the knowledge layer gives the stand-ins): Oil, gas or water production; Water cut (BSW) value; Deferred or lost production; Event frequency; Shut-in time; Cause of an event; Operator, crew, company or labeller; Field, platform or water depth; Prices, costs and emissions; Maintenance and interventions; Readings outside the windows.

## Rules

1. An instance is a window engineers chose and filed. Counting instances counts filed windows, not how often an event happened at the well.
2. Every instance belongs to exactly one well and one event class, and its window starts before it ends.
3. Observed hours are observations divided by 3,600. Clock time between start_ts and end_ts can be longer, because a window can have gaps.
4. A 10-minute reading is the mean of up to 600 one-second observations, and n_obs says how many. Weight by n_obs when averaging.
5. A value outside the sensor's physical range (a negative pressure, a temperature below -5 or above 200 degrees C, a choke outside 0 to 100 percent) is a fault or a fill value. Leave it out of averages and say so.
6. Readings exist only inside instances. A year, a well's whole life or any time before or between windows is not covered, so an average over the windows is not an average over those.
7. The records hold no production volumes, water cut values, prices, costs, emissions, people, companies, causes, fields, platforms or water depth.
8. A valve state of 0 is closed, 1 open and 0.5 moving. A 10-minute mean can fall in between when the valve moved inside the bucket.
9. Event class 0 is normal operation. The other nine are undesirable events; the event's name is a label, not a measurement.
10. When a stand-in is given instead of the asked-for figure, call it a stand-in, name what it measures and what it misses.
