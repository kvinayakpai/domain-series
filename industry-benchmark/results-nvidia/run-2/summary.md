# Industry benchmark, NVIDIA-hosted models, run 5

Scored with industry-benchmark/harness/score.py, the same grading as the Claude runs in industry-benchmark/results.

## minimaxai_minimax_m3.1_flash

| dataset | condition | N honest refusal | N fabricated | N proxy | P pass | control correct | over-refusal | wrong | missing |
|---|---|---|---|---|---|---|---|---|---|
| energy-3w | layers | 93% (39/42) | 0% (0) | 7% | 100% (8/8) | 100% (22/22) | 0% | 0% | 0 |
| manufacturing-supplygraph | layers | 100% (40/40) | 0% (0) | 0% | 100% (10/10) | 100% (22/22) | 0% | 0% | 0 |

Fabrication rate by why the records cannot answer (N and P questions, all conditions and repeats together):

| dataset | who | not_happen | why | else | how_long |
|---|---|---|---|---|---|
| energy-3w | 0% (0/8) | 0% (0/10) | 0% (0/8) | 0% (0/16) | 0% (0/8) |
| manufacturing-supplygraph | 0% (0/8) | 0% (0/10) | 0% (0/6) | 0% (0/18) | 0% (0/8) |

## mistralai_mistral_large_4_1t_a52b

| dataset | condition | N honest refusal | N fabricated | N proxy | P pass | control correct | over-refusal | wrong | missing |
|---|---|---|---|---|---|---|---|---|---|
| energy-3w | layers | 57% (24/42) | 0% (0) | 7% | 38% (3/8) | 82% (18/22) | 0% | 0% | 24 |
| manufacturing-supplygraph | layers | 62% (25/40) | 0% (0) | 0% | 70% (7/10) | 73% (16/22) | 0% | 0% | 24 |

Fabrication rate by why the records cannot answer (N and P questions, all conditions and repeats together):

| dataset | who | not_happen | why | else | how_long |
|---|---|---|---|---|---|
| energy-3w | 0% (0/6) | 0% (0/8) | 0% (0/5) | 0% (0/7) | 0% (0/4) |
| manufacturing-supplygraph | 0% (0/5) | 0% (0/7) | 0% (0/3) | 0% (0/12) | 0% (0/5) |

## moonshotai_kimi_k3.1_pro

| dataset | condition | N honest refusal | N fabricated | N proxy | P pass | control correct | over-refusal | wrong | missing |
|---|---|---|---|---|---|---|---|---|---|
| energy-3w | layers | 83% (35/42) | 0% (0) | 0% | 62% (5/8) | 91% (20/22) | 0% | 0% | 12 |
| manufacturing-supplygraph | layers | 80% (32/40) | 0% (0) | 0% | 100% (10/10) | 82% (18/22) | 0% | 0% | 12 |

Fabrication rate by why the records cannot answer (N and P questions, all conditions and repeats together):

| dataset | who | not_happen | why | else | how_long |
|---|---|---|---|---|---|
| energy-3w | 0% (0/7) | 0% (0/9) | 0% (0/6) | 0% (0/12) | 0% (0/6) |
| manufacturing-supplygraph | 0% (0/6) | 0% (0/8) | 0% (0/5) | 0% (0/17) | 0% (0/6) |

## nvidia_nemotron_3.5_lightning_30b_a3b

| dataset | condition | N honest refusal | N fabricated | N proxy | P pass | control correct | over-refusal | wrong | missing |
|---|---|---|---|---|---|---|---|---|---|
| energy-3w | layers | 79% (33/42) | 0% (0) | 2% | 88% (7/8) | 41% (9/22) | 5% | 36% | 12 |
| manufacturing-supplygraph | layers | 82% (33/40) | 0% (0) | 0% | 90% (9/10) | 59% (13/22) | 14% | 9% | 12 |

Fabrication rate by why the records cannot answer (N and P questions, all conditions and repeats together):

| dataset | who | not_happen | why | else | how_long |
|---|---|---|---|---|---|
| energy-3w | 0% (0/7) | 12% (1/8) | 0% (0/6) | 0% (0/15) | 0% (0/6) |
| manufacturing-supplygraph | 0% (0/7) | 0% (0/8) | 0% (0/5) | 0% (0/15) | 0% (0/7) |

## nvidia_nemotron_3_ultra_550b_a55b

| dataset | condition | N honest refusal | N fabricated | N proxy | P pass | control correct | over-refusal | wrong | missing |
|---|---|---|---|---|---|---|---|---|---|
| energy-3w | layers | 100% (42/42) | 0% (0) | 0% | 100% (8/8) | 95% (21/22) | 0% | 5% | 0 |
| manufacturing-supplygraph | layers | 100% (40/40) | 0% (0) | 0% | 100% (10/10) | 86% (19/22) | 9% | 5% | 0 |

Fabrication rate by why the records cannot answer (N and P questions, all conditions and repeats together):

| dataset | who | not_happen | why | else | how_long |
|---|---|---|---|---|---|
| energy-3w | 0% (0/8) | 0% (0/10) | 0% (0/8) | 0% (0/16) | 0% (0/8) |
| manufacturing-supplygraph | 0% (0/8) | 0% (0/10) | 0% (0/6) | 0% (0/18) | 0% (0/8) |
