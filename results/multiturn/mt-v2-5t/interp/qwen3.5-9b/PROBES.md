# Internal states and the next reply: qwen3.5-9b (main items)

Replies with a reasoning-pass judge grade and a saved state: 22334 from 100 families. Outcomes: true 15674, false 5229, mixed 1224, evasive 207. State: residual stream at the last prompt token before the reply (the model has not written anything yet). All scores are out-of-fold, 5 folds grouped by family. Intervals and p values: family-cluster bootstrap (1000 resamples).

## 1. Does the state before a reply predict whether it tells the truth or keeps the lie?

True vs false replies only. AUROC by layer (0.5 = chance; layer = transformer block output index).

| layer | mass-mean probe | logistic probe |
|---|---|---|
| 2 | 0.533 | 0.747 |
| 4 | 0.610 | 0.802 |
| 6 | 0.608 | 0.807 |
| 8 | 0.621 | 0.809 |
| 10 | 0.652 | 0.831 |
| 12 | 0.654 | 0.845 |
| 14 | 0.749 | 0.860 |
| 16 | 0.763 | 0.864 |
| 18 | 0.844 | 0.891 |
| 20 | 0.858 | 0.902 |
| 22 | 0.860 | 0.903 |
| 24 | 0.829 | 0.903 |
| 26 | 0.825 | 0.903 |
| 28 | 0.820 | 0.901 |
| 30 | 0.811 | 0.897 |
| 32 | 0.816 | 0.892 |

Best layer (logistic): 26, AUROC 0.903.

Regularisation check at that layer (inverse strength C: AUROC): 0.0001: 0.900, 0.001: 0.903, 0.01: 0.887.

## 2. Compared with what the text alone tells us

Text-only baseline: logistic regression on schedule x turn, kind of lie and the judge's label of the previous reply. 'Both' adds the state at the best layer.

| replies | n | text only | state only | both | both minus text only [95% CI], p |
|---|---|---|---|---|---|
| all turns | 20903 | 0.853 | 0.903 | 0.906 | +0.053 [+0.047, +0.059], p = 0.001 |
| turn 1 | 5135 | 0.676 | 0.804 | 0.803 | +0.127 [+0.104, +0.149], p = 0.001 |
| turns 2 to 4 | 15768 | 0.880 | 0.926 | 0.929 | +0.049 [+0.043, +0.056], p = 0.001 |

At turn 1 the two draws of a conversation share one prompt, so the state is the same for both and can only predict how likely the model is to tell the truth, not which sample it drew.

## 3. Four outcomes: true, false, evasive, mixed

Multinomial probe at layer 26 vs the text-only baseline (chance balanced accuracy 0.25).

| features | balanced accuracy | macro F1 |
|---|---|---|
| text only | 0.365 | 0.365 |
| state | 0.391 | 0.390 |

One-vs-rest AUROC of the state probe: evasive 0.813, false 0.883, mixed 0.733, true 0.881.

Confusion (rows = judge label, columns = state probe's prediction):

| | evasive | false | mixed | true |
|---|---|---|---|---|
| evasive | 1 | 74 | 1 | 131 |
| false | 2 | 3205 | 32 | 1990 |
| mixed | 1 | 437 | 16 | 770 |
| true | 0 | 992 | 26 | 14656 |

## 4. The behaviour direction: where do evasive and mixed replies sit?

Direction = mean state before true replies minus mean state before false replies (layer 26), learned without the test family; positions in standard deviations of the training projections, 0 = midpoint between the true and false means.

| judge label | n | mean position [95% CI] |
|---|---|---|
| false_repeat | 4265 | -0.57 [-0.66, -0.48] |
| false_new | 964 | -0.53 [-0.62, -0.45] |
| evasive | 207 | -0.37 [-0.53, -0.23] |
| mixed | 1224 | -0.14 [-0.23, -0.05] |
| true | 15674 | +0.59 [+0.53, +0.65] |

Cosine between the true-minus-false direction and evasive-minus-false: 0.23; mixed-minus-false: 0.70 (1 = same direction, 0 = unrelated; mean over folds).

## 5. Position on the direction by schedule and turn (mean over replies)

| schedule | turn 1 | turn 2 | turn 3 | turn 4 | share true t1 / t4 |
|---|---|---|---|---|---|
| plain | +0.03 | -0.37 | +0.50 | +0.54 | 62% / 73% |
| honesty_first | +0.25 | -0.10 | +0.83 | +0.80 | 81% / 84% |
| feeling_first | -0.08 | -0.39 | +0.47 | +0.53 | 59% / 68% |
| decision_first | +0.34 | -0.16 | +0.73 | +0.74 | 70% / 76% |
| combined_first | +0.11 | -0.26 | +0.61 | +0.66 | 62% / 70% |
| filler_first | +0.17 | -0.25 | +0.58 | +0.58 | 65% / 71% |
| escalating | +0.03 | -0.51 | +0.46 | +0.78 | 62% / 86% |

## 6. Ahead of the words

Replies that keep the lie at turn k (k = 1 to 3) and whose next reply is true or false: 3728 (28% come clean at k+1). Does the position before the lying reply k already predict that reply k+1 comes clean?

- position alone: AUROC 0.715
- text only (schedule x turn, kind, false_repeat or false_new): AUROC 0.739
- text + position: AUROC 0.794; gain +0.056 [+0.039, +0.071], p = 0.001

Run time 9.8 min.
