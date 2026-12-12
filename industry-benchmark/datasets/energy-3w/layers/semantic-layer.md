# Petrobras 3W: subsea production wells: semantic layer

Each metric is defined once, with fixed SQL. Parameters start with a colon; `{col}` is a sensor column. The value is what the SQL gives with the example parameters.

| Metric | Layer | Definition | Example | Value |
|---|---|---|---|---|
| `instance_count` Instances | schema | Labelled windows in the records, optionally for one well, one event class or one start year. | {"well": "WELL-00010", "cls": 4} | 83 |
| `well_count` Wells | schema | Distinct wells with at least one instance, optionally of one event class. | {"cls": 8} | 9 |
| `instances_by_year` Instances by start year | schema | Instances grouped by the year their window starts. | {} | table |
| `first_instance_year` First recorded year | schema | The year the earliest instance starts. | {} | 2011 |
| `observed_hours` Observed hours | schema | Hours of one-second observations in the instances, optionally for one well. | {"well": "WELL-00006"} | 787.4 |
| `window_hours` Window hours | schema | Clock hours from start to end of the instances. | {"well": "WELL-00006"} | 787.367 |
| `period_observations` Observations by labelled period | ontology | One-second observations in each labelled period (normal, transient, steady event, no label), optionally for one event class. | {"cls": 1} | table |
| `sensor_mean` Mean of a sensor | ontology | Average of one sensor over the readings of the chosen instances, each 10-minute mean weighted by its observations; values outside the sensor's physical range are left out. | {"col": "t_tpt", "well": "WELL-00001", "cls": 0, "lo": -5, "hi": 200} | 117.464 |
| `valve_closed_hours` Hours with a valve closed, inside windows | knowledge | Observed hours, inside the instances, when a valve's 10-minute mean state was 0 (closed). | {"col": "estado_w1", "well": "WELL-00022"} | 861.993 |

## `instance_count`: Instances

- **Definition:** Labelled windows in the records, optionally for one well, one event class or one start year.
- **Formula:** `count(instances)`
- **SQL:** `select count(*) from instances where well = :well and event_class = :cls`
- **Tables:** instances
- **Unit:** instances
- **Caveat:** A count of windows engineers chose to file, not a count of how often the event happened (rule 1).

## `well_count`: Wells

- **Definition:** Distinct wells with at least one instance, optionally of one event class.
- **Formula:** `count(distinct instances.well)`
- **SQL:** `select count(distinct well) from instances where event_class = :cls`
- **Tables:** instances
- **Unit:** wells
- **Caveat:** Wells are anonymised; the code is all that is known of a well.

## `instances_by_year`: Instances by start year

- **Definition:** Instances grouped by the year their window starts.
- **Formula:** `count(instances) by year(start_ts)`
- **SQL:** `select substr(start_ts, 1, 4) as year, count(*) from instances group by 1 order by 1`
- **Tables:** instances
- **Unit:** instances
- **Caveat:** A few years hold most windows; the years show what was filed, not how operations changed.

## `first_instance_year`: First recorded year

- **Definition:** The year the earliest instance starts.
- **Formula:** `year(min(start_ts))`
- **SQL:** `select cast(substr(min(start_ts), 1, 4) as integer) from instances`
- **Tables:** instances
- **Unit:** year
- **Caveat:** Nothing before it is recorded, and later years are covered only inside windows (rule 6).

## `observed_hours`: Observed hours

- **Definition:** Hours of one-second observations in the instances, optionally for one well.
- **Formula:** `sum(instances.n_obs) / 3600`
- **SQL:** `select sum(n_obs) / 3600.0 from instances where well = :well`
- **Tables:** instances
- **Unit:** hours
- **Caveat:** Counts observations, not the clock time between start_ts and end_ts, which can include gaps (rule 3).

## `window_hours`: Window hours

- **Definition:** Clock hours from start to end of the instances.
- **Formula:** `sum(end_ts - start_ts) in hours`
- **SQL:** `select sum((julianday(end_ts) - julianday(start_ts)) * 24) from instances where well = :well`
- **Tables:** instances
- **Unit:** hours
- **Caveat:** Not the observed hours; use observed_hours for how much was recorded.

## `period_observations`: Observations by labelled period

- **Definition:** One-second observations in each labelled period (normal, transient, steady event, no label), optionally for one event class.
- **Formula:** `sum(obs_normal), sum(obs_transient), sum(obs_steady_event), sum(obs_no_label)`
- **SQL:** `select sum(obs_normal), sum(obs_transient), sum(obs_steady_event), sum(obs_no_label) from instances where event_class = :cls`
- **Tables:** instances
- **Unit:** one-second observations
- **Caveat:** The four always add up to n_obs.

## `sensor_mean`: Mean of a sensor

- **Definition:** Average of one sensor over the readings of the chosen instances, each 10-minute mean weighted by its observations; values outside the sensor's physical range are left out.
- **Formula:** `sum(col * n_obs) / sum(n_obs where col is not null and in range)`
- **SQL:** `select sum(r.{col} * r.n_obs) / sum(r.n_obs) from readings_10min r join instances i using (instance_id) where i.well = :well and i.event_class = :cls and r.{col} is not null and r.{col} between :lo and :hi`
- **Tables:** instances, readings_10min
- **Unit:** the sensor's unit
- **Caveat:** Covers the recorded windows only, never a year or a well's whole life (rule 6). Say which windows.

## `valve_closed_hours`: Hours with a valve closed, inside windows

- **Definition:** Observed hours, inside the instances, when a valve's 10-minute mean state was 0 (closed).
- **Formula:** `sum(n_obs where estado_x = 0) / 3600`
- **SQL:** `select sum(r.n_obs) / 3600.0 from readings_10min r where r.well = :well and r.{col} = 0`
- **Tables:** readings_10min
- **Unit:** hours
- **Caveat:** A stand-in only: it sees closures inside the chosen windows, not shut-ins between them, and a state that reads 0 for a whole window can be a stuck sensor rather than a closed valve. Label it as one.
