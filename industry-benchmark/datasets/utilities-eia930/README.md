# EIA-930 (not run)

The best utilities repeat of Store 014's forecast KPI: hourly demand against the day-ahead demand forecast, with net
generation plus interchange as a second witness for demand. Public domain (US government). Not run because this
machine could not reach www.eia.gov. Next steps: run fetch.sh where eia.gov is reachable, write build.py (one table of
hourly rows per balancing authority), a question set in the shape of datasets/energy-3w/questions.src.json, and a
cross-check of reported demand against generation plus interchange.

EIA-861 outages against EAGLE-I (figshare) are the second utilities pick and are also not run.
