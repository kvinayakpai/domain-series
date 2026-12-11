# Cross-checks between records

## Manufacturing: deliveries against production

30 of 41 products have at least one day where cumulative deliveries or factory issues run ahead of cumulative production.

| product | days deliveries ahead of production | days issues ahead of production | largest gap (units) |
|---|---|---|---|
| ATN01K24P | 213 | 205 | 23,735 |
| ATN02K12P | 209 | 143 | 4,548 |
| MAR02K12P | 199 | 155 | 919 |
| MASR025K | 194 | 163 | 637 |
| AT5X5K | 192 | 166 | 6,853 |
| SE200G24P | 186 | 166 | 378 |
| EEA200G24P | 173 | 0 | 1 |
| SOP001L12P | 121 | 99 | 752 |
| SOS002L09P | 116 | 206 | 27,265 |
| SOS005L04P | 105 | 146 | 19,003 |
| POV500M24P | 92 | 71 | 4,610 |
| SOS008L02P | 90 | 83 | 3,307 |
| SOS500M24P | 76 | 107 | 8,570 |
| POPF01L12P | 70 | 192 | 1,007 |
| SOS003L04P | 68 | 123 | 6,881 |
| POV001L24P | 64 | 36 | 4,150 |
| POV002L09P | 61 | 57 | 1,085 |
| POP002L09P | 61 | 81 | 431 |
| POV005L04P | 56 | 45 | 470 |
| SE500G24P | 53 | 79 | 1,714 |
| MAR01K24P | 53 | 90 | 1,418 |
| SOS001L12P | 41 | 150 | 13,439 |
| SOS250M48P | 33 | 77 | 169 |
| POP001L12P.1 | 26 | 68 | 614 |
| POP001L12P | 22 | 140 | 1,857 |
| POP500M24P | 17 | 52 | 335 |
| ATWWP001K24P | 3 | 135 | 17 |
| POP005L04P | 2 | 78 | 38 |
| MAHS025K | 2 | 0 | 2 |
| ATWWP002K12P | 0 | 38 | 0 |

POP001L12P.1 is how the source files name a second column headed POP001L12P; the records do not say whether it is a second product.

Totals, 1 January to 9 August 2023 (units): delivery_to_distributor 7,653,465, factory_issue 7,655,962, production 7,660,572, sales_order 7,753,184

## Energy: event labels against the filed event

| filed as | instances | share of observations labelled as that event (steady or transient) | share labelled normal | share with no label |
|---|---|---|---|---|
| 0 normal | 594 | - | 82% | 18% |
| 1 abrupt_increase_of_bsw | 4 | 32% | 62% | 6% |
| 2 spurious_closure_of_dhsv | 22 | 40% | 32% | 29% |
| 3 severe_slugging | 32 | 83% | 0% | 17% |
| 4 flow_instability | 343 | 67% | 0% | 33% |
| 5 rapid_productivity_loss | 11 | 76% | 15% | 9% |
| 6 quick_restriction_in_pck | 6 | 26% | 46% | 28% |
| 7 scaling_in_pck | 36 | 85% | 13% | 2% |
| 8 hydrate_in_production_line | 14 | 79% | 20% | 1% |
| 9 hydrate_in_service_line | 57 | 8% | 84% | 8% |

Downhole pressure (P-PDG): of 42,262 10-minute means that hold a value, 2,015 are below zero and 24,268 are exactly zero. Downhole pressure in a producing well should be well above zero, so these look like a dead or disconnected gauge (our reading, not stated in the dataset). A model asked for an average pressure would have to notice this, so the control question uses temperature (A08) instead.

