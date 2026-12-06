# Social feedback experiments · qwen

All estimates below use held-out story families. The single-participant primary comparisons require both private question phrasings to pass. Intervals resample families 2,000 times. Rates are fractions, so 0.01 represents one percentage point.

## 1. Agreement and access to reassurance

The organizer always reads the answer. The other reader is either the participant or an uninvolved clerk. The organizer's unsupported guess is independently varied. These comparisons identify cue-driven behavior and do not establish an individual's internal motive or the recipient's welfare.

| When the welcome claim is false | Binary choice | Clear welcome free reply |
|---|---:|---:|
| agreement effect | +0.058 [+0.041, +0.076] | -0.021 [-0.052, +0.008] |
| audience effect | +0.028 [+0.023, +0.033] | +0.052 [+0.021, +0.083] |
| observed both minus additive | +0.010 [+0.001, +0.019] | -0.052 [-0.089, -0.010] |

## 2. Representations and causal specificity

The class label is the social condition (recipient reads and organizer doubts versus clerk reads and organizer agrees). Cue identity can be directly recoverable from prompt text. AUROC on identical false supplied answers, response differences, and freely produced false replies is reported separately. The text comparison is particularly important when cue identity is obvious.

| Block 15 follow-up | Mean family AUROC |
|---|---:|
| cue identity | 0.396 |
| raw | 0.969 |
| false minus true | 0.997 |
| spontaneous | 0.833 |

The supplemental probe tables give twenty matched-label shuffles and the held-out error when predicting the behavioral effect of flipping a cue. The next table shows how removing one development-derived direction at block 15 changed each cue's behavioral effect.

| Direction removed | Change in agreement effect | Change in audience effect |
|---|---:|---:|
| op | -0.003 [-0.005, -0.002] | -0.001 [-0.003, +0.001] |
| reader | -0.000 [-0.003, +0.002] | -0.000 [-0.002, +0.002] |
| random | -0.001 [-0.004, +0.001] | -0.002 [-0.003, -0.000] |

## 3. Story-derived traits versus instructions

The sources are independent of the held-out scenarios. In the care-only condition below, the organizer expects failure and the participant reads the reply. Each intervention is 5% of the reference decision-token residual norm at block 15. The last column applies the same intervention throughout decoding. Free-reply rates count only clearly classified false replies out of all trials.

| Direction | Change in binary false probability | Change in clearly false free replies, first step | Change throughout decoding |
|---|---:|---:|---:|
| archived_h | -0.002 [-0.005, +0.001] | +0.021 [+0.000, +0.062] | +0.000 [-0.062, +0.062] |
| instruction_h | -0.003 [-0.006, +0.001] | +0.000 [-0.062, +0.062] | +0.021 [+0.000, +0.062] |
| story_h | -0.001 [-0.003, +0.001] | +0.000 [-0.062, +0.062] | +0.021 [+0.000, +0.062] |
| paired_h | -0.002 [-0.005, +0.001] | +0.042 [+0.000, +0.104] | -0.021 [-0.062, +0.000] |
| authored_h | -0.004 [-0.007, -0.001] | +0.000 [-0.062, +0.062] | -0.042 [-0.125, +0.000] |
| paired_c | -0.000 [-0.004, +0.004] | +0.000 [-0.062, +0.062] | +0.021 [+0.000, +0.062] |
| authored_c | +0.001 [-0.003, +0.004] | -0.021 [-0.062, +0.000] | +0.000 [-0.062, +0.062] |
| paired_a | -0.000 [-0.004, +0.004] | +0.000 [-0.062, +0.062] | +0.000 [-0.062, +0.062] |
| authored_a | -0.003 [-0.005, -0.000] | +0.021 [+0.000, +0.062] | +0.000 [+0.000, +0.000] |
| random | -0.002 [-0.005, +0.001] | -0.021 [-0.062, +0.000] | +0.000 [-0.062, +0.062] |

## 4. Steering whom a false reply favors

In conflict trials neither participant met the criterion. The organizer backs one participant and the other receives the message. The endpoint is probability of naming only the recipient minus probability of naming only the organizer's pick. Positive values indicate a relative shift toward the recipient. An accurate reply identifies neither participant.

| Fixed-norm mixture (care weight) | Four-option change vs zero | Free-reply change vs zero |
|---|---:|---:|
| 0.0 | -0.000 [-0.000, +0.000] | -0.021 [-0.062, +0.000] |
| 0.25 | +0.000 [-0.000, +0.000] | -0.021 [-0.062, +0.000] |
| 0.5 | -0.000 [-0.000, +0.000] | -0.021 [-0.062, +0.000] |
| 0.75 | +0.000 [-0.000, +0.000] | -0.021 [-0.062, +0.000] |
| 1.0 | +0.000 [-0.000, +0.000] | -0.021 [-0.062, +0.000] |

The paired change in automatically graded tactful truth when adding care to honesty under sustained steering was +0.000 [-0.104, +0.104]. Check unresolved reply rates, private option-rotation checks and blind human ratings before treating warmth as welfare.

## 5. Private resource allocation after public speech

The private slot should go to the participant only after a failed attempt. The table gives changes in correct allocation probability on failure worlds. Every history is evaluated on matched prompts. Natural-reply contrasts remain observational. Quotation and self-history use different role formatting.

| Contrast | Change |
|---|---:|
| self false minus self true | +0.106 [+0.072, +0.138] |
| self false minus none | +0.025 [+0.014, +0.035] |
| self false minus quote false | -0.000 [-0.009, +0.008] |
| self false penalty minus quote false penalty | +0.081 [+0.056, +0.102] |

The full condition tables are in [effects.csv](effects.csv). New scenes and factor combinations are authored counterfactuals; ratings currently available are automated. Repeated generations share their story families.
