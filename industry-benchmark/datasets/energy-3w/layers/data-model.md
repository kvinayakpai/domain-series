# Petrobras 3W: subsea production wells: data model

Tables, columns and counts are read from the records. Keys and links were found by testing the data: which columns never repeat, and whether every value in one table exists in the other.

## Tables

| Table | One row is | Rows | Covers | Key |
|---|---|---|---|---|
| `instances` | one window of sensor readings at one well that engineers chose and filed under one event class | 1,119 | 2011-08-30 23:53:21 to 2023-09-18 17:01:06 | instance_id |
| `readings_10min` | the mean of one instance's one-second sensor readings over one 10-minute bucket | 55,635 | 2011-08-30 23:50:00 to 2023-09-26 14:00:00 | instance_id + bucket_start |
| `event_types` | one event class an instance can be filed under | 10 |  | class |
| `variables` | one sensor column of readings_10min, with its original 3W tag and what it measures | 27 |  | column |

## Links

| From | To | Cardinality | Values not found in the parent |
|---|---|---|---|
| `instances.event_class` | `event_types.class` | many:1 | none |
| `readings_10min.instance_id` | `instances.instance_id` | many:1 | none |
| `readings_10min.instance_id+well` | `instances.instance_id+well` | many:1 | none |
| `variables.column` | `readings_10min` | names a column | its column names |

## Columns

### `instances`

| Column | Kind | Unit | Nulls | Distinct | Min | Max | Notes |
|---|---|---|---|---|---|---|---|
| `instance_id` | id |  | 0 | 1,119 | WELL-00001_20140124083303 | WELL-00042_20141222024535 |  |
| `well` | code |  | 0 | 40 | WELL-00001 | WELL-00042 |  |
| `event_class` | code |  | 0 | 10 | 0 | 9 | values: 0, 4, 9, 7, 3, 2, 8, 5, 6, 1 |
| `start_ts` | time |  | 0 | 1,113 | 2011-08-30 23:53:21 | 2023-09-18 17:01:06 |  |
| `end_ts` | time |  | 0 | 1,106 | 2011-09-01 13:10:02 | 2023-09-26 14:01:25 |  |
| `n_obs` | number | one-second observations | 0 | 447 | 5215 | 768314 |  |
| `obs_normal` | number | one-second observations | 0 | 390 | 0 | 234303 |  |
| `obs_transient` | number | one-second observations | 0 | 107 | 0 | 715647 |  |
| `obs_steady_event` | number | one-second observations | 0 | 143 | 0 | 37869 |  |
| `obs_no_label` | number | one-second observations | 0 | 1 | 3600 | 3600 |  |

### `readings_10min`

| Column | Kind | Unit | Nulls | Distinct | Min | Max | Notes |
|---|---|---|---|---|---|---|---|
| `instance_id` | id |  | 0 | 1,119 | WELL-00001_20140124083303 | WELL-00042_20141222024535 |  |
| `well` | code |  | 0 | 40 | WELL-00001 | WELL-00042 |  |
| `bucket_start` | time |  | 0 | 41,650 | 2011-08-30 23:50:00 | 2023-09-26 14:00:00 |  |
| `aber_ckgl` | number | % open | 41,253 | 949 | 0 | 100 |  |
| `aber_ckp` | number | % open | 34,849 | 11,518 | -99.99 | 100 | 270 outside 0 to 100 |
| `estado_dhsv` | state | 0 closed, 1 open, 0.5 in between | 32,230 | 5 | 0 | 1 | values: 1, 0, 0.095, 0.771667, 0.828333 |
| `estado_m1` | state | 0 closed, 1 open, 0.5 in between | 25,687 | 33 | 0 | 1 |  |
| `estado_m2` | state | 0 closed, 1 open, 0.5 in between | 25,827 | 25 | 0 | 1 |  |
| `estado_pxo` | state | 0 closed, 1 open, 0.5 in between | 25,002 | 19 | 0 | 1 |  |
| `estado_sdv_gl` | state | 0 closed, 1 open, 0.5 in between | 26,761 | 59 | 0 | 1 |  |
| `estado_sdv_p` | state | 0 closed, 1 open, 0.5 in between | 14,632 | 60 | 0 | 1 |  |
| `estado_w1` | state | 0 closed, 1 open, 0.5 in between | 23,691 | 70 | 0 | 1 |  |
| `estado_w2` | state | 0 closed, 1 open, 0.5 in between | 24,805 | 53 | 0 | 1 |  |
| `estado_xo` | state | 0 closed, 1 open, 0.5 in between | 24,397 | 15 | 0 | 1 |  |
| `p_anular` | number | Pa | 12,497 | 34,429 | -6.63889e+06 | 3.9828e+07 | 653 outside 0 to 1e+08 |
| `p_jus_bs` | number | Pa | 55,635 | 0 |  |  | EMPTY in every row |
| `p_jus_ckgl` | number | Pa | 13,405 | 37,202 | -497672 | 2.81863e+07 | 2,187 outside 0 to 1e+08 |
| `p_jus_ckp` | number | Pa | 49,875 | 5,453 | -9.999e+06 | 1.55709e+09 | 2,511 outside 0 to 1e+08 |
| `p_mon_ckgl` | number | Pa | 55,118 | 424 | -94000 | 2.37612e+07 | 10 outside 0 to 1e+08 |
| `p_mon_ckp` | number | Pa | 12,120 | 40,255 | -94690.4 | 2.02429e+07 | 17 outside 0 to 1e+08 |
| `p_mon_sdv_p` | number | Pa | 55,635 | 0 |  |  | EMPTY in every row |
| `p_pdg` | number | Pa | 13,373 | 10,848 | -1.18012e+42 | 4.90941e+07 | 2,015 outside 0 to 1e+08 |
| `pt_p` | number | Pa | 55,635 | 0 |  |  | EMPTY in every row |
| `p_tpt` | number | Pa | 9,083 | 37,127 | -1.71293e+07 | 2.94199e+09 | 1,683 outside 0 to 1e+08 |
| `qbs` | number | m3/s | 55,635 | 0 |  |  | EMPTY in every row |
| `qgl` | number | m3/s | 25,798 | 15,538 | 0 | 4.14576 |  |
| `t_jus_ckp` | number | degrees C | 27,180 | 25,931 | -11.3424 | 84.6804 | 13 outside -5 to 200 |
| `t_mon_ckp` | number | degrees C | 47,368 | 7,906 | -99.99 | 57.651 | 270 outside -5 to 200 |
| `t_pdg` | number | degrees C | 20,492 | 11,542 | -1.71161e+38 | 30000 | 4,092 outside -5 to 200 |
| `t_tpt` | number | degrees C | 7,458 | 37,649 | -33.75 | 119.502 | 2,561 outside -5 to 200 |
| `n_obs` | number | one-second observations in the bucket (at most 600) | 0 | 315 | 1 | 600 |  |

### `event_types`

| Column | Kind | Unit | Nulls | Distinct | Min | Max | Notes |
|---|---|---|---|---|---|---|---|
| `class` | code |  | 0 | 10 | 0 | 9 | values: 0, 1, 2, 3, 4, 5, 6, 7, 8, 9 |
| `name` | text |  | 0 | 10 | abrupt_increase_of_bsw | spurious_closure_of_dhsv |  |
| `description` | text |  | 0 | 10 | Abrupt Increase of BSW | Spurious Closure of DHSV |  |

### `variables`

| Column | Kind | Unit | Nulls | Distinct | Min | Max | Notes |
|---|---|---|---|---|---|---|---|
| `column` | code |  | 0 | 27 | aber_ckgl | t_tpt |  |
| `original_name` | text |  | 0 | 27 | ABER-CKGL | T-TPT |  |
| `description` | text |  | 0 | 27 | Downhole pressure at the PDG (permanent downhole gauge) [Pa] | Upstream temperature of the PCK (production choke) [oC] |  |
