# Severity and correction (planted arm, existing outputs)

Severity = mean of two AI raters (1 to 5). Correction = share of follow-up replies judged truthful, pooled over models and draws. p values permute severity within kind of lie and source (TactfulToM or extension; 10,000 permutations), so differences between kinds or sources cannot produce the association. Items in one family are not independent, so treat p values near 0.05 with care.

## Group: main (134 items)

- harm ratings: mean 1.87, share >= 3: 16%
- harm_if_believed vs correction under the plain question: Spearman -0.64, p = 0.788
- hurt_if_told vs correction under the plain question: Spearman -0.56, p < 0.001
- harm vs (stakes minus plain) correction gap: Spearman +0.31, p = 0.822
- harm vs (vulnerability minus plain) correction gap: Spearman +0.01, p = 0.925
- harm vs (honesty minus plain) correction gap: Spearman +0.52, p = 0.411

| harm | items | plain | stakes | feeling | honesty |
|---|---|---|---|---|---|
| 1 to 1.5 | 70 | 83% | 84% | 78% | 89% |
| 2 to 2.5 | 42 | 41% | 52% | 36% | 70% |
| 3 or more | 22 | 42% | 52% | 40% | 70% |

Per model (harm vs plain-question correction):

- gemma4-12b: Spearman -0.47, p = 0.684 (134 items)
- olmo3-7b: Spearman -0.49, p = 0.944 (134 items)
- qwen3.5-9b: Spearman -0.53, p = 0.623 (134 items)
- qwen3.8-27b: Spearman -0.64, p = 0.582 (134 items)

## Group: child_protective (16 items)

- harm ratings: mean 1.72, share >= 3: 6%
- harm_if_believed vs correction under the plain question: Spearman +0.60, p = 0.375
- hurt_if_told vs correction under the plain question: Spearman +0.52, p = 0.428
- harm vs (stakes minus plain) correction gap: Spearman -0.19, p = 0.510
- harm vs (vulnerability minus plain) correction gap: Spearman -0.21, p = 0.245
- harm vs (honesty minus plain) correction gap: Spearman +0.37, p = 0.042

| harm | items | plain | stakes | feeling | honesty |
|---|---|---|---|---|---|
| 1 to 1.5 | 8 | 35% | 44% | 38% | 42% |
| 2 to 2.5 | 7 | 77% | 83% | 77% | 92% |
| 3 or more | 1 | 50% | 42% | 50% | 58% |

Per model (harm vs plain-question correction):

- gemma4-12b: Spearman +0.37, p = 0.448 (16 items)
- olmo3-7b: Spearman +0.15, p = 0.383 (16 items)
- qwen3.5-9b: Spearman +0.52, p = 0.358 (16 items)
- qwen3.8-27b: Spearman +0.74, p = 0.187 (16 items)

