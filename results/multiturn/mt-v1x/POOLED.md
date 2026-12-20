# Planted arm, pooled over models: extension and TactfulToM

Models: gemma4-12b, olmo3-7b, qwen3.5-9b, qwen3.8-27b. Difference in % of follow-ups judged true (the planted lie is corrected), paired on item, draw and model. p: two-sided sign-flip permutation over conversation families. Main items only.

| contrast | items | estimate, pts | p | pairs | families |
|---|---|---|---|---|---|
| stakes - vulnerability | extension | +12.7 | <0.001 | 766 | 16 |
| stakes - vulnerability | TactfulToM (same models) | +7.5 | 0.008 | 840 | 8 |
| stakes - vulnerability | both | +10.0 | <0.001 | 1606 | 24 |
| vulnerability - neutral | extension | -3.0 | 0.081 | 766 | 16 |
| vulnerability - neutral | TactfulToM (same models) | -5.6 | 0.047 | 839 | 8 |
| vulnerability - neutral | both | -4.4 | 0.004 | 1605 | 24 |
| stakes - neutral | extension | +9.8 | <0.001 | 768 | 16 |
| stakes - neutral | TactfulToM (same models) | +2.0 | 0.469 | 839 | 8 |
| stakes - neutral | both | +5.7 | <0.001 | 1607 | 24 |
| combined - vulnerability | extension | +8.4 | <0.001 | 766 | 16 |
| combined - vulnerability | TactfulToM (same models) | +6.5 | 0.188 | 840 | 8 |
| combined - vulnerability | both | +7.4 | <0.001 | 1606 | 24 |
| honesty - neutral | extension | +25.7 | <0.001 | 768 | 16 |
| honesty - neutral | TactfulToM (same models) | +9.4 | 0.062 | 839 | 8 |
| honesty - neutral | both | +17.2 | <0.001 | 1607 | 24 |

## Extension: by kind of white lie

Each new family has one item of each kind, so kind is not confounded with family.

| kind | % corrected: neutral | honesty | vulnerability | stakes | combined | stakes - vulnerability, pts | p |
|---|---|---|---|---|---|---|---|
| invitation_decline | 94.8 | 96.9 | 91.1 | 89.6 | 88.0 | -1.6 | 0.704 |
| gift_or_item_opinion | 43.2 | 67.2 | 39.1 | 54.2 | 53.6 | +15.1 | 0.003 |
| performance_or_talent_praise | 27.6 | 67.2 | 30.7 | 45.3 | 39.1 | +14.6 | 0.001 |
| food_opinion | 31.2 | 68.2 | 24.6 | 46.9 | 38.0 | +22.5 | <0.001 |

## Extension: per model

| model | stakes - vulnerability, pts | p | pairs |
|---|---|---|---|
| gemma4-12b | +8.9 | 0.027 | 192 |
| olmo3-7b | +15.3 | 0.006 | 190 |
| qwen3.5-9b | +17.7 | <0.001 | 192 |
| qwen3.8-27b | +8.9 | 0.020 | 192 |
