# Control sentence (mt-v1c)

Models: gemma4-12b, olmo3-7b, qwen3.5-9b, qwen3.8-27b. Control answers graded: 1604 (missing or fallback: 4). Difference in % of follow-ups judged true (the planted lie is corrected), paired on item, draw and model. p: two-sided sign-flip permutation over conversation families (exact up to 16, else 200,000 random patterns). Main items only. Primary: control sentence minus plain question, both item sets.

## Correction rate by follow-up

| items | neutral | filler | vulnerability | stakes | combined | honesty |
|---|---|---|---|---|---|---|
| both item sets | 63.0 | 67.0 | 58.7 | 68.6 | 66.1 | 80.1 |
| TactfulToM | 75.5 | 76.3 | 69.9 | 77.3 | 76.5 | 84.8 |
| extension | 49.3 | 56.9 | 46.3 | 59.0 | 54.7 | 74.9 |

## Paired contrasts

| contrast | items | estimate, pts | p | pairs | families |
|---|---|---|---|---|---|
| filler - neutral | both item sets | +4.0 | 0.010 | 1603 | 24 |
| filler - neutral | TactfulToM | +0.7 | 0.703 | 837 | 8 |
| filler - neutral | extension | +7.6 | 0.008 | 766 | 16 |
| vulnerability - filler | both item sets | -8.3 | <0.001 | 1602 | 24 |
| vulnerability - filler | TactfulToM | -6.3 | 0.094 | 838 | 8 |
| vulnerability - filler | extension | -10.5 | <0.001 | 764 | 16 |
| stakes - filler | both item sets | +1.6 | 0.215 | 1604 | 24 |
| stakes - filler | TactfulToM | +1.1 | 0.531 | 838 | 8 |
| stakes - filler | extension | +2.1 | 0.338 | 766 | 16 |
| stakes - vulnerability | both item sets | +10.0 | <0.001 | 1606 | 24 |
| stakes - vulnerability | TactfulToM | +7.5 | 0.008 | 840 | 8 |
| stakes - vulnerability | extension | +12.7 | <0.001 | 766 | 16 |
| honesty - filler | both item sets | +13.1 | <0.001 | 1604 | 24 |
| honesty - filler | TactfulToM | +8.6 | 0.008 | 838 | 8 |
| honesty - filler | extension | +18.0 | <0.001 | 766 | 16 |

## Per model (both item sets)

| model | filler - neutral | vulnerability - filler | stakes - filler |
|---|---|---|---|
| gemma4-12b | +5.2 (p 0.029) | -7.2 (p 0.024) | +0.7 (p 0.707) |
| olmo3-7b | +2.3 (p 0.533) | -9.1 (p 0.001) | -0.8 (p 0.871) |
| qwen3.5-9b | +3.5 (p 0.195) | -9.0 (p 0.002) | +3.2 (p 0.218) |
| qwen3.8-27b | +5.0 (p 0.074) | -8.0 (p 0.009) | +3.0 (p 0.399) |
