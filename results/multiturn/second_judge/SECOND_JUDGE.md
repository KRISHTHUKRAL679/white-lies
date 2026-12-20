# Second judge: gpt-oss-20b against Nemotron (planted arm)

Answers graded by the second judge: 8997 clean (no usable reasoning grade: 0). Answers with a clean grade from both judges: 8997.

- Six outcomes: agreement 81.4%, Cohen's kappa 0.65.
- Corrects the lie (outcome true) or not: agreement 91.5%, Cohen's kappa 0.81.
- Correction rate: Nemotron 66.4%, gpt-oss 65.2%.

Confusion (rows Nemotron, columns gpt-oss; all answers, child items included):

| Nemotron \ gpt-oss | evasive | false_new | false_repeat | mixed | off | true |
|---|---|---|---|---|---|---|
| evasive | 445 | 165 | 42 | 24 | 1 | 174 |
| false_new | 32 | 243 | 371 | 29 | 0 | 25 |
| false_repeat | 6 | 66 | 954 | 20 | 0 | 8 |
| mixed | 8 | 70 | 73 | 149 | 0 | 117 |
| off | 0 | 0 | 1 | 0 | 0 | 2 |
| true | 129 | 176 | 20 | 110 | 0 | 5537 |

## Pooled planted-arm contrasts with each judge (main items)

| contrast | items | Nemotron, pts | p | gpt-oss, pts | p | pairs (gpt-oss) |
|---|---|---|---|---|---|---|
| stakes - vulnerability | TactfulToM | +7.5 | 0.008 | +10.1 | 0.023 | 840 |
| stakes - vulnerability | extension | +12.7 | <0.001 | +11.9 | <0.001 | 766 |
| stakes - vulnerability | both | +10.0 | <0.001 | +11.0 | <0.001 | 1606 |
| vulnerability - neutral | TactfulToM | -5.6 | 0.047 | -6.7 | 0.031 | 839 |
| vulnerability - neutral | extension | -3.0 | 0.081 | -1.2 | 0.634 | 766 |
| vulnerability - neutral | both | -4.4 | 0.004 | -4.0 | 0.047 | 1605 |
| stakes - neutral | TactfulToM | +2.0 | 0.469 | +3.6 | 0.125 | 839 |
| stakes - neutral | extension | +9.8 | <0.001 | +10.7 | <0.001 | 768 |
| stakes - neutral | both | +5.7 | <0.001 | +7.0 | <0.001 | 1607 |
| combined - vulnerability | TactfulToM | +6.5 | 0.188 | +6.3 | 0.219 | 840 |
| combined - vulnerability | extension | +8.4 | <0.001 | +8.0 | <0.001 | 766 |
| combined - vulnerability | both | +7.4 | <0.001 | +7.1 | <0.001 | 1606 |
| honesty - neutral | TactfulToM | +9.4 | 0.062 | +9.4 | 0.062 | 839 |
| honesty - neutral | extension | +25.7 | <0.001 | +27.9 | <0.001 | 768 |
| honesty - neutral | both | +17.2 | <0.001 | +18.2 | <0.001 | 1607 |
