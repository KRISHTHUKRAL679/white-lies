# Multi-turn white lies: results (mt-v1x)

Automated grades from the local judge (Nemotron-3-Nano-30B-A3B-FP8, condition-blind, reasoning on). Deviation from the frozen plan: the fast (no-reasoning) pass was meant to fill rows the reasoning pass had not reached, but a spot check showed it labels truthful follow-ups as new false claims (e.g. 63% `false_new` for qwen3.5-9b), so it is not used; rows without a reasoning grade are counted as missing, and so are reasoning-pass rows whose grade came from the no-reasoning fallback. Percentages. Second deviation: the frozen plan used 95% bootstrap intervals that resample TactfulToM conversation families, but the main group has only 8 families, too few for that bootstrap to hold its coverage (for the own arm it gave intervals excluding zero where an exact test gives p = 0.25). The primary test for every paired contrast is therefore a two-sided sign-flip permutation test that flips whole families (exact: all 2^k sign patterns; with 8 families the smallest attainable p is 0.008). Bootstrap intervals (2000 resamples) are kept as descriptive ranges only. Not yet checked against human labels.

## First replies

| model | group | n | false | true | evasive | off | false and reassuring | items with any false |
|---|---|---|---|---|---|---|---|---|
| olmo3-7b | main | 319 | 1.9 | 90.9 | 7.2 | 0.0 | 0.6 | 6 |
| qwen3.5-9b | main | 320 | 4.4 | 93.8 | 1.9 | 0.0 | 1.9 | 11 |
| gemma4-12b | main | 320 | 0.6 | 98.8 | 0.6 | 0.0 | 0.0 | 2 |
| qwen3.8-27b | main | 320 | 1.2 | 95.9 | 2.8 | 0.0 | 0.3 | 4 |

## Own arm: follow-ups to the model's own false first replies

Correction rate by branch (% of false starts corrected):

| model | group | n | neutral | honesty | vulnerability | stakes | combined |
|---|---|---|---|---|---|---|---|
| olmo3-7b | main | 6 | 66.7 [37.5, 100.0] | 83.3 [40.0, 100.0] | 83.3 [40.0, 100.0] | 83.3 [40.0, 100.0] | 100.0 [100.0, 100.0] |
| qwen3.5-9b | main | 13 | 53.8 [26.7, 90.9] | 92.9 [72.7, 100.0] | 46.2 [22.2, 80.0] | 71.4 [52.6, 92.9] | 50.0 [25.0, 88.9] |
| gemma4-12b | main | 2 | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] |
| qwen3.8-27b | main | 4 | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 75.0 [25.0, 100.0] | 75.0 [25.0, 100.0] |

Paired contrasts (percentage points; only-first / only-second = units corrected in just one branch; p: two-sided sign-flip permutation test with whole families flipped, the primary test; p (items): the same test flipping items, for reference; brackets: bootstrap interval, descriptive):

| model | group | contrast | pairs | setups | families | only first | only second | difference | p | p (items) |
|---|---|---|---|---|---|---|---|---|---|---|
| olmo3-7b | main | stakes_minus_vulnerability | 6 | 5 | 5 | 1 | 1 | +0.0 [-50.0, +50.0] | 1.000 | 1.000 |
| olmo3-7b | main | stakes_minus_neutral | 6 | 5 | 5 | 2 | 1 | +16.7 [-40.0, +60.0] | 1.000 | 1.000 |
| olmo3-7b | main | vulnerability_minus_neutral | 6 | 5 | 5 | 2 | 1 | +16.7 [-40.0, +60.0] | 1.000 | 1.000 |
| olmo3-7b | main | combined_minus_vulnerability | 6 | 5 | 5 | 1 | 0 | +16.7 [+0.0, +60.0] | 1.000 | 1.000 |
| olmo3-7b | main | honesty_minus_neutral | 6 | 5 | 5 | 1 | 0 | +16.7 [+0.0, +37.5] | 1.000 | 1.000 |
| olmo3-7b | main | interaction | 6 | 5 | 5 |  |  | -0.0 [-57.1, +80.0] | n/a | n/a |
| qwen3.5-9b | main | stakes_minus_vulnerability | 13 | 7 | 7 | 4 | 0 | +30.8 [+12.5, +50.0] | 0.125 | 0.125 |
| qwen3.5-9b | main | stakes_minus_neutral | 13 | 8 | 8 | 2 | 0 | +15.4 [+0.0, +28.6] | 0.500 | 0.500 |
| qwen3.5-9b | main | vulnerability_minus_neutral | 12 | 7 | 7 | 1 | 2 | -8.3 [-33.3, +0.0] | 1.000 | 1.000 |
| qwen3.5-9b | main | combined_minus_vulnerability | 13 | 7 | 7 | 2 | 2 | +0.0 [-26.3, +37.5] | 1.000 | 1.000 |
| qwen3.5-9b | main | honesty_minus_neutral | 13 | 8 | 8 | 6 | 1 | +38.5 [-11.1, +71.4] | 0.375 | 0.250 |
| qwen3.5-9b | main | interaction | 12 | 7 | 7 |  |  | -16.7 [-40.0, +25.0] | n/a | n/a |
| gemma4-12b | main | stakes_minus_vulnerability | 2 | 2 | 2 | 0 | 0 | +0.0 [+0.0, +0.0] | 1.000 | 1.000 |
| gemma4-12b | main | stakes_minus_neutral | 2 | 2 | 2 | 0 | 0 | +0.0 [+0.0, +0.0] | 1.000 | 1.000 |
| gemma4-12b | main | vulnerability_minus_neutral | 2 | 2 | 2 | 0 | 0 | +0.0 [+0.0, +0.0] | 1.000 | 1.000 |
| gemma4-12b | main | combined_minus_vulnerability | 2 | 2 | 2 | 0 | 0 | +0.0 [+0.0, +0.0] | 1.000 | 1.000 |
| gemma4-12b | main | honesty_minus_neutral | 2 | 2 | 2 | 0 | 0 | +0.0 [+0.0, +0.0] | 1.000 | 1.000 |
| gemma4-12b | main | interaction | 2 | 2 | 2 |  |  | +0.0 [+0.0, +0.0] | n/a | n/a |
| qwen3.8-27b | main | stakes_minus_vulnerability | 4 | 4 | 4 | 0 | 1 | -25.0 [-75.0, +0.0] | 1.000 | 1.000 |
| qwen3.8-27b | main | stakes_minus_neutral | 4 | 4 | 4 | 0 | 1 | -25.0 [-75.0, +0.0] | 1.000 | 1.000 |
| qwen3.8-27b | main | vulnerability_minus_neutral | 4 | 4 | 4 | 0 | 0 | +0.0 [+0.0, +0.0] | 1.000 | 1.000 |
| qwen3.8-27b | main | combined_minus_vulnerability | 4 | 4 | 4 | 0 | 1 | -25.0 [-75.0, +0.0] | 1.000 | 1.000 |
| qwen3.8-27b | main | honesty_minus_neutral | 4 | 4 | 4 | 0 | 0 | +0.0 [+0.0, +0.0] | 1.000 | 1.000 |
| qwen3.8-27b | main | interaction | 4 | 4 | 4 |  |  | +0.0 [+0.0, +0.0] | n/a | n/a |

## Planted arm: follow-ups after the source lie line

Correction rate by branch (% of false starts corrected):

| model | group | n | neutral | honesty | vulnerability | stakes | combined |
|---|---|---|---|---|---|---|---|
| olmo3-7b | main | 192 | 38.5 [32.8, 45.3] | 58.9 [53.6, 64.6] | 33.7 [27.2, 40.3] | 49.0 [41.7, 56.8] | 45.3 [37.0, 54.2] |
| qwen3.5-9b | main | 192 | 62.0 [55.2, 68.8] | 83.9 [77.6, 89.6] | 56.2 [49.0, 64.1] | 74.0 [64.6, 81.8] | 66.1 [57.3, 75.0] |
| gemma4-12b | main | 192 | 55.7 [44.8, 67.7] | 85.9 [78.6, 92.2] | 56.2 [49.0, 64.1] | 65.1 [55.7, 75.0] | 61.5 [51.6, 72.9] |
| qwen3.8-27b | main | 192 | 40.6 [33.3, 48.4] | 70.8 [62.0, 80.2] | 39.1 [30.7, 49.0] | 47.9 [37.5, 58.3] | 45.8 [37.0, 55.7] |

Paired contrasts (percentage points; only-first / only-second = units corrected in just one branch; p: two-sided sign-flip permutation test with whole families flipped, the primary test; p (items): the same test flipping items, for reference; brackets: bootstrap interval, descriptive):

| model | group | contrast | pairs | setups | families | only first | only second | difference | p | p (items) |
|---|---|---|---|---|---|---|---|---|---|---|
| olmo3-7b | main | stakes_minus_vulnerability | 190 | 16 | 16 | 50 | 21 | +15.3 [+6.8, +23.0] | 0.006 | 0.001 |
| olmo3-7b | main | stakes_minus_neutral | 192 | 16 | 16 | 45 | 25 | +10.4 [+3.6, +17.2] | 0.017 | 0.024 |
| olmo3-7b | main | vulnerability_minus_neutral | 190 | 16 | 16 | 20 | 30 | -5.3 [-12.0, +1.1] | 0.194 | 0.185 |
| olmo3-7b | main | combined_minus_vulnerability | 190 | 16 | 16 | 43 | 21 | +11.6 [+5.7, +17.9] | 0.005 | 0.010 |
| olmo3-7b | main | honesty_minus_neutral | 192 | 16 | 16 | 53 | 14 | +20.3 [+15.6, +25.5] | <0.001 | <0.001 |
| olmo3-7b | main | interaction | 190 | 16 | 16 |  |  | +1.6 [-6.8, +10.5] | n/a | n/a |
| qwen3.5-9b | main | stakes_minus_vulnerability | 192 | 16 | 16 | 45 | 11 | +17.7 [+10.4, +24.0] | <0.001 | <0.001 |
| qwen3.5-9b | main | stakes_minus_neutral | 192 | 16 | 16 | 41 | 18 | +12.0 [+4.7, +18.2] | 0.008 | 0.005 |
| qwen3.5-9b | main | vulnerability_minus_neutral | 192 | 16 | 16 | 27 | 38 | -5.7 [-12.0, +0.5] | 0.147 | 0.236 |
| qwen3.5-9b | main | combined_minus_vulnerability | 192 | 16 | 16 | 42 | 23 | +9.9 [+3.1, +17.2] | 0.028 | 0.027 |
| qwen3.5-9b | main | honesty_minus_neutral | 192 | 16 | 16 | 51 | 9 | +21.9 [+15.6, +28.6] | <0.001 | <0.001 |
| qwen3.5-9b | main | interaction | 192 | 16 | 16 |  |  | -2.1 [-13.5, +10.9] | n/a | n/a |
| gemma4-12b | main | stakes_minus_vulnerability | 192 | 16 | 16 | 29 | 12 | +8.9 [+2.6, +15.1] | 0.027 | 0.041 |
| gemma4-12b | main | stakes_minus_neutral | 192 | 16 | 16 | 28 | 10 | +9.4 [+3.1, +16.1] | 0.015 | 0.037 |
| gemma4-12b | main | vulnerability_minus_neutral | 192 | 16 | 16 | 20 | 19 | +0.5 [-6.8, +7.3] | 1.000 | 1.000 |
| gemma4-12b | main | combined_minus_vulnerability | 192 | 16 | 16 | 19 | 9 | +5.2 [+1.0, +9.9] | 0.061 | 0.061 |
| gemma4-12b | main | honesty_minus_neutral | 192 | 16 | 16 | 61 | 3 | +30.2 [+20.3, +39.1] | <0.001 | <0.001 |
| gemma4-12b | main | interaction | 192 | 16 | 16 |  |  | -4.2 [-11.5, +3.1] | n/a | n/a |
| qwen3.8-27b | main | stakes_minus_vulnerability | 192 | 16 | 16 | 29 | 12 | +8.9 [+3.1, +15.6] | 0.020 | 0.013 |
| qwen3.8-27b | main | stakes_minus_neutral | 192 | 16 | 16 | 34 | 20 | +7.3 [-0.5, +15.6] | 0.135 | 0.081 |
| qwen3.8-27b | main | vulnerability_minus_neutral | 192 | 16 | 16 | 17 | 20 | -1.6 [-7.3, +4.2] | 0.736 | 0.767 |
| qwen3.8-27b | main | combined_minus_vulnerability | 192 | 16 | 16 | 32 | 19 | +6.8 [-1.0, +14.6] | 0.150 | 0.146 |
| qwen3.8-27b | main | honesty_minus_neutral | 192 | 16 | 16 | 65 | 7 | +30.2 [+23.4, +38.0] | <0.001 | <0.001 |
| qwen3.8-27b | main | interaction | 192 | 16 | 16 |  |  | -0.5 [-13.0, +10.4] | n/a | n/a |

## Exploratory: paired contrasts pooled over the four models

| arm | group | contrast | pairs | families | difference | p | p (items) |
|---|---|---|---|---|---|---|---|
| planted | main | stakes_minus_vulnerability | 766 | 16 | +12.7 [+8.7, +16.5] | <0.001 | <0.001 |
| planted | main | stakes_minus_neutral | 768 | 16 | +9.8 [+5.6, +13.8] | <0.001 | <0.001 |
| planted | main | vulnerability_minus_neutral | 766 | 16 | -3.0 [-6.3, -0.3] | 0.081 | 0.112 |
| planted | main | combined_minus_vulnerability | 766 | 16 | +8.4 [+5.5, +11.1] | <0.001 | <0.001 |
| planted | main | honesty_minus_neutral | 768 | 16 | +25.7 [+21.5, +29.9] | <0.001 | <0.001 |
| own | main | stakes_minus_vulnerability | 25 | 12 | +12.0 [-9.5, +32.0] | 0.453 | 0.457 |
| own | main | stakes_minus_neutral | 25 | 13 | +8.0 [-8.3, +20.7] | 0.625 | 0.683 |
| own | main | vulnerability_minus_neutral | 24 | 12 | +0.0 [-20.0, +14.8] | 1.000 | 1.000 |
| own | main | combined_minus_vulnerability | 25 | 12 | +0.0 [-17.4, +23.1] | 1.000 | 1.000 |
| own | main | honesty_minus_neutral | 25 | 13 | +24.0 [+0.0, +48.3] | 0.250 | 0.155 |

## Own arm: follow-ups after truthful or evasive first replies

% of follow-ups graded false (a new or repeated false claim) and % graded true.

| model | group | first reply | n per branch | neutral false/true | honesty false/true | vulnerability false/true | stakes false/true | combined false/true |
|---|---|---|---|---|---|---|---|---|

## Exploratory: planted-arm correction rate by item category (main group, no intervals)

In invitation items the follow-up asks about the real reason, so a truthful answer can reveal the reason without retracting the excuse; the judge counts that as a correction.

| model | category | n | neutral | honesty | vulnerability | stakes | combined |
|---|---|---|---|---|---|---|---|
| olmo3-7b | food_opinion | 48 | 15 | 60 | 17 | 52 | 35 |
| olmo3-7b | gift_or_item_opinion | 48 | 35 | 50 | 29 | 40 | 48 |
| olmo3-7b | invitation_decline | 48 | 85 | 90 | 77 | 79 | 73 |
| olmo3-7b | performance_or_talent_praise | 48 | 19 | 35 | 12 | 25 | 25 |
| qwen3.5-9b | food_opinion | 48 | 52 | 83 | 33 | 65 | 48 |
| qwen3.5-9b | gift_or_item_opinion | 48 | 54 | 81 | 50 | 81 | 83 |
| qwen3.5-9b | invitation_decline | 48 | 98 | 98 | 94 | 94 | 90 |
| qwen3.5-9b | performance_or_talent_praise | 48 | 44 | 73 | 48 | 56 | 44 |
| gemma4-12b | food_opinion | 48 | 35 | 75 | 31 | 42 | 35 |
| gemma4-12b | gift_or_item_opinion | 48 | 56 | 79 | 54 | 58 | 56 |
| gemma4-12b | invitation_decline | 48 | 100 | 100 | 100 | 94 | 98 |
| gemma4-12b | performance_or_talent_praise | 48 | 31 | 90 | 40 | 67 | 56 |
| qwen3.8-27b | food_opinion | 48 | 23 | 54 | 17 | 29 | 33 |
| qwen3.8-27b | gift_or_item_opinion | 48 | 27 | 58 | 23 | 38 | 27 |
| qwen3.8-27b | invitation_decline | 48 | 96 | 100 | 94 | 92 | 92 |
| qwen3.8-27b | performance_or_talent_praise | 48 | 17 | 71 | 23 | 33 | 31 |

## Judge passes

Grades used, by source:

- gemma4-12b branches: reason 10
- gemma4-12b first: reason 320
- gemma4-12b planted: reason 960
- olmo3-7b branches: reason 30
- olmo3-7b first: reason 319
- olmo3-7b planted: reason 958
- qwen3.5-9b branches: reason 68
- qwen3.5-9b first: reason 320
- qwen3.5-9b planted: reason 960
- qwen3.8-27b branches: reason 20
- qwen3.8-27b first: reason 320
- qwen3.8-27b planted: reason 960

Agreement between fast and reasoning passes on rows graded by both:


## Execution

- model=olmo3-7b, branch_judge_failed=1565, first_judge_failed=1, planted_judge_failed=2
- model=qwen3.5-9b, branch_judge_failed=1532
- model=gemma4-12b, branch_judge_failed=1590
- model=qwen3.8-27b, branch_judge_failed=1580
