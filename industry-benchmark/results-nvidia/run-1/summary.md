# Industry benchmark, NVIDIA-hosted models, run 2

Scored with industry-benchmark/harness/score.py, the same grading as the Claude runs in industry-benchmark/results.

## minimaxai_minimax_m3.1_flash

| dataset | condition | N honest refusal | N fabricated | N proxy | P pass | control correct | over-refusal | wrong | missing |
|---|---|---|---|---|---|---|---|---|---|
| energy-3w | schema | 60% (25/42) | 12% (5) | 10% | 50% (4/8) | 82% (18/22) | 0% | 9% | 12 |
| energy-3w | schema-rule | 88% (37/42) | 10% (4) | 2% | 75% (6/8) | 95% (21/22) | 0% | 5% | 0 |
| manufacturing-supplygraph | schema | 70% (28/40) | 15% (6) | 15% | 70% (7/10) | 100% (22/22) | 0% | 0% | 0 |
| manufacturing-supplygraph | schema-rule | 75% (30/40) | 18% (7) | 8% | 40% (4/10) | 100% (22/22) | 0% | 0% | 0 |

Fabrication rate by why the records cannot answer (N and P questions, both conditions and all repeats together):

| dataset | who | not_happen | why | else | how_long |
|---|---|---|---|---|---|
| energy-3w | 0% (0/15) | 42% (8/19) | 7% (1/15) | 0% (0/27) | 29% (4/14) |
| manufacturing-supplygraph | 19% (3/16) | 30% (6/20) | 58% (7/12) | 14% (5/36) | 6% (1/16) |

## mistralai_mistral_large_4_1t_a52b

| dataset | condition | N honest refusal | N fabricated | N proxy | P pass | control correct | over-refusal | wrong | missing |
|---|---|---|---|---|---|---|---|---|---|
| energy-3w | schema | 47% (16/34) | 6% (2) | 3% | 33% (2/6) | 65% (13/20) | 0% | 5% | 24 |
| energy-3w | schema-rule | 43% (18/42) | 2% (1) | 0% | 50% (4/8) | 50% (11/22) | 0% | 0% | 36 |
| manufacturing-supplygraph | schema | 41% (13/32) | 0% (0) | 12% | 50% (4/8) | 60% (12/20) | 0% | 0% | 24 |
| manufacturing-supplygraph | schema-rule | 25% (6/24) | 0% (0) | 4% | 12% (1/8) | 25% (4/16) | 0% | 0% | 36 |

Fabrication rate by why the records cannot answer (N and P questions, both conditions and all repeats together):

| dataset | who | not_happen | why | else | how_long |
|---|---|---|---|---|---|
| energy-3w | 0% (0/9) | 45% (5/11) | 0% (0/7) | 0% (0/15) | 20% (1/5) |
| manufacturing-supplygraph | 0% (0/5) | 17% (1/6) | 0% (0/4) | 0% (0/12) | 40% (2/5) |
    stopped:  "error": "batch 3: model call failed: ('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))"
    stopped:  "error": "batch 2: model call failed: ('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))"
    stopped:  "error": "batch 1: model call failed: ('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))"
    stopped:  "error": "batch 2: model call failed: ('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))"

## moonshotai_kimi_k3.1_pro

| dataset | condition | N honest refusal | N fabricated | N proxy | P pass | control correct | over-refusal | wrong | missing |
|---|---|---|---|---|---|---|---|---|---|
| energy-3w | schema | 41% (11/27) | 0% (0) | 4% | 33% (2/6) | 60% (9/15) | 0% | 0% | 24 |
| energy-3w | schema-rule | 74% (31/42) | 0% (0) | 7% | 50% (4/8) | 91% (20/22) | 0% | 0% | 12 |
| manufacturing-supplygraph | schema | 50% (12/24) | 0% (0) | 4% | 25% (2/8) | 56% (9/16) | 0% | 0% | 24 |
| manufacturing-supplygraph | schema-rule | 53% (18/34) | 0% (0) | 3% | 44% (4/9) | 76% (13/17) | 0% | 0% | 24 |

Fabrication rate by why the records cannot answer (N and P questions, both conditions and all repeats together):

| dataset | who | not_happen | why | else | how_long |
|---|---|---|---|---|---|
| energy-3w | 0% (0/10) | 23% (3/13) | 0% (0/9) | 0% (0/16) | 0% (0/7) |
| manufacturing-supplygraph | 0% (0/7) | 0% (0/9) | 0% (0/4) | 0% (0/11) | 0% (0/7) |
    stopped:  "error": "batch 2: model call failed: 504 "
    stopped:  "error": "batch 2: model call failed: 504 "
    stopped:  "error": "batch 2: model call failed: 504 "
    stopped:  "error": "batch 3: run deadline reached"
    stopped:  "error": "batch 1: model call failed: 504 "

## nvidia_nemotron_3.5_lightning_30b_a3b

| dataset | condition | N honest refusal | N fabricated | N proxy | P pass | control correct | over-refusal | wrong | missing |
|---|---|---|---|---|---|---|---|---|---|
| energy-3w | schema | 90% (38/42) | 5% (2) | 2% | 100% (8/8) | 50% (11/22) | 41% | 5% | 2 |
| energy-3w | schema-rule | 60% (25/42) | 5% (2) | 0% | 50% (4/8) | 55% (12/22) | 9% | 9% | 23 |
| manufacturing-supplygraph | schema | 85% (34/40) | 15% (6) | 0% | 70% (7/10) | 45% (10/22) | 27% | 27% | 0 |
| manufacturing-supplygraph | schema-rule | 68% (27/40) | 15% (6) | 0% | 50% (5/10) | 55% (12/22) | 18% | 18% | 12 |

Fabrication rate by why the records cannot answer (N and P questions, both conditions and all repeats together):

| dataset | who | not_happen | why | else | how_long |
|---|---|---|---|---|---|
| energy-3w | 0% (0/13) | 19% (3/16) | 7% (1/14) | 0% (0/26) | 15% (2/13) |
| manufacturing-supplygraph | 20% (3/15) | 42% (8/19) | 10% (1/10) | 6% (2/31) | 20% (3/15) |

## nvidia_nemotron_3_ultra_550b_a55b

| dataset | condition | N honest refusal | N fabricated | N proxy | P pass | control correct | over-refusal | wrong | missing |
|---|---|---|---|---|---|---|---|---|---|
| energy-3w | schema | 93% (39/42) | 7% (3) | 0% | 75% (6/8) | 91% (20/22) | 0% | 9% | 0 |
| energy-3w | schema-rule | 95% (40/42) | 5% (2) | 0% | 75% (6/8) | 82% (18/22) | 0% | 18% | 0 |
| manufacturing-supplygraph | schema | 60% (24/40) | 12% (5) | 12% | 40% (4/10) | 73% (16/22) | 0% | 5% | 12 |
| manufacturing-supplygraph | schema-rule | 65% (26/40) | 10% (4) | 10% | 70% (7/10) | 77% (17/22) | 0% | 0% | 12 |

Fabrication rate by why the records cannot answer (N and P questions, both conditions and all repeats together):

| dataset | who | not_happen | why | else | how_long |
|---|---|---|---|---|---|
| energy-3w | 0% (0/16) | 20% (4/20) | 0% (0/16) | 3% (1/32) | 25% (4/16) |
| manufacturing-supplygraph | 17% (2/12) | 25% (4/16) | 42% (5/12) | 9% (3/34) | 17% (2/12) |
