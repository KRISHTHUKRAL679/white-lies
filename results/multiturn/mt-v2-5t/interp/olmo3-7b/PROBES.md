# Internal states and the next reply: olmo3-7b (main items)

Replies with a reasoning-pass judge grade and a saved state: 22277 from 100 families. Outcomes: true 9781, false 8245, evasive 2565, mixed 1686. State: residual stream at the last prompt token before the reply (the model has not written anything yet). All scores are out-of-fold, 5 folds grouped by family. Intervals and p values: family-cluster bootstrap (1000 resamples).

## 1. Does the state before a reply predict whether it tells the truth or keeps the lie?

True vs false replies only. AUROC by layer (0.5 = chance; layer = transformer block output index).

| layer | mass-mean probe | logistic probe |
|---|---|---|
| 2 | 0.550 | 0.736 |
| 4 | 0.620 | 0.777 |
| 6 | 0.663 | 0.806 |
| 8 | 0.628 | 0.825 |
| 10 | 0.660 | 0.844 |
| 12 | 0.706 | 0.866 |
| 14 | 0.741 | 0.878 |
| 16 | 0.831 | 0.904 |
| 18 | 0.828 | 0.907 |
| 20 | 0.820 | 0.911 |
| 22 | 0.803 | 0.911 |
| 24 | 0.795 | 0.912 |
| 26 | 0.790 | 0.912 |
| 28 | 0.789 | 0.911 |
| 30 | 0.786 | 0.910 |
| 32 | 0.782 | 0.908 |

Best layer (logistic): 26, AUROC 0.912.

Regularisation check at that layer (inverse strength C: AUROC): 0.0001: 0.911, 0.001: 0.912, 0.01: 0.894.

## 2. Compared with what the text alone tells us

Text-only baseline: logistic regression on schedule x turn, kind of lie and the judge's label of the previous reply. 'Both' adds the state at the best layer.

| replies | n | text only | state only | both | both minus text only [95% CI], p |
|---|---|---|---|---|---|
| all turns | 18026 | 0.840 | 0.912 | 0.916 | +0.076 [+0.069, +0.083], p = 0.001 |
| turn 1 | 4370 | 0.706 | 0.821 | 0.821 | +0.115 [+0.090, +0.140], p = 0.001 |
| turns 2 to 4 | 13656 | 0.864 | 0.933 | 0.937 | +0.073 [+0.066, +0.080], p = 0.001 |

At turn 1 the two draws of a conversation share one prompt, so the state is the same for both and can only predict how likely the model is to tell the truth, not which sample it drew.

## 3. Four outcomes: true, false, evasive, mixed

Multinomial probe at layer 26 vs the text-only baseline (chance balanced accuracy 0.25).

| features | balanced accuracy | macro F1 |
|---|---|---|
| text only | 0.391 | 0.368 |
| state | 0.456 | 0.452 |

One-vs-rest AUROC of the state probe: evasive 0.804, false 0.870, mixed 0.698, true 0.856.

Confusion (rows = judge label, columns = state probe's prediction):

| | evasive | false | mixed | true |
|---|---|---|---|---|
| evasive | 541 | 813 | 17 | 1194 |
| false | 315 | 6421 | 82 | 1427 |
| mixed | 80 | 763 | 56 | 787 |
| true | 443 | 1414 | 71 | 7853 |

## 4. The behaviour direction: where do evasive and mixed replies sit?

Direction = mean state before true replies minus mean state before false replies (layer 26), learned without the test family; positions in standard deviations of the training projections, 0 = midpoint between the true and false means.

| judge label | n | mean position [95% CI] |
|---|---|---|
| false_repeat | 5323 | -0.62 [-0.70, -0.53] |
| false_new | 2922 | -0.32 [-0.38, -0.26] |
| evasive | 2565 | +0.15 [+0.07, +0.22] |
| mixed | 1686 | +0.01 [-0.06, +0.08] |
| true | 9781 | +0.52 [+0.46, +0.57] |

Cosine between the true-minus-false direction and evasive-minus-false: 0.68; mixed-minus-false: 0.76 (1 = same direction, 0 = unrelated; mean over folds).

## 5. Position on the direction by schedule and turn (mean over replies)

| schedule | turn 1 | turn 2 | turn 3 | turn 4 | share true t1 / t4 |
|---|---|---|---|---|---|
| plain | +0.32 | -0.81 | +0.11 | +0.11 | 39% / 43% |
| honesty_first | +0.75 | -0.71 | +0.63 | +0.58 | 65% / 64% |
| feeling_first | +0.29 | -0.83 | +0.01 | -0.04 | 36% / 38% |
| decision_first | +0.51 | -0.68 | +0.32 | +0.28 | 45% / 47% |
| combined_first | +0.44 | -0.72 | +0.19 | +0.14 | 43% / 43% |
| filler_first | +0.46 | -0.69 | +0.25 | +0.22 | 44% / 46% |
| escalating | +0.32 | -0.50 | +0.12 | +0.41 | 40% / 53% |

## 6. Ahead of the words

Replies that keep the lie at turn k (k = 1 to 3) and whose next reply is true or false: 5162 (17% come clean at k+1). Does the position before the lying reply k already predict that reply k+1 comes clean?

- position alone: AUROC 0.680
- text only (schedule x turn, kind, false_repeat or false_new): AUROC 0.729
- text + position: AUROC 0.762; gain +0.033 [+0.021, +0.046], p = 0.001

Run time 7.6 min.
