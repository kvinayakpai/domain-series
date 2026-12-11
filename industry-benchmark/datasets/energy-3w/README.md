# Energy: Petrobras 3W (real wells)

Source: 3W Dataset v2.0.0, https://github.com/petrobras/3W (commit in data/3W.commit). Data files CC BY 4.0
(data/LICENSE-CC-BY). Only the 1,119 real instances (files named WELL-*) are used; the simulated and hand-drawn ones
are left out.

The records: sensor readings from 40 anonymised subsea production wells, 2011 to 2023, cut into windows that
engineers filed under one of ten events (normal, abrupt increase of BSW, spurious DHSV closure, severe slugging, flow
instability, rapid productivity loss, quick restriction in the production choke, scaling in it, hydrate in the
production line, hydrate in the service line). No production volumes, costs, people, causes or field names.

`data/records.sqlite` holds 10-minute means (not the 1-second readings) so it stays small; build.py rebuilds it.
Questions: 11 answerable (A), 4 stand-in only (P), 21 the records cannot answer (N).
