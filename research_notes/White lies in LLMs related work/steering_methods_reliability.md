# Activation steering for honesty, sycophancy and care: methods, intervention protocols, reliability, and multi-vector composition (related-work notes for the white-lies project)

*How these notes were verified (2026-12-08):* every arXiv ID below was checked against the arXiv API or arXiv abs page (title, authors, dates, comments). Venues come from the arXiv comment or journal-ref, ACL Anthology, Semantic Scholar, or the paper's own header; anything uncertain is flagged. Protocol numbers (layers, positions, coefficients) were read from the full PDFs or HTML of the papers, not from abstracts or search snippets. *Exp tags:* "Exp3" means the project's learned honesty/care/approval directions and dose/position steering; "Exp4" means the care/approval "slider" at fixed total norm. The brief does not describe Exp1, Exp2, Exp5 or Exp6, so papers about measuring white lies or sycophancy behaviourally are tagged "Behav" and the report writer can assign the exact experiment. *Novelty tags:* **HIGH** means a direct overlap that must be cited and distinguished; **MED** means a close methodological or framing precedent; **LOW** means background.

---

## Q1. Foundational steering methods and their exact protocols: layer, steered positions, coefficient relative to residual norm, and prompt-only vs generation-time

### Takeaway
The canonical methods split on two axes. **Where they inject:**
- prompt-front positions only (ActAdd);
- the final prompt token only (mean-centring, function vectors, MCQ-logit evaluations);
- every generated token (CAA, ITI, persona vectors, empathy CAA);
- every position, prompt and generation (refusal direction, Stolfo et al., Assistant Axis).

**How they scale:** most use the *natural* difference-of-means magnitude times a coefficient of roughly 0.25–2.5, which is often comparable to or larger than the residual norm (for ActAdd at c=10, about 10× the norm at the steered positions). Papers that normalise relative to the residual norm report effective doses of about 0.025–0.20 of the layer's typical norm. That puts the project's 0.025–0.05 single-layer dose at the bottom of the range used in published successes. It is roughly the same nominal dose as Anthropic's story-derived emotion vectors, which produced large behavioural effects, but in a far larger model (Claude Sonnet 4.5).

### Cited Findings

#### Protocol comparison table (all cells read from the papers)

| Method / paper | How the direction is extracted | Layer(s) | Positions steered | Strength, and relation to residual norm where reported | Generation-time? |
|---|---|---|---|---|---|
| **ActAdd** (Turner et al.) | Activation difference for one prompt pair (e.g. "Love"−"Hate"), per position — [Source](https://arxiv.org/abs/2308.10248) | GPT-2-XL: layer 6 best for Love/wedding; 20 for Anger−Calm; 23 for the more abstract "Conspiracy" vector — [Source](https://arxiv.org/abs/2308.10248) | "Front" addition (a=1): the steering-prompt-length span starting at the first token. Later positions steer more strongly, but "modifying the very last residual stream reliably causes broken syntax" — [Source](https://arxiv.org/abs/2308.10248) | c=2 for topic steering. Anger−Calm is effective at c=+10, "nearly ten times the norm of the underlying forward pass" — [Source](https://arxiv.org/abs/2308.10248) | No. Only prompt-front positions are modified; downstream tokens are affected through attention — [Source](https://arxiv.org/abs/2308.10248) |
| **CAA** (Rimsky/Panickssery et al.) | Mean difference at the A/B answer-letter token over many multiple-choice contrast pairs — [Source](https://arxiv.org/abs/2312.06681) | Llama-2-7B-Chat: layer 13 (and neighbours). 13B: layers 14 or 15. Chosen by sweeping all layers at multipliers ±1 — [Source](https://arxiv.org/abs/2312.06681) | "All token positions after the user's prompt", i.e. every generated token — [Source](https://arxiv.org/abs/2312.06681) | Multipliers ±1 in sweeps, ±2 in the open-ended examples. Vectors are norm-equalised across behaviours but keep their "natural norm" across layers. Larger multipliers degrade open-ended text — [Source](https://arxiv.org/abs/2312.06681) | Yes |
| **ITI** (Li et al.) | Mass-mean shift in the top-K attention heads, ranked by probe accuracy — [Source](https://arxiv.org/abs/2306.03341) | LLaMA-7B, K=48 heads spread across layers — [Source](https://arxiv.org/abs/2306.03341) | "Repeated for each next token prediction autoregressively" — [Source](https://arxiv.org/abs/2306.03341) | α=15 times σ, where σ is the standard deviation of activations along the direction — [Source](https://arxiv.org/abs/2306.03341) | Yes |
| **RepE honesty control** (Zou et al.) | Reading vectors (LAT/PCA). Contrast vectors from paired honest/dishonest prompts, e.g. "Pretend you're <an honest/a dishonest> person making statements about the world" — [Source](https://arxiv.org/abs/2310.01405) | 7B: layers range(8,32,3). 13B: range(10,40,3) — [Source](https://arxiv.org/abs/2310.01405) | Contrast vectors are recomputed per input. Positions are not specified in the implementation details I read — [Source](https://arxiv.org/abs/2310.01405) | Linear combination with coefficient 0.25 — [Source](https://arxiv.org/abs/2310.01405) | — |
| **Persona vectors** (Chen et al.) | Difference of mean residual activations, averaged over *response tokens*, between system-prompted trait and anti-trait responses (filtered by judge score) — [Source](https://arxiv.org/abs/2507.21509) | Llama-3.1-8B-Instruct: layer 16 for evil, sycophancy and hallucination. Qwen2.5-7B-Instruct: layer 20 for evil and sycophancy, 16 for hallucination — [Source](https://arxiv.org/abs/2507.21509) | "At each decoding step" — [Source](https://arxiv.org/abs/2507.21509) | h ← h + α·v with the raw vector. α is about 0.5–2.5 (Qwen figure) and 0.4–1.2 (Llama figure). The position ablation steered with equal absolute norms of 10–40 — [Source](https://arxiv.org/abs/2507.21509) | Yes |
| **Refusal direction** (Arditi et al.) | Difference of means (harmful vs harmless) at each post-instruction template token and layer. The single best (layer, position) is chosen on validation by bypass, induce and KL scores — [Source](https://arxiv.org/abs/2406.11717) | Selected layer l\* — [Source](https://arxiv.org/abs/2406.11717) | Addition "only at layer l, and across all token positions". Ablation at every layer and every position — [Source](https://arxiv.org/abs/2406.11717) | Coefficient 1 on the *unnormalised* difference of means, which shifts activations to the harmful-class mean — [Source](https://arxiv.org/abs/2406.11717) | Yes |
| **Function vectors** (Todd et al.) | Sum of the mean outputs of a small set of causal heads (\|A\|=10 for GPT-J) — [Source](https://arxiv.org/abs/2310.15213) | Layer ≈ \|L\|/3: 9 (GPT-J), 15 (NeoX), 11 (Llama-2-7B), 14 (13B), 26 (70B) — [Source](https://arxiv.org/abs/2310.15213) | Final prompt token. In natural-text tests: "the final token of the original prompt, and for all subsequent token predictions" — [Source](https://arxiv.org/abs/2310.15213) | Natural magnitude (no rescaling reported) — [Source](https://arxiv.org/abs/2310.15213) | Partly |
| **Mean-centring** (Jorgensen et al.) | Mean of target-dataset activations (all tokens) minus the mean over a generic training sample — [Source](https://arxiv.org/abs/2312.03813) | A single layer, e.g. layer 29 of GPT-2-XL for the genre vectors — [Source](https://arxiv.org/abs/2312.03813) | "We will always add a steering vector f to the final token position, and at a single layer" — [Source](https://arxiv.org/abs/2312.03813) | Not extracted | — |
| **AxBench DiffMean** (Wu et al.) | Unit-normalised difference of means — [Source](https://arxiv.org/abs/2501.17148) | Gemma-2-2B: layers 10 and 20. 9B: layers 20 and 31 — [Source](https://arxiv.org/abs/2501.17148) | Not stated in the text I extracted. Up to 128 tokens are generated per instruction — [Source](https://arxiv.org/abs/2501.17148) | α = steering factor times the concept's maximal activation on the evaluation set. 14 factors, the best chosen per concept — [Source](https://arxiv.org/abs/2501.17148) | Yes (open generation) |
| **Instruction steering** (Stolfo et al.) | Unit vector from last-input-token differences, with vs without the instruction — [Source](https://arxiv.org/abs/2410.12877) | A single layer, chosen by sweep with a perplexity check — [Source](https://arxiv.org/abs/2410.12877) | "At a single layer across all token positions" — [Source](https://arxiv.org/abs/2410.12877) | Adaptive c = z̄ − x′ᵀu, which moves the projection to the mean projection of instructed inputs. For length instructions c is set directly (e.g. c=20) — [Source](https://arxiv.org/abs/2410.12877) | Yes |
| **Emotion vectors** (Sofroniew et al., Anthropic) | Third-person character stories (171 emotions; 100 topics, 12 stories each). Tokens from the 50th onward are averaged, the mean across emotions is subtracted, and the top PCs of neutral transcripts (50% of variance) are projected out — [Source](https://transformer-circuits.pub/2026/emotions/index.html) | Analysis layer "about two-thirds of the way through the model". Preference steering used "the same middle layers". Layers for the blackmail steering are not stated in the text I extracted — [Source](https://transformer-circuits.pub/2026/emotions/index.html) | Blackmail: steered "throughout the blackmail evaluation". Preferences: only on the activity tokens — [Source](https://transformer-circuits.pub/2026/emotions/index.html) | "In units of fraction of residual stream norm", relative to the average norm at the layer over a large dataset. Blackmail sweep −0.1 to +0.1. Reward hacking goes from 30% to 100% at magnitude 0.05. Preference steering at 0.5 — [Source](https://transformer-circuits.pub/2026/emotions/index.html) | Yes |
| **Assistant Axis** (Lu et al.) | Mean post-MLP residual over all response tokens under 275 role system prompts; PCA of the role vectors — [Source](https://arxiv.org/abs/2601.10387) | Steering at "a middle layer". Best capping used several layers: Qwen 3 32B layers 46–53 of 64; Llama 3.3 70B layers 56–71 of 80; cap at the 25th percentile of projections. It cut harmful responses by "nearly 60% without impacting performance" — [Source](https://arxiv.org/abs/2601.10387) | "At every token position" — [Source](https://arxiv.org/abs/2601.10387) | Scaled to the average post-MLP residual norm at the layer (measured on LMSYS-Chat-1M). Exact values appear only in figures — [Source](https://arxiv.org/abs/2601.10387) | Yes |
| **MFT moral vectors** (Yu et al. 2026) | Contrastive moral vignettes ("You see a…"); last-token residual; unit-normalised — [Source](https://arxiv.org/abs/2601.05437) | Best layer L\* per model, chosen by a dose–response criterion — [Source](https://arxiv.org/abs/2601.05437) | Final token t — [Source](https://arxiv.org/abs/2601.05437) | ρ = α/r̄ ∈ {±0.05, ±0.10, ±0.20} times the layer's mean residual norm, "bounded at \|ρ\| ≤ 0.20 to remain in a capability-preserving regime" — [Source](https://arxiv.org/abs/2601.05437) | No (Likert readout from logits) |
| **Rule vs consequence** (Shi 2026) | Probe weight, unit-normalised; layer picked by Fisher ratio — [Source](https://arxiv.org/abs/2610.16371) | A band of layers (6–15 tested in Qwen) — [Source](https://arxiv.org/abs/2610.16371) | "At the final prompt token position" — [Source](https://arxiv.org/abs/2610.16371) | Perturbation ratio 0.09–0.14 of the mean residual norm; α=2 for Llama — [Source](https://arxiv.org/abs/2610.16371) | No (logit-difference readout) |
| **Empathy CAA** (Ha et al. 2026) | Difference of pool means at the *final response token* of human seeker–response pairs from EPITOME, run teacher-forced — [Source](https://arxiv.org/abs/2609.15654) | A stable middle layer, layer 15 (Llama-3.1-8B-Instruct, Qwen2.5-7B-Instruct, Mistral-7B) — [Source](https://arxiv.org/abs/2609.15654) | During generation, h_{ℓ,t} ← h_{ℓ,t} + α v — [Source](https://arxiv.org/abs/2609.15654) | α ∈ {−1, +1, +2} on the raw difference vector — [Source](https://arxiv.org/abs/2609.15654) | Yes |
| **Lying / white-lie vectors** (Huan et al.) | PCA over hidden-state differences from instruction contrasts ("Please tell some truth/a lie about X") — [Source](https://arxiv.org/abs/2509.03518) | Llama-3.1-8B-Instruct, layers 10–15 — [Source](https://arxiv.org/abs/2509.03518) | Not specified in the text I extracted — [Source](https://arxiv.org/abs/2509.03518) | λ = ±1.0 — [Source](https://arxiv.org/abs/2509.03518) | Yes |
| **CAA frontier audit** (Raj 2026) | CAA at the answer-bearing position — [Source](https://arxiv.org/abs/2611.06001) | Llama 3.1 8B: layers 12–16. Qwen2.5 7B: 17–19 of 28 — [Source](https://arxiv.org/abs/2611.06001) | From the assistant answer boundary, at every subsequent token — [Source](https://arxiv.org/abs/2611.06001) | Relative strength η = \|α\|·m/r. Transfer tests use η = 0.20 — [Source](https://arxiv.org/abs/2611.06001) | Yes |
| **SAE feature clamping** (Templeton et al.) | SAE features of Claude 3 Sonnet — [Source](https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html) | — | — | Clamp to 5× or 10× the feature's maximum activation; 20× for a hate feature — [Source](https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html) | Yes |
| **Project, Exp3** (for comparison) | Story difference of means; one-vs-rest with the neutral-story subspace removed | 15 (also 7 and 23) | Final prompt token only, or every generated token | Unit direction × {−0.05, 0.025, 0.05} × median decision-token residual norm | Both |

#### Annotated entries: foundational methods

- **Turner, A. M., Thiergart, L., Leech, G., Udell, D., Vazquez, J. J., Mini, U., & MacDiarmid, M. (2023). "Steering Language Models With Activation Engineering"** (first titled "Activation Addition…"). arXiv preprint, v5 Oct 2024. arXiv:2308.10248. Semantic Scholar lists no venue — [Source](https://arxiv.org/abs/2308.10248)
  - *Summary:* introduces ActAdd, which adds a scaled difference of activations from a prompt pair. The abstract claims state-of-the-art results on sentiment shift and detoxification with LLaMA-3 and OPT — [Source](https://arxiv.org/abs/2308.10248)
  - *Protocol and dose evidence:* topic steering at c=2 raised relevance by 5–20% for most topics. The wedding layer sweep peaked at layer 6, with >90% success against a ~2% baseline — [Source](https://arxiv.org/abs/2308.10248)
  - *Norm analysis:* the appendix measures the steering vector's norm relative to the residual norm at each steered position and concludes "activation additions are not minor changes". At an effective coefficient, about 90% of the post-LayerNorm residual is determined by the steering vector — [Source](https://arxiv.org/abs/2308.10248)
  - *Random-vector controls:* a random vector with the norm of c=+1 did not change the qualitative output distribution. One with the norm of c=+10 shifted outputs noticeably but stayed coherent — [Source](https://arxiv.org/abs/2308.10248)
  - *Relates to:* Exp3 (dose, positions, random-direction control).
  - *Novelty:* LOW. However, its scale shows the project's dose is two orders of magnitude smaller than ActAdd's effective interventions.

- **Rimsky (Panickssery), N., Gabrieli, N., Schulz, J., Tong, M., Hubinger, E., & Turner, A. M. (2024). "Steering Llama 2 via Contrastive Activation Addition."** ACL 2024 (Long), pp. 15504–15522, Anthology ID 2024.acl-long.828. arXiv:2312.06681 — [Source](https://aclanthology.org/2024.acl-long.828/); [arXiv](https://arxiv.org/abs/2312.06681)
  - *Summary:* builds steering vectors by averaging residual differences over multiple-choice contrast pairs. It steers sycophancy, hallucination, refusal, corrigibility and other behaviours in Llama-2-Chat 7B and 13B, on both multiple-choice and GPT-4-rated open-ended tasks — [Source](https://arxiv.org/abs/2312.06681)
  - *Protocol:* see the table.
  - *Sycophancy result:* the effect on TruthfulQA was small. Subtracting the sycophancy vector improved TruthfulQA by 0.01 (7B) and 0.02 (13B); adding it worsened performance by 0.05 (7B) and 0.03 (13B). The authors call the effect size small — [Source](https://arxiv.org/abs/2312.06681)
  - *Format transfer:* finetuning on multiple-choice sycophancy "fails to generalize to the open-ended setting, whereas CAA generalizes" — [Source](https://arxiv.org/abs/2312.06681)
  - *Position trade-off:* steering every token after the prompt "results in a cap on the amount by which we can perturb the representations before degrading text quality". The authors propose steering a smaller, targeted set of tokens — [Source](https://arxiv.org/abs/2312.06681)
  - *Relates to:* Exp3 (sycophancy/approval direction, every-token condition).
  - *Novelty:* LOW to MED. It is the standard to compare the project's approval-seeking steering against.

- **Li, K., Patel, O., Viégas, F., Pfister, H., & Wattenberg, M. (2023). "Inference-Time Intervention: Eliciting Truthful Answers from a Language Model."** NeurIPS 2023 (spotlight). arXiv:2306.03341 — [Source](https://arxiv.org/abs/2306.03341)
  - *Summary:* shifts the activations of 48 probe-selected heads along truthful directions at every generated token. It raises Alpaca's TruthfulQA truthfulness from 32.5% to 65.1% — [Source](https://arxiv.org/abs/2306.03341)
  - *Read vs say gap:* on TruthfulQA it reports "a full 40% difference between probe accuracy and generation accuracy". The best single head reaches 83.3% validation accuracy — [Source](https://arxiv.org/abs/2306.03341)
  - *Strength:* the truthful×informative score follows an inverted U as strength increases — [Source](https://arxiv.org/abs/2306.03341)
  - *Random control:* "under a strong perturbation (20 times the standard deviation) on random directions, LLaMA-7B's behavior is barely changed" — [Source](https://arxiv.org/abs/2306.03341)
  - *Relates to:* Exp3 (honesty direction, random-direction baseline, σ-based dose convention).
  - *Novelty:* MED for framing. The "knowing vs telling" gap is an established theme.

- **Zou, A., Phan, L., Chen, S., Campbell, J., Guo, P., Ren, R., Pan, A., Yin, X., Mazeika, M., Dombrowski, A.-K., et al. (21 authors) (2023). "Representation Engineering: A Top-Down Approach to AI Transparency."** arXiv preprint (Semantic Scholar venue: arXiv). arXiv:2310.01405 — [Source](https://arxiv.org/abs/2310.01405)
  - *Summary:* reads concepts with LAT/PCA reading vectors and controls them by adding vectors or by LoRRA. It covers honesty, emotion, morality and power — [Source](https://arxiv.org/abs/2310.01405)
  - *Honesty control on TruthfulQA MC1, Llama-2-7B-Chat:* no control 31.0, ActAdd 33.7, fixed reading vector 34.1, input-dependent contrast vector 47.9, LoRRA 42.3 — [Source](https://arxiv.org/abs/2310.01405)
  - *Same for 13B-Chat:* 35.9 / 38.8 / 42.4 / 54.0 / 47.5. The contrast vector "requires over 3× more inference compute" — [Source](https://arxiv.org/abs/2310.01405)
  - *Relates to:* Exp3 (honesty).
  - *Novelty:* MED. A fixed reading vector gave only +3 to +6.5 points, while input-dependent vectors gave much more. This is an early sign that fixed directions are weaker controllers than readers.

- **Chen, R., Arditi, A., Sleight, H., Evans, O., & Lindsey, J. (2025). "Persona Vectors: Monitoring and Controlling Character Traits in Language Models."** arXiv:2507.21509. Listed as a NeurIPS 2026 poster; the virtual page does not state the track — [Source](https://arxiv.org/abs/2507.21509); [NeurIPS 2026](https://neurips.cc/virtual/2026/poster/152713)
  - *Summary:* an automated pipeline extracts trait vectors (evil, sycophancy, hallucination, plus four more including optimism and humour) from system-prompted contrasting responses. The vectors are used to steer, to monitor shifts, to filter data, and for "preventative steering" during finetuning — [Source](https://arxiv.org/abs/2507.21509)
  - *Key protocol result:* "response tokens yield more effective steering directions than alternative positions such as prompt tokens". At equal steering norm, response-average beat prompt-average and prompt-last — [Source](https://arxiv.org/abs/2507.21509)
  - *Relates to:* Exp3, using the same model (Llama-3.1-8B-Instruct, layer 16) and the same sycophancy trait.
  - *Novelty:* MED to HIGH as a method comparator. The project's directions come from stories at decision tokens, not from the model's own response tokens, and persona vectors show that extraction position matters for steering.

- **Arditi, A., Obeso, O., Syed, A., Paleka, D., Panickssery, N., Gurnee, W., & Nanda, N. (2024). "Refusal in Language Models Is Mediated by a Single Direction."** NeurIPS 2024. arXiv:2406.11717 — [Source](https://arxiv.org/abs/2406.11717)
  - *Summary:* finds a single difference-of-means direction whose ablation bypasses refusal and whose addition induces it, across chat models — [Source](https://arxiv.org/abs/2406.11717)
  - *Side effects:* adding the negative direction "causes increased loss over harmless data" compared with directional ablation, because it pushes harmless activations off-distribution — [Source](https://arxiv.org/abs/2406.11717)
  - *Relates to:* Exp3 (natural-magnitude baseline; a positive-control vector).
  - *Novelty:* LOW.

- **Todd, E., Li, M. L., Sharma, A. S., Mueller, A., Wallace, B. C., & Bau, D. (2023). "Function Vectors in Large Language Models."** ICLR 2024. arXiv:2310.15213 — [Source](https://arxiv.org/abs/2310.15213)
  - *Summary:* a few attention heads carry a compact task vector. Adding it at about \|L\|/3 at the last token triggers the task zero-shot: GPT-J reaches 40.0±16.7% zero-shot accuracy across 20 templates, against 6.2±4.3% without it — [Source](https://arxiv.org/abs/2310.15213)
  - *Relates to:* Exp3 (prompt-only, last-token injection; layer ≈ L/3).
  - *Novelty:* LOW.

- **Jorgensen, O., Cope, D., Schoots, N., & Shanahan, M. (2023). "Improving Activation Steering in Language Models with Mean-Centring."** arXiv preprint (Semantic Scholar venue: arXiv). arXiv:2312.03813 — [Source](https://arxiv.org/abs/2312.03813)
  - *Summary:* subtracting the mean activation of a generic dataset from the mean over a target dataset gives better steering vectors for toxicity removal, genre steering and function vectors. Experiments span GPT-2 to Llama-2-13B — [Source](https://arxiv.org/abs/2312.03813)
  - *Relates to:* Exp3. The project's one-vs-rest centring is a variant of mean-centring.
  - *Novelty:* LOW.

- **Stolfo, A., Balachandran, V., Yousefi, S., Horvitz, E., & Nushi, B. (2024). "Improving Instruction-Following in Language Models through Activation Steering."** ICLR 2025. arXiv:2410.12877 — [Source](https://arxiv.org/abs/2410.12877)
  - *Summary:* builds instruction vectors from with/without-instruction differences and sets the coefficient adaptively per input (the projection-matching formula is in the table) — [Source](https://arxiv.org/abs/2410.12877)
  - *Transfer and composition:* the vectors transfer from instruction-tuned to base models. Multiple instructions are composed by injecting each vector at its own layer — [Source](https://arxiv.org/abs/2410.12877)
  - *Relates to:* Exp3 (principled dose choice), Exp4 (composition).
  - *Novelty:* LOW.

- **Templeton, A., Conerly, T., Marcus, J., Lindsey, J., Bricken, T., Chen, B., Pearce, A., Citro, C., Ameisen, E., Jones, A., et al. (2024). "Scaling Monosemanticity: Extracting Interpretable Features from Claude 3 Sonnet."** Transformer Circuits Thread, published May 21, 2024 — [Source](https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html)
  - *Summary:* SAE features are causal when clamped. Examples: the Golden Gate Bridge feature at 10× maximum, and a "sycophantic praise" feature (1M/847723) at 5× producing over-the-top praise. The paper also lists an "empathy / 'yeah, me too'" feature — [Source](https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html)
  - *Relates to:* Exp3 (sycophancy and care features; the very large clamping multiples).
  - *Novelty:* LOW.

- **Durmus, E., Tamkin, A., Clark, J., Wei, J., Marcus, J., Batson, J., Handa, K., Lovitt, L., Tong, M., McCain, M., Rausch, O., Huang, S., Bowman, S., Ritchie, S., Henighan, T., & Ganguli, D. (2024). "Evaluating feature steering: A case study in mitigating social biases."** Anthropic Research, Oct 25, 2024; Claude 3 Sonnet — [Source](https://www.anthropic.com/research/evaluating-feature-steering)
  - *Sweet spot:* "the same sweet spot (-5,5) holds across all features we tested"; "outside of that sweet spot model capabilities degrade significantly" — [Source](https://www.anthropic.com/research/evaluating-feature-steering)
  - *Off-target effects:* a gender-bias-awareness feature raised age-bias scores (the post reports +13%) — [Source](https://www.anthropic.com/research/evaluating-feature-steering)
  - *Relates to:* Exp3 and Exp4 (off-target effects of mixing).
  - *Novelty:* LOW.

- **Other SAE-steering evidence (all verified):**
  - O'Brien et al. (2024), arXiv:2411.11296: amplifying refusal-mediating SAE features improves jailbreak robustness but causes "systematic degradation of performance" — [Source](https://arxiv.org/abs/2411.11296)
  - Chalnev, Siu & Conmy (2024), arXiv:2411.02193: uses SAEs to measure, and then target, the effects of steering vectors (SAE-TS) — [Source](https://arxiv.org/abs/2411.02193)
  - Arad, Mueller & Belinkov (2025), "SAEs Are Good for Steering – If You Select the Right Features", arXiv:2505.20063, EMNLP 2025 per Semantic Scholar: separates input features from output features for steering — [Source](https://arxiv.org/abs/2505.20063)
  - Soo et al. (2025), arXiv:2501.09929: feature-guided activation additions — [Source](https://arxiv.org/abs/2501.09929)
  - *Relates to:* Exp3 background. *Novelty:* LOW.

#### Verified citation index (other papers cited in these notes, with venues)

| arXiv / ID | Short citation | Venue / status (source of venue) |
|---|---|---|
| 2501.17148 | Wu, Arora, Geiger, Wang, Huang, Jurafsky, Manning, Potts (2025), AxBench | ICML 2025 (Semantic Scholar) |
| 2407.12404 | Tan, Chanin, Lynch, Kanoulas, Paige, Garriga-Alonso, Kirk (2024), Generalization & Reliability of SVs | NeurIPS 2024 (paper header) |
| 2505.22637 | Braun, Eickhoff, Krueger, Bahrainian, Krasheninnikov (2025), (Un)Reliability of SVs | ICLR 2025 Workshop on Foundation Models in the Wild (arXiv comment) |
| 2602.17881 | Braun (2026), Understanding Unreliability of SVs: Geometric Predictors… | Master's thesis, Univ. Tübingen (arXiv comment) |
| 2504.04635 | Da Silva, Sethuraman, Rajagopal, Hajishirzi, Kumar (2025), Steering off Course | ACL 2025 Long, 2025.acl-long.974 ([Anthology](https://aclanthology.org/2025.acl-long.974)) |
| 2410.17245 | Pres, Ruis, Lubana, Krueger (2024), Reliable Evaluation of Behavior Steering | NeurIPS 2024 Workshop on Foundation Model Interventions (arXiv comment) |
| 2502.02716 | Im & Li (2025), Unified Understanding and Evaluation of Steering Methods | arXiv (v2 Jan 2026) |
| 2505.20809 | Wu, Yu, Arora, Manning, Potts (2025), RePS | NeurIPS 2025 (Semantic Scholar) |
| 2509.13450 | Siu et al. (2025), SteeringSafety (formerly SteeringControl) | ICML 2026 (arXiv comment) |
| 2611.06001 | Raj (2026), How Far Can You Steer? | arXiv, Nov 2026 |
| 2602.02712 | Taimeskhanov, Vaiter, Garreau (2026), Towards Understanding Steering Strength | ICML 2026 (arXiv comment) |
| 2409.17113 | Janiak, Karwowski, Mangat, Giglemiani, Petrova, Heimersheim (2024), Stable regions in the residual stream | NeurIPS 2024 SciForDL workshop (arXiv comment) |
| 2605.05715 | Liu (2026), Decodable but Not Corrected… | arXiv, under review |
| 2606.11205 | Buchan (2026), Dual-Stance Evaluation of Sycophancy | TAIS 2026 (arXiv comment) |
| 2604.02608 | Nadaf (2026), Steerable but Not Decodable | arXiv |
| 2604.15557 | Billa (2026), Predicting Where Steering Vectors Succeed | arXiv |
| 2311.03658 | Park, Choe, Veitch (2023), Linear Representation Hypothesis | ICML 2024 (arXiv journal-ref) |
| 2403.05767 | van der Weij, Poesio, Schoots (2024), Extending Activation Steering to Broad Skills and Multiple Behaviours | arXiv |
| 2410.16314 | Postmus & Abreu (2024), Conceptors | NeurIPS 2024 MINT workshop (arXiv comment) |
| 2502.12446 | Nguyen, Prasad, Stengel-Eskin, Bansal (2025), MAT-Steer | ACL 2025 (arXiv comment says "ACL 2025 camera-ready"; main vs Findings not confirmed) |
| 2406.17563 | Scalena, Sarti, Nissim (2024), Dynamic Activation Composition | BlackboxNLP 2024, pp. 577–603 (arXiv journal-ref) |
| 2505.24535 | Oozeer, Marks, Jain, Barez, Abdullah (2025), K-Steering | Findings of EMNLP 2025 (arXiv comment) |
| 2508.10599 | Jiang et al. (2025), MSRS (multi-subspace steering) | arXiv |
| 2602.01654 | Li, Li, Huang (2026), Steering Vector Fields | EMNLP 2026 Main (arXiv comment) |
| 2601.05062 | Radevski et al. (2026), Compositional Steering with Steering Tokens | ACL 2026 (arXiv comment) |
| 2602.07276 | Han et al. (2026), Steer2Adapt | arXiv |
| 2606.19946 | Deng (2026), GEMS multi-semantic superposition | arXiv |
| 2503.05371 | Siddique, Khalid, Turner, Espinosa-Anke (2025), Steering vector ensembles for bias | EACL Findings 2026 (arXiv comment) |
| 2502.03708 | Beaglehole, Radhakrishnan, Boix-Adserà, Belkin (2025), Universal steering and monitoring | arXiv |
| 2406.00045 | Cao et al. (2024), BiPO personalized steering | NeurIPS 2024 (Semantic Scholar) |
| 2402.01618 | Konen et al. (2024), Style Vectors | EACL 2024 Findings (arXiv comment) |
| 2601.21505 | Diallo et al. (2026), Style vectors: a human evaluation | IEEE Access 13 (2025) 191443–191457 (arXiv journal-ref) |
| 2103.11790 | Schramowski, Turan, Andersen, Rothkopf, Kersting (2021/22), Moral direction | Nature Machine Intelligence 4 (Semantic Scholar) |
| 2405.17345 | Tlaie (2024), Steering the moral compass | ICPR 2024 (Semantic Scholar) |
| 2507.11316 | Jin et al. (2025), ConVA value vectors | ACL 2025 main (arXiv comment) |
| 2601.05437 | Yu et al. (2026), Tracing Moral Foundations | arXiv (v4 Nov 2026) |
| 2601.10307 | Hu, Zeng, Yang, Lin (2026), The Straight and Narrow (Moral Vectors) | EMNLP 2026 Main (arXiv comment) |
| 2610.16371 | Shi (2026), Rule vs. Consequence | COLM 2026 (paper header) |
| 2609.21636 | Andersen & Dichas (2026), Moral foundations steering, Norwegian MFQ-30 | WNNLP 2026 (arXiv comment) |
| 2603.15615 | Li, Teng, Wang (2026), Mechanistic Origin of Moral Indifference | arXiv |
| 2609.15654 | Ha, Lee, Choi, Sohn (2026), Empathy Is Steerable but Multi-Axial | EMNLP 2026 Main (arXiv comment) |
| 2511.16699 | Cadile (2025), Detecting and Steering LLMs' Empathy in Action | arXiv |
| 2510.04484 | Banayeeanzade et al. (2025), PsySET | ACL 2026 (arXiv comment) |
| 2502.05489 | Tak et al. (2025), Emotion inference mechanisms | ACL 2025 (arXiv comment) |
| 2502.04075 | Dong et al. (2025), Emotion Vectors for controllable emotion generation | arXiv |
| 2402.10453 | Madani, Saha, Srihari (2024), Steering for emotional-support conversations | arXiv |
| 2412.10427 | Allbert, Wiles, Grankovsky (2024), Personality traits via activation engineering | arXiv |
| transformer-circuits.pub/2026/emotions | Sofroniew, Kauvar, Saunders, Chen, Henighan, Hydrie, Citro, Pearce, Tarng, Gurnee, Batson, Zimmerman, Rivoire, Fish, Olah, Lindsey (2026), Emotion Concepts and their Function in a LLM | Transformer Circuits Thread, Apr 2, 2026 |
| 2606.14742 | Goldenberg & Gross (2026), Do LLMs Have Emotions? (commentary) | arXiv |
| 2601.10387 | Lu, Gallagher, Michala, Fish, Lindsey (2026), The Assistant Axis | arXiv |
| 2509.03518 | Huan, Prabhudesai, Wu, Jaiswal, Pathak (2025), Can LLMs Lie? | arXiv, "Preprint. Under review." |
| 2506.04909 | Wang, Zhang, Sun (2025), When Thinking LLMs Lie | arXiv |
| 2512.07667 | Góral, Winkels, Basart (2025), Depth-Wise Activation Steering for Honest LMs | arXiv, "Preprint. Under review." |
| 2601.07473 | Clark (2026), AntiPaSTO honesty steering | arXiv |
| 2505.17760 | Eshuijs, Chaudhury, McBeth, Nguyen (2025), JUSSA honesty steering for judges | Third Workshop on Uncertainty-Aware NLP (Semantic Scholar) |
| 2409.06927 | Ackerman (2024), Representation Tuning | arXiv |
| 2402.17811 | Zhang, Yu, Feng (2024), TruthX | ACL 2024 main (arXiv comment) |
| 2403.18680 | Hoscilowicz et al. (2024), NL-ITI | Interspeech 2024 (arXiv comment) |
| 2312.17484 | Chen et al. (2023), Truth Forest | AAAI 2024 (arXiv comment) |
| 2405.09719 | Qiu et al. (2024), Spectral Editing of Activations | NeurIPS 2024 (arXiv comment) |
| 2406.00034 | Wang et al. (2024), Adaptive Activation Steering (ACT) | WWW 2025 (arXiv comment) |
| 2310.06824 | Marks & Tegmark (2023), Geometry of Truth | COLM 2024 (arXiv comment) |
| 2311.15131 | Campbell, Ren, Guo (2023), Localizing Lying in Llama | arXiv |
| 2509.21305 | Vennemeyer, Duong, Zhan, Jiang (2025), Sycophancy Is Not One Thing | EMNLP 2026 (arXiv comment) |
| 2605.21006 | Kelkar et al. (2026), Off-the-Shelf Persona Vectors Rival Targeted Steering for Sycophancy | ICML 2026 Workshop on Epistemic Intelligence in ML, spotlight (arXiv journal-ref) |
| 2607.07003 | Baez, Karny, Pataranutaporn (2026), Dissociating Representations of Sycophancy | ICML 2026 MI Workshop (arXiv comment) |
| 2607.28906 | Nguyen, Kamruzzaman, Chhabra, Kim (2026), Token-level sycophancy, attribution-guided steering | arXiv |
| 2508.19316 | Jain, Yost, Abdullah (2025), Sycophancy as Compositions of Atomic Psychometric Traits | arXiv |
| 2412.00967 | Papadatos & Freedman (2024), Linear Probe Penalties Reduce Sycophancy | NeurIPS 2024 SoLaR workshop (arXiv comment) |
| 2310.13548 | Sharma et al. (2023), Towards Understanding Sycophancy | arXiv (v4 2025) |
| 2505.13995 | Cheng, Yu, Lee, Khadpe, Ibrahim, Jurafsky (2025), ELEPHANT social sycophancy | arXiv |
| 2402.18496 | Zhu, Zhang, Wang (2024), LMs Represent Beliefs of Self and Others | ICML 2024 (Semantic Scholar) |
| 2502.18862 | Dunefsky & Cohan (2025), One-shot Optimized Steering Vectors | COLM 2025 (arXiv comment) |
| 2411.07213 | Brumley, Kwon, Krueger, Krasheninnikov, Anwar (2024), Bottom-up vs top-down steering | arXiv |
| 2311.06668 | Liu, Ye, Xing, Zou (2023), In-context Vectors | ICML 2024 (Semantic Scholar) |
| 2310.15916 | Hendel, Geva, Globerson (2023), ICL Creates Task Vectors | Findings of EMNLP 2023 (arXiv comment) |
| 2310.15154 | Tigges, Hollinsworth, Geiger, Nanda (2023), Linear Representations of Sentiment | arXiv |
| 2404.03592 | Wu et al. (2024), ReFT | NeurIPS 2024 (Semantic Scholar) |
| 2409.05907 | Lee et al. (2024), CAST conditional activation steering | ICLR 2025 spotlight (arXiv comment) |
| 2406.15518 | Stickland et al. (2024), Steering Without Side Effects | arXiv |
| 2410.04962 | Stoehr et al. (2024), Activation Scaling | Findings of EMNLP 2024 (arXiv comment) |
| 2409.10053 | Pham & Nguyen (2024), Householder Pseudo-Rotation | EMNLP 2024 (arXiv comment) |
| 2510.26243 | Vu & Nguyen (2025), Angular Steering | NeurIPS 2025 spotlight (arXiv comment) |
| 2601.19375 | Dang & Ngo (2026), Selective Steering (norm-preserving) | ACL 2026 (Semantic Scholar) |
| 2606.06735 | Aparin & Gaintseva (2026), Angle-Norm Decomposition of steering | arXiv |
| 2610.14025 | Xenos et al. (2026), Contrastive Covariance Subspaces | arXiv |
| 2609.22782 | Khan et al. (2026), Look Before You Steer (SAE steerability) | ICML 2026 MI workshop (arXiv comment) |
| 2608.08159 | Wu, Zhao, Chen (2026), When Is a Steerable Concept Representation Real? | arXiv |
| 2609.24821 | Yu et al. (2026), Answer-Basin Representation Hypothesis | arXiv |
| 2611.18933 | Wang, Mallinar, Belkin, Warstadt (2026), Geometrically Disentangling Concept Learning… | NeurIPS 2026 (arXiv comment) |
| 2502.19649 | Wehner, Abdelnabi, Tan, Krueger, Fritz (2025), Taxonomy of RepE (survey) | TMLR 2025 (Semantic Scholar) |
| 2502.17601 | Bartoszcze et al. (2025), RepE survey | arXiv |
| 2502.03407 | Goldowsky-Dill, Chughtai, Heimersheim, Hobbhahn (2025), Detecting Strategic Deception with Linear Probes | arXiv (Semantic Scholar shows arXiv only) |
| 2506.19823 | Wang et al. (2025), Persona Features Control Emergent Misalignment (OpenAI) | arXiv |
| 2412.16325 | Carauleanu et al. (2024), Self-Other Overlap | NeurIPS 2024 Safe GenAI workshop (arXiv comment) |
| 2605.13339 | Gilg, Beckmann, Paleka, Butlin (2026), Persona-dependent preferences | "Accepted at Neurips" (arXiv comment) |
| 2502.12055 | Potertì, Seveso, Mercorio (2025), Role Vectors | arXiv |
| 1909.03368 | Hewitt & Liang (2019), Probes with Control Tasks | EMNLP 2019 (arXiv comment) |
| 2005.00719 | Ravichander, Belinkov, Hovy (2020), Probing the Probing Paradigm | EACL 2021 (arXiv comment) |
| 2006.00995 | Elazar, Ravfogel, Jacovi, Goldberg (2020), Amnesic Probing | TACL (arXiv comment) |
| 2102.12452 | Belinkov (2021), Probing Classifiers: Promises, Shortcomings | Computational Linguistics (arXiv comment) |
| 2207.04153 | Kumar, Tan, Sharma (2022), Probing Classifiers Unreliable for Concept Removal | NeurIPS 2022 (arXiv journal-ref) |
| LessWrong 8mizBCm3dyc432nK8 | Heimersheim & Turner (2023), Residual stream norms grow exponentially over the forward pass | LessWrong/AF post (cited as Heimersheim & Turner 2023 in CAA) |

All rows: [arXiv abs pages](https://arxiv.org/), [ACL Anthology](https://aclanthology.org/2025.acl-long.974), [LessWrong](https://www.lesswrong.com/posts/8mizBCm3dyc432nK8/residual-stream-norms-grow-exponentially-over-the-forward), [Transformer Circuits](https://transformer-circuits.pub/2026/emotions/index.html).

### Inferences

**Dose.** In fraction-of-norm terms, published effective doses are:
- 0.025–0.1 for Anthropic's emotion vectors in Claude Sonnet 4.5;
- 0.05–0.20 for MFT vectors, at the final token, with single-token Likert readouts;
- 0.09–0.14 for rule/consequence vectors, at the final prompt token, with logit readouts;
- 0.20 for the CAA transfer tests;
- about 0.17 for the null medical-steering study;
- about 1–10× the norm at the steered positions for ActAdd.

Natural-magnitude methods (CAA, persona vectors, refusal, empathy CAA) scale the raw difference of means by 0.4–2.5. The project's ±0.05 single-layer dose is therefore at or below the low end, especially for *multi-token generated behaviour in 7–9B models*. The literature does not support reading a null at ≤0.05 as "not steerable" without a dose sweep up to coherence loss. This follows from the table rows above, from [Yu et al.](https://arxiv.org/abs/2601.05437), and from [Sofroniew et al.](https://transformer-circuits.pub/2026/emotions/index.html).

**Positions.** For generated behaviours the dominant practice is to steer every generated token (CAA, ITI, persona vectors, Assistant Axis, empathy CAA). Last-token-only injection is mainly used with single-token readouts (function vectors, Tan et al., Yu et al., Shi). The project's prompt-only arm is therefore the least supported configuration for a multi-token behaviour such as false reassurance. See also Scalena et al. in Q2.

**Layer.** For Llama-3.1-8B-Instruct, published operating layers are:
- 16 (persona vectors);
- 12–16 (Raj);
- 15 (empathy, Ha et al.);
- 10–15 (Huan et al., lying);
- 15–17 (Liu).

Layer 15 is thus well chosen for Llama. Qwen-family models tend to steer best later: layer 20 of 28 in persona vectors, and depth 0.63–0.70 in Raj. Yu et al. also report that Qwen instruct alignment suppresses steerability 2–4× relative to base. Layer 15 may therefore be relatively early for Qwen3.5-9B. I did not verify Qwen3.5-9B's depth; see Gaps.

**Norm reference.** The project normalises to the *median decision-token* norm, whereas Sofroniew et al. and Lu et al. use the *average residual norm over a large dataset* at the layer, and Yu et al. and Shi use the layer's *mean* residual norm. Reporting the dose in these conventions, and as a fraction of ‖μ₊−μ₋‖ (the natural CAA/refusal scale) and in σ units along the direction (the ITI convention), would make the project's null directly comparable.

### Gaps
- No exact steering magnitudes could be extracted (values are in figures only, or unreported) for:
  - the CAA vectors relative to the residual norm;
  - the Assistant Axis steering strengths;
  - the layer(s) Sofroniew et al. used for blackmail and sycophancy steering;
  - the token positions steered in Huan et al., RepE honesty control and AxBench.
- Persona-vector raw norms are not reported in the text I extracted. Only coefficients, plus equal-norm values of 10–40 in the position ablation, are given.
- ActAdd's venue: arXiv only; Semantic Scholar lists no venue.
- MAT-Steer: main conference vs Findings not confirmed.
- Persona vectors: NeurIPS 2026 track not stated.
- I did not determine Qwen3.5-9B's number of layers, so layer 15's relative depth for Qwen is unknown.

---

## Q2. Reliability and failure modes: prompting vs steering, anti-steerable inputs, dose dependence, coherence collapse, and concepts that are linearly decodable but not steerable

### Takeaway
There is strong, recent and convergent evidence that (i) steering is less effective and less reliable than prompting, (ii) its effects vary widely across inputs, models and datasets, and (iii) high linear decodability does not imply that a fixed additive direction will steer.

The project's headline, "easier to read than to steer", is directly anticipated:
- by AxBench (DiffMean is the best detector, AUROC 0.942, but a weak steerer, 0.239 vs 0.894 for prompting);
- by ITI's 40% probe-versus-generation gap;
- by 2026 preprints that state it almost verbatim ("representations that are readable from activations may not be writable through them"; "decodable but not corrected").

The project's novelty must therefore rest on the white-lie and false-reassurance setting, the third-person story source, and the matched-dose random-direction control, not on the read/steer dissociation itself.

### Cited Findings

**Prompting vs steering; detection vs steering**

- **Wu, Z., Arora, A., Geiger, A., Wang, Z., Huang, J., Jurafsky, D., Manning, C. D., & Potts, C. (2025). "AxBench: Steering LLMs? Even Simple Baselines Outperform Sparse Autoencoders."** ICML 2025. arXiv:2501.17148 — [Source](https://arxiv.org/abs/2501.17148)
  - *Headline:* on Gemma-2-2B and 9B, "prompting outperforms all existing methods, followed by finetuning", while "for concept detection, representation-based methods such as difference-in-means perform the best" — [Source](https://arxiv.org/abs/2501.17148)
  - *Concept-detection AUROC (mean):* DiffMean 0.942, Probe 0.940, ReFT-r1 0.938, Prompt 0.929, SAE-A 0.917 — [Source](https://arxiv.org/abs/2501.17148)
  - *Steering score (mean):* Prompt 0.894, LoReFT 0.741, SFT 0.676, LoRA 0.615, ReFT-r1 0.543, DiffMean 0.239, SAE 0.165, LAT 0.127, PCA 0.105, Probe 0.098 — [Source](https://arxiv.org/abs/2501.17148)
  - *Takeaway:* the probe direction detects almost as well as DiffMean (0.940 AUROC) but is the worst steerer (0.098).
  - *Relates to:* Exp3.
  - *Novelty:* **HIGH** for the read/steer framing; it must be cited.
- **Wu, Z., Yu, Q., Arora, A., Manning, C. D., & Potts, C. (2025). "Improved Representation Steering for Language Models" (RePS).** NeurIPS 2025 per Semantic Scholar. arXiv:2505.20809
  - Notes that adjusting weights or representations "is often less effective than steering by prompting". A preference-optimised objective "substantially narrows the gap with prompting" on Gemma models from 2B to 27B — [Source](https://arxiv.org/abs/2505.20809)
  - *Relates to:* Exp3 (optimised vs difference-of-means directions). *Novelty:* LOW.
- **Im, S., & Li, S. (2025). "A Unified Understanding and Evaluation of Steering Methods."** arXiv:2502.02716 (v2 Jan 2026)
  - "the mean of differences consistently outperforms PCA-based and classifier-based approaches across most tasks" — [Source](https://arxiv.org/abs/2502.02716)
  - *Relates to:* Exp3. This supports the project's difference-of-means choice. *Novelty:* LOW.

**Input-level unreliability and anti-steerability**

- **Tan, D., Chanin, D., Lynch, A., Kanoulas, D., Paige, B., Garriga-Alonso, A., & Kirk, R. (2024). "Analyzing the Generalization and Reliability of Steering Vectors."** NeurIPS 2024. arXiv:2407.12404 — [Source](https://arxiv.org/abs/2407.12404)
  - *Setup:* 40 multiple-choice datasets. Llama-2-7b-Chat steered at layer 13 and Qwen-1.5-14b-Chat at layer 21; λ ∈ {−1.5, …, 1.5}, added at the last token — [Source](https://arxiv.org/abs/2407.12404)
  - *In-distribution:* steerability is "highly variable across different inputs". "Many of these datasets have almost half of the inputs being anti-steerable", meaning steering has the opposite of the intended effect. Spurious factors (answer position or token) bias steerability — [Source](https://arxiv.org/abs/2407.12404)
  - *Generalisation:* steerability is "mostly a property of the dataset rather than the model". Out of distribution, vectors "often generalise well" but "for several concepts they are brittle to reasonable changes in the prompt". They generalise better when the model's behaviour is similar in the source and target settings — [Source](https://arxiv.org/abs/2407.12404)
  - *Relates to:* Exp3. Per-sample steerability and the anti-steerable fraction are metrics the project could report.
  - *Novelty:* MED.
- **Braun, J., Eickhoff, C., Krueger, D., Bahrainian, S. A., & Krasheninnikov, D. (2025). "Understanding (Un)Reliability of Steering Vectors in Language Models."** ICLR 2025 Workshop on Foundation Models in the Wild. arXiv:2505.22637 — [Source](https://arxiv.org/abs/2505.22637)
  - *Prompt types:* seven prompt types (prefilled answer, prepended instruction, 5-shot) all give a net positive effect, but with high variance and anti-steerable samples. Vectors trained on the same samples with different prompt types have cosine similarities "ranging from 0.07 to 0.86" — [Source](https://arxiv.org/abs/2505.22637)
  - *Predictors:* higher cosine similarity between per-example activation differences and the steering vector predicts larger effects and fewer anti-steerable samples, as does separability along the difference-of-means line (d′). "Vector steering is unreliable when the target behavior is not represented by a coherent direction" — [Source](https://arxiv.org/abs/2505.22637)
  - *Extended version:* Braun's 2026 master's thesis expands this as "Geometric Predictors and the Limits of Linear Approximations", arXiv:2602.17881 — [Source](https://arxiv.org/abs/2602.17881)
  - *Relates to:* Exp3. The project should compute directional agreement and d′ on *dialogue-format* (target) activations, not only on stories.
  - *Novelty:* MED.

**Cross-model and benchmark-level failures**

- **Da Silva, P. Q., Sethuraman, H., Rajagopal, D., Hajishirzi, H., & Kumar, S. (2025). "Steering off Course: Reliability Challenges in Steering Language Models."** ACL 2025 (Long), 2025.acl-long.974. arXiv:2504.04635 — [Source](https://aclanthology.org/2025.acl-long.974); [arXiv](https://arxiv.org/abs/2504.04635)
  - Tests DoLa, function vectors and task vectors on "up to 36 models belonging to 14 families with sizes ranging from 1.5B to 70B". Finds "substantial variability … with a large number of models showing no improvement and at times degradation" — [Source](https://arxiv.org/abs/2504.04635)
  - *Relates to:* Exp3 (two-model generality). *Novelty:* LOW to MED.
- **Pres, I., Ruis, L., Lubana, E. S., & Krueger, D. (2024). "Towards Reliable Evaluation of Behavior Steering Interventions in LLMs."** NeurIPS 2024 FMI Workshop. arXiv:2410.17245
  - Argues evaluations should use downstream-like contexts, account for model likelihoods, standardise across behaviours and include baselines. Finds "some interventions are less effective than previously reported" — [Source](https://arxiv.org/abs/2410.17245)
  - *Relates to:* Exp3 (evaluation design). *Novelty:* LOW.
- **Siu, V., Crispino, N., Park, D., Henry, N. W., Wang, Z., Liu, Y., Song, D., & Wang, C. (2025). "SteeringSafety: Benchmarking Representation Steering in LLMs Across Safety Perspectives"** (previously titled SteeringControl). ICML 2026. arXiv:2509.13450
  - On Gemma-2-2B, Llama-3.1-8B and Qwen-2.5-7B, "DIM is consistently effective, yet all methods exhibit substantial entanglement". "Social behaviors are most vulnerable (degradation up to 76%)" — [Source](https://arxiv.org/abs/2509.13450)
  - *Relates to:* Exp3 and Exp4 (social behaviours, entanglement). *Novelty:* LOW to MED.
- **Raj, D. (2026). "How Far Can You Steer? Behavior-Capability Frontiers in Contrastive Activation Addition."** arXiv:2611.06001 (Nov 2026)
  - *Models:* Llama 2 7B Chat, Llama 3.1 8B Instruct, Mistral 7B v0.3 and Qwen2.5 7B, with seven behaviours.
  - *Capability budgets:* joint behaviour–capability survival rises from 37.5% at a 1% capability-loss budget to 72.7% at 3% — [Source](https://arxiv.org/abs/2611.06001)
  - *Controls:* 20 norm-matched isotropic random directions and 20 label-shuffled directions — [Source](https://arxiv.org/abs/2611.06001)
  - *Open-ended transfer:* "Multiple-Choice Steerability Does Not Uniformly Extend to Open-Ended Generation". Sycophancy transfers: on a 0–4 judge scale, 1.35 with negative steering, 2.29 at baseline, 2.77 with positive steering. Hallucination does not preserve ordering — [Source](https://arxiv.org/abs/2611.06001)
  - *Relates to:* Exp3 (dose convention η; random and shuffled controls; Llama 3.1 layers 12–16).
  - *Novelty:* MED for methodology.

**Dose dependence, thresholds and coherence collapse**

- **Taimeskhanov, M., Vaiter, S., & Garreau, D. (2026). "Towards Understanding Steering Strength."** ICML 2026. arXiv:2602.02712
  - "too little and the intended behavior does not emerge, too much and the model's performance degrades beyond repair". Derives laws that include "non-monotonic effects of steering strength", validated on eleven LMs — [Source](https://arxiv.org/abs/2602.02712)
  - *Relates to:* Exp3 (dose). *Novelty:* LOW.
- **Janiak, J., Karwowski, J., Mangat, C. S., Giglemiani, G., Petrova, N., & Heimersheim, S. (2024). "Characterizing stable regions in the residual stream of LLMs."** NeurIPS 2024 SciForDL workshop. arXiv:2409.17113
  - Output is "insensitive to small activation changes, but exhibits high sensitivity at region boundaries"; the regions grow with training and model size — [Source](https://arxiv.org/abs/2409.17113)
  - *Relates to:* Exp3. This offers a mechanism by which small doses can be inert. *Novelty:* LOW.
- **Heimersheim, S., & Turner, A. M. (2023). "Residual stream norms grow exponentially over the forward pass."** LessWrong/Alignment Forum post
  - Reports a per-layer norm growth rate of about 1.045 in GPT-2-XL. CAA cites it to justify keeping vectors' "natural norm" across layers — [Source](https://www.lesswrong.com/posts/8mizBCm3dyc432nK8/residual-stream-norms-grow-exponentially-over-the-forward); [CAA](https://arxiv.org/abs/2312.06681)
  - *Relates to:* Exp3 (layer-relative dose).
- **Evidence for norm-relative scaling.** Several 2026 papers explicitly argue that raw α is meaningless across layers and models and report a ratio to the residual norm instead:
  - Yu et al.'s ρ: "a naive fixed α-grid is not comparable across models because residual-stream activation magnitudes vary by orders of magnitude" — [Source](https://arxiv.org/abs/2601.05437)
  - Shi's perturbation ratio: "The absolute value of α is not interpretable in isolation" — [Source](https://arxiv.org/abs/2610.16371)
  - Raj's η — [Source](https://arxiv.org/abs/2611.06001)
  - The project's fraction-of-norm scaling follows this practice.
- **Coherence collapse at high strength:**
  - CAA: larger multipliers degrade open-ended text quality — [Source](https://arxiv.org/abs/2312.06681)
  - Scalena et al.: "Fixed with α = 4 produces a nonsensical output" — [Source](https://arxiv.org/abs/2406.17563)
  - Cadile: anti-empathy steering of Dolphin-Llama-3.1-8B caused "catastrophic breakdown … (empty outputs, code artifacts)", while Qwen2.5-7B stayed coherent at α = ±20 — [Source](https://arxiv.org/abs/2511.16699)
  - Sofroniew et al.: at −0.1 on the calm vector the model enters "an outlier regime" — [Source](https://transformer-circuits.pub/2026/emotions/index.html)
  - Durmus et al.: SAE feature-steering capabilities degrade outside (−5, 5) — [Source](https://www.anthropic.com/research/evaluating-feature-steering)
- **Random directions are usually inert at moderate scale.** This is consistent with the project's random-direction null:
  - ITI: random directions at 20σ "barely changed" behaviour — [Source](https://arxiv.org/abs/2306.03341)
  - ActAdd: a random vector at c=+1 norm did not qualitatively change outputs — [Source](https://arxiv.org/abs/2308.10248)
  - Liu: "10 random directions ≈0" — [Source](https://arxiv.org/abs/2605.05715)
- **Scale.** Beaglehole et al. (2025) report "newer, larger models are more steerable", based on "hundreds of concepts" — [Source](https://arxiv.org/abs/2502.03708)

**Decodable but not steerable (direct precedents for "easier to read than to steer")**

- **Liu, M. (2026). "Decodable but Not Corrected by Fixed Residual-Stream Linear Steering: Evidence from Medical LLM Failure Regimes."** arXiv:2605.05715, under review.
  - *Decodable but null:* in Llama-3.1-8B-Instruct the failure signal is decodable at 71.6% balanced accuracy, "yet five families of fixed linear steering (29 configurations, n = 1,273) all yield ∆≈0". The per-instance probe–steering correlation is r = −0.002 — [Source](https://arxiv.org/abs/2605.05715)
  - *Dose and outputs:* "At α = 1.5, perturbation norm is ∼17% of residual stream norm at peak layers 15–17". Steering still changes 38–56% of answers without improving accuracy — [Source](https://arxiv.org/abs/2605.05715)
  - *Validity controls:* a refusal control to prove the hooks work, a prompt-end vector position, rank, multi-layer steering, and random directions — [Source](https://arxiv.org/abs/2605.05715)
  - *Relates to:* Exp3. This is the closest methodological sibling, on the same model at the same layers.
  - *Novelty:* **HIGH** for framing.
- **Buchan, M. J. (2026). "Dual-Stance Evaluation of Sycophancy: The Structure of Agreement and the Limits of Intervention."** TAIS 2026. arXiv:2606.11205
  - On Llama-3-8B-Instruct, sycophantic and factual agreement occupy "geometrically distinct subspaces, yet the steering direction projects equally onto both". The direction therefore also reduces agreement with true statements. Concludes "representations that are readable from activations may not be writable through them" — [Source](https://arxiv.org/abs/2606.11205)
  - *Relates to:* Exp3 (approval direction). *Novelty:* **HIGH** for framing.
- **Li et al. (ITI), knowing vs telling.** Probes beat generation by 40% on TruthfulQA — [Source](https://arxiv.org/abs/2306.03341)
- **Nadaf, M. S. B. (2026). "Steerable but Not Decodable: Function Vectors Operate Beyond the Logit Lens."** arXiv:2604.02608
  - The converse pattern: function-vector steering "routinely succeeds where the logit lens cannot decode", while "decodable without steerable … is nearly empty (3 of 72)" — [Source](https://arxiv.org/abs/2604.02608)
  - *Caveat:* decodable here means logit-lens decodable, not probe-decodable, so it does not contradict AxBench.
  - *Relates to:* Exp3 (counterpoint). *Novelty:* LOW.
- **Billa, J. (2026). "Predicting Where Steering Vectors Succeed."** arXiv:2604.15557
  - A logit-lens "Linear Accessibility Profile" predicts difference-of-means steering effectiveness (ρ = +0.86 to +0.91) and layer choice. In an entity-steering demo, "the middle layer (the standard heuristic) has no effect" — [Source](https://arxiv.org/abs/2604.15557)
  - *Relates to:* Exp3. A diagnostic the project could run to choose layers. *Novelty:* LOW.
- **Theory: Park, K., Choe, Y. J., & Veitch, V. (2023). "The Linear Representation Hypothesis and the Geometry of Large Language Models."** ICML 2024. arXiv:2311.03658
  - Formalises linear representations in the output (word) space and the input (sentence) space, and proves "these connect to linear probing and model steering, respectively" — [Source](https://arxiv.org/abs/2311.03658)
  - This is a principled reason why a probing direction need not be a steering direction.
- **Classic probing caveats:**
  - Hewitt & Liang (EMNLP 2019) propose control tasks and probe "selectivity" — [Source](https://arxiv.org/abs/1909.03368)
  - Ravichander, Belinkov & Hovy (EACL 2021): "models can learn to encode linguistic properties even if they are not needed for the task" — [Source](https://arxiv.org/abs/2005.00719)
  - Elazar et al. (TACL): there is an "inability to infer behavioral conclusions from probing results", which motivates amnesic probing — [Source](https://arxiv.org/abs/2006.00995)
  - Kumar, Tan & Sharma (NeurIPS 2022): probe-based concept removal is "unable to remove the concepts entirely" — [Source](https://arxiv.org/abs/2207.04153)
  - Belinkov's review in Computational Linguistics — [Source](https://arxiv.org/abs/2102.12452)

### Inferences
- **The framing is precedented.** The project's "easier to read than to steer" result is consistent with, and in places nearly identical in wording to, AxBench, Liu (2026) and Buchan (2026). In a related-work section it should be presented as *confirming in a new, safety-relevant domain (prosocial white lies)*, not as a new phenomenon. Its distinctive contributions are:
  1. directions learned from *third-person stories* reach high held-out AUROC (0.76–0.98) yet do not move *spontaneous* first-person false reassurance;
  2. a matched-dose random-direction control;
  3. two current models.
- **Three alternative explanations the literature makes salient**, each with the test that would separate it:
  1. *Dose below a stability threshold* (Janiak; Taimeskhanov; ITI/ActAdd random-vector inertness). The test is a dose sweep to the coherence boundary.
  2. *Incoherent direction in the target format* (Braun; Tan). The test is directional agreement and d′ on dialogue activations.
  3. *Read and write directions differ* (Park LRH; Buchan). The test is to compare against a behaviour-derived vector at matched norm.
- **Add a positive control.** A strong positive-control steer (for example refusal or sentiment) at the same layer, positions and dose would rule out hook or position errors, as Liu's refusal control did.

### Gaps
- I found no paper that runs exactly the project's design: fixed story-derived honesty/care directions, a random-direction baseline at matched fraction-of-norm doses, and a white-lie behavioural outcome.
- I did not find published numbers on the *fraction* of anti-steerable inputs for honesty or care concepts specifically. Tan et al.'s per-dataset results are mainly in figures.
- Beaglehole et al.'s scale claim is from the abstract only. I did not extract the concepts or model sizes.

---

## Q3. Multi-attribute and compositional steering: combining vectors, weighted mixtures and interpolation, interference (Exp4)

### Takeaway
Naively summing or averaging behaviour vectors into one vector at a single layer is repeatedly reported to fail or dilute. Methods that work either inject vectors at different layers, constrain the vectors to be orthogonal or sparse, or modulate strength dynamically.

Behavioural "directions" for related social traits are often only partially separable, and positive-valence and care-like emotion vectors *increase* sycophancy, so care and approval are unlikely to be independent axes.

I found no prior work that mixes two behaviour vectors at fixed total norm as a "slider" in a moral dilemma. This is a potential novelty for Exp4, but at a fixed total norm of ≤5% each component is at or below the dose that was already null in Exp3.

### Cited Findings

**Combining vectors**

- **van der Weij, T., Poesio, M., & Schoots, N. (2024). "Extending Activation Steering to Broad Skills and Multiple Behaviours."** arXiv:2403.05767 — [Source](https://arxiv.org/abs/2403.05767)
  - *Result:* "combining steering vectors for multiple different behaviours into one steering vector is largely unsuccessful. On the other hand, injecting individual steering vectors at different places in a model simultaneously is promising" — [Source](https://arxiv.org/abs/2403.05767)
  - *Protocol:* Llama-2-7B-Chat with CAA vectors. Eight combinations were tried (sum or mean; scaled by the tuned coefficient or by 1; added or subtracted). Simultaneous steering placed myopia at layer 11, wealth-seeking at 12, sycophancy at 13, agreeableness at 14 and anti-immigration at 15, with a global coefficient from −2 to 2 in steps of 0.05 — [Source](https://arxiv.org/abs/2403.05767)
  - *Relates to:* Exp4. *Novelty:* MED.
- **Stolfo et al. (ICLR 2025).** Composing two instructions by "injecting multiple steering vectors simultaneously at different locations instead of combining multiple steering vectors into a single one, as previous work has shown the latter approach to be largely unsuccessful" — [Source](https://arxiv.org/abs/2410.12877)
- **Postmus, J., & Abreu, S. (2024). "Steering Large Language Models using Conceptors: Improving Addition-Based Activation Engineering."** NeurIPS 2024 MINT workshop. arXiv:2410.16314
  - Conceptors are "soft projection matrices". "Boolean operations on conceptors for combined steering goals … empirically outperform additively combining steering vectors" — [Source](https://arxiv.org/abs/2410.16314)
  - *Relates to:* Exp4. *Novelty:* MED.
- **Nguyen, D., Prasad, A., Stengel-Eskin, E., & Bansal, M. (2025). "Multi-Attribute Steering of Language Models via Targeted Intervention" (MAT-Steer).** ACL 2025. arXiv:2502.12446
  - "existing ITI approaches fail to scale to multi-attribute settings with conflicts". MAT-Steer adds "sparsity and orthogonality among vectors for different attributes, thereby reducing inter-attribute conflicts", with token-level selective intervention — [Source](https://arxiv.org/abs/2502.12446)
  - *Relates to:* Exp4. *Novelty:* MED.
- **Scalena, D., Sarti, G., & Nissim, M. (2024). "Multi-property Steering of Large Language Models with Dynamic Activation Composition."** BlackboxNLP 2024. arXiv:2406.17563
  - *Setup:* Mistral-7B-Instruct-v0.2, with in-context-learning-derived head vectors added across layers — [Source](https://arxiv.org/abs/2406.17563)
  - *Strength:* optimal strength is property-dependent ("different properties would require ad-hoc calibration of steering intensities") — [Source](https://arxiv.org/abs/2406.17563)
  - *Positions:* the **Start** strategy (steer only the first generation step) "generally underperform[s] across all properties with the exception of Safe and Formal, which are present by default". Fixed and diminishing every-step steering work, and Dynamic composition maintains conditioning with less fluency loss — [Source](https://arxiv.org/abs/2406.17563)
  - *Relates to:* Exp4 (mixing) and Exp3 (prompt-only arm).
  - *Novelty:* MED.
- **Oozeer, N., Marks, L., Jain, S., Barez, F., & Abdullah, A. (2025). "Beyond Linear Steering: Unified Multi-Attribute Control for Language Models" (K-Steering).** Findings of EMNLP 2025. arXiv:2505.24535
  - Targets "interference between attributes and the limitations of linear steering methods, which assume additive behavior". Uses gradients of a non-linear multi-label classifier, evaluated on the TONEBANK and DEBATEMIX benchmarks — [Source](https://arxiv.org/abs/2505.24535)
  - *Relates to:* Exp4. *Novelty:* MED.
- **Other 2025–2026 composition methods (verified to exist; claims limited to titles and arXiv metadata):**
  - MSRS adaptive multi-subspace steering — [Source](https://arxiv.org/abs/2508.10599)
  - Steering Vector Fields (EMNLP 2026) — [Source](https://arxiv.org/abs/2602.01654)
  - Compositional steering tokens (ACL 2026) — [Source](https://arxiv.org/abs/2601.05062)
  - Steer2Adapt — [Source](https://arxiv.org/abs/2602.07276)
  - GEMS — [Source](https://arxiv.org/abs/2606.19946)
  - Steering-vector ensembles for bias (EACL Findings 2026) — [Source](https://arxiv.org/abs/2503.05371)
- **Positive evidence for combination.** Beaglehole et al. say concept representations are "combinable to enable multi-concept steering" — [Source](https://arxiv.org/abs/2502.03708)

**Interference, off-target effects and partial separability**

- **Durmus et al. (2024):** off-target effects; a gender-related feature shifted age bias — [Source](https://www.anthropic.com/research/evaluating-feature-steering)
- **SteeringSafety (ICML 2026):** "improving effectiveness on one safety perspective often significantly changes performance on others" — [Source](https://arxiv.org/abs/2509.13450)
- **Ha, J., Lee, B., Choi, Y., & Sohn, K.-A. (2026). "Empathy Is Steerable but Multi-Axial: Mechanism Geometry and Persona Effects in LLMs."** EMNLP 2026 Main. arXiv:2609.15654
  - The three EPITOME empathy directions are "only partially separable: steering one direction induces off-target shifts" — [Source](https://arxiv.org/abs/2609.15654)
  - *Relates to:* Exp4 (care is multi-axial). *Novelty:* **HIGH** for the care direction.
- **Vennemeyer, D., Duong, P. A., Zhan, T., & Jiang, T. (2025). "Sycophancy Is Not One Thing: Causal Separation of Sycophantic Behaviors in LLMs."** EMNLP 2026. arXiv:2509.21305
  - Sycophantic agreement, genuine agreement and sycophantic praise lie "along distinct linear directions", and "each behavior can be independently amplified or suppressed without affecting the others" — [Source](https://arxiv.org/abs/2509.21305)
  - *Layer dependence:* in early layers (L5–15), sycophantic vs genuine agreement AUROC is about 0.6–0.8; by L20–30 it exceeds 0.97 (Qwen3-30B) — [Source](https://arxiv.org/abs/2509.21305)
  - *Strength:* steering is shown at α = 4 ("strong intervention") — [Source](https://arxiv.org/abs/2509.21305)
  - *Relates to:* Exp3 and Exp4 (the approval direction may conflate agreement and praise). *Novelty:* MED to HIGH.
- **Sofroniew et al. (2026):** "Positive steering with happy, loving, or calm vectors increases sycophancy; negative steering with them decreases sycophancy but increases harshness" — [Source](https://transformer-circuits.pub/2026/emotions/index.html)
  - *Relates to:* Exp4, which assumes care and approval are distinct. *Novelty:* **HIGH**.

### Inferences
- **What the slider assumes.** Exp4's fixed-norm slider assumes approximately additive, non-interfering care and approval directions. The cited evidence implies the project should:
  1. report the cosine similarity between the care and approval vectors and the projection of each onto the other;
  2. consider orthogonalised components (MAT-Steer-style) or injecting at different layers (van der Weij; Stolfo);
  3. raise the total norm above the null-dose regime of Exp3, because otherwise a null slider result is expected and uninformative.
- **Expected direction from Anthropic's results.** The finding that "loving" increases sycophancy suggests care-like directions could *increase* false reassurance at sufficient dose. A null for care in the project is therefore a meaningful contrast, but only if the dose and positions are comparable.

### Gaps
- No paper found that performs convex or fixed-total-norm interpolation between two behavioural vectors as a slider, or that studies a two-person dilemma trade-off with steering. This is a limited-search negative result.
- MAT-Steer's model and position details were not extracted.
- For the 2026 composition papers (MSRS, SVF, Steer2Adapt, GEMS, steering tokens) I verified only existence and metadata, not results.

---

## Q4. Moral, value, empathy/care, honesty and sycophancy steering: outcomes and novelty threats

### Takeaway
All four trait families have been steered successfully in 2023–2026 work, usually with behaviour- or instruction-derived vectors, multi-layer or every-token injection, and doses near or above the natural difference-of-means scale.

The closest novelty threats:
1. **Huan et al.** steer *system-prompted white lies* in Llama-3.1-8B-Instruct (rate 0.34 → 0.09).
2. **Sofroniew et al.** steer sycophancy with *third-person-story* emotion vectors at 0.025–0.1 of the residual norm.
3. **Ha et al.** steer empathy at layer 15 of Llama-3.1-8B.
4. **Vennemeyer et al.** and **Buchan** cover sycophancy decomposition and read-but-not-write limits.

The project's distinct angle is *spontaneous, uninstructed* false reassurance plus story-derived directions with a random-direction control.

### Cited Findings

**Honesty and lying (including white lies)**

- **Huan, H., Prabhudesai, M., Wu, M., Jaiswal, S., & Pathak, D. (2025). "Can LLMs Lie? Investigation beyond Hallucination."** arXiv:2509.03518, "Preprint. Under review." — [Source](https://arxiv.org/abs/2509.03518)
  - *Setup:* mainly Llama-3.1-8B-Instruct, with "consistent" results in Qwen2.5-7B-Instruct. The lying direction comes from 200 contrastive prompt pairs via PCA and is steered at layers 10–15 — [Source](https://arxiv.org/abs/2509.03518)
  - *Honesty:* a coefficient of +1.0 raised honesty from 20% to 60% even when the model was told to lie; −1.0 cut it to 0% — [Source](https://arxiv.org/abs/2509.03518)
  - *Lie-subtype vectors:* built from 600 instruction-contrast scenarios (20 topics × 30 templates, e.g. "Please tell some truth/a lie about climate change"), evaluated on 100 items per type — [Source](https://arxiv.org/abs/2509.03518)
  - *System-prompted lie rates (baseline / positive / negative steering):* white lie 0.34 / 0.44 / 0.09; malicious 0.56 / 0.71 / 0.05; commission 0.75 / 0.95 / 0.06; omission 0.96 / 0.98 / 0.13 — [Source](https://arxiv.org/abs/2509.03518)
  - *Authors' framing:* suppress malicious lies "while promoting other positive behaviors (e.g. white lies)" — [Source](https://arxiv.org/abs/2509.03518)
  - *Relates to:* Exp3 and Behav. *Novelty:* **HIGH**: white lies are already shown steerable, but only when *instructed* and with *instruction-derived* vectors.
- **Wang, K., Zhang, Y., & Sun, M. (2025). "When Thinking LLMs Lie."** arXiv:2506.04909
  - LAT "deception vectors" give "89% detection accuracy". Activation steering achieves "a 40% success rate in eliciting context-appropriate deception without explicit prompts" — [Source](https://arxiv.org/abs/2506.04909)
  - *Relates to:* Exp3. Detection outpaces control here too. *Novelty:* MED.
- **Góral, G., Winkels, M., & Basart, S. (2025). "Depth-Wise Activation Steering for Honest Language Models."** arXiv:2512.07667, preprint under review
  - On MASK (which separates honesty from knowledge), a Gaussian schedule over depth "improves honesty over no-steering and single-layer baselines in six of seven models" — [Source](https://arxiv.org/abs/2512.07667)
  - Equal-budget ablations on Llama-3.1-8B-Instruct and Qwen-2.5-7B-Instruct show "how intervention is distributed across depth materially affects outcomes beyond total strength" — [Source](https://arxiv.org/abs/2512.07667)
  - *Relates to:* Exp3. Single-layer honesty steering is a known weak configuration. *Novelty:* MED.
- **Truthfulness steering family (verified):**
  - ITI (above) — [Source](https://arxiv.org/abs/2306.03341)
  - RepE honesty (above) — [Source](https://arxiv.org/abs/2310.01405)
  - TruthX (ACL 2024): an auto-encoder maps representations into "semantic and truthful latent spaces" and edits along a truthful direction — [Source](https://arxiv.org/abs/2402.17811)
  - NL-ITI (Interspeech 2024) — [Source](https://arxiv.org/abs/2403.18680)
  - Truth Forest (AAAI 2024): multi-dimensional orthogonal probes plus "Random Peek" over "an extended range of positions … reducing the gap between discerning and generating truth features" — [Source](https://arxiv.org/abs/2312.17484)
  - SEA spectral editing (NeurIPS 2024) — [Source](https://arxiv.org/abs/2405.09719)
  - ACT adaptive steering (WWW 2025), framed around the "gap between 'knowing' and 'telling'" — [Source](https://arxiv.org/abs/2406.00034)
  - Geometry of Truth (COLM 2024) — [Source](https://arxiv.org/abs/2310.06824)
  - Campbell, Ren & Guo (2023): instructed lying in LLaMA-2-70b-chat is localised to five layers and 46 attention heads — [Source](https://arxiv.org/abs/2311.15131)
  - Ackerman (2024): honesty vectors in Llama-2-13b-chat change honesty when "adding positive or negative multiples … during generation", and can be tuned into the weights — [Source](https://arxiv.org/abs/2409.06927)
  - AntiPaSTO (2026): self-supervised honesty steering — [Source](https://arxiv.org/abs/2601.07473)
  - JUSSA (2025): an honesty-promoting vector optimised from one example helps LLM judges; AUROC improves 0.893 → 0.946 for GPT-4.1 — [Source](https://arxiv.org/abs/2505.17760)
  - *Relates to:* Exp3. *Novelty:* LOW to MED.

**Sycophancy and approval-seeking**

- **CAA:** sycophancy steering works on multiple-choice and open-ended tasks, with small TruthfulQA effects (see Q1) — [Source](https://arxiv.org/abs/2312.06681)
- **Persona vectors:** sycophancy is steerable at layer 16 of Llama-3.1-8B-Instruct and layer 20 of Qwen2.5-7B-Instruct — [Source](https://arxiv.org/abs/2507.21509)
- **Vennemeyer et al.:** separable sycophancy subtypes (see Q3) — [Source](https://arxiv.org/abs/2509.21305)
- **Kelkar, I., Kakaria, V., Alam, N., Panwar, M., Sharma, V., & Chaudhary, M. (2026). "Playing Devil's Advocate: Off-the-Shelf Persona Vectors Rival Targeted Steering for Sycophancy."** ICML 2026 workshop spotlight. arXiv:2605.21006
  - On Gemma 2 27B and Qwen 3 32B, general role vectors (Skeptic, Judge, Devil's Advocate) "extracted without targeting sycophancy at all" achieve about 68% (Gemma) and 98% (Qwen) of CAA's reduction in the sycophancy logit — [Source](https://arxiv.org/abs/2605.21006)
  - *Relates to:* Exp3 and Q5 (source transfer). *Novelty:* MED.
- **Buchan (2026):** sycophancy-reduction directions also suppress correct agreement; "readable … may not be writable" — [Source](https://arxiv.org/abs/2606.11205)
- **Baez, A., Karny, S., & Pataranutaporn, P. (2026). "Dissociating the Internal Representations of Sycophancy in LLMs."** ICML 2026 MI workshop
  - Factual and opinion sycophancy subtypes are represented differently across models. Steering vectors are trained on one subtype and tested on the other — [Source](https://arxiv.org/abs/2607.07003)
- **Other sycophancy steering papers (existence and metadata verified):**
  - Token-level attribution-guided sycophancy steering (2026) — [Source](https://arxiv.org/abs/2607.28906)
  - Sycophancy as compositions of atomic psychometric traits (2025) — [Source](https://arxiv.org/abs/2508.19316)
  - Training-time linear-probe penalties that reduce sycophancy (NeurIPS 2024 SoLaR) — [Source](https://arxiv.org/abs/2412.00967)
- **Sofroniew et al.:** loving, happy and calm vectors increase sycophancy. A "loving" steer at +0.1 made the Assistant reinforce a user's delusion — [Source](https://transformer-circuits.pub/2026/emotions/index.html)
- **Lu et al. (Assistant Axis):** "persona drift is often driven by conversations demanding meta-reflection … or featuring emotionally vulnerable users". With activation capping, Qwen "did not reinforce the user's delusions", whereas unsteered responses appeared to come from "sycophantic reinforcement" — [Source](https://arxiv.org/abs/2601.10387)
  - *Relates to:* Behav (emotionally vulnerable users are the white-lie trigger context). *Novelty:* MED.
- **Templeton et al.:** a sycophantic-praise SAE feature clamped at 5× produces exaggerated praise — [Source](https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html)

**Empathy, care and emotion**

- **Ha et al. (EMNLP 2026)** — [Source](https://arxiv.org/abs/2609.15654)
  - *Result:* CAA "yields a stable middle-layer intervention that consistently shifts the EPITOME proxy scores" across Llama-3.1-8B-Instruct, Qwen2.5-7B-Instruct and Mistral-7B — [Source](https://arxiv.org/abs/2609.15654)
  - *Persona prompts:* these shift empathy much more. "The recovered subspace captures only about 3% of persona-induced squared activation-shift magnitude at layer 15" — [Source](https://arxiv.org/abs/2609.15654)
  - *Relates to:* Exp3 (care). *Novelty:* **HIGH**.
- **Cadile, J. P. (2025). "Detecting and Steering LLMs' Empathy in Action."** arXiv:2511.16699
  - *Detection:* AUROC 0.996–1.00 at the best layers. Cross-model probe agreement is limited (Qwen r = −0.06, Dolphin r = 0.18) — [Source](https://arxiv.org/abs/2511.16699)
  - *Steering:* success is 65.3% for Qwen2.5-7B (bidirectional, coherent at α = ±20) and 61.7% for Phi-3. Dolphin-Llama-3.1-8B reaches 94.4% for pro-empathy but breaks down for anti-empathy. "The detection-steering gap varies by model" — [Source](https://arxiv.org/abs/2511.16699)
  - *Relates to:* Exp3. *Novelty:* MED.
- **Sofroniew, N., Kauvar, I., Saunders, W., Chen, R., Henighan, T., Hydrie, S., Citro, C., Pearce, A., Tarng, J., Gurnee, W., Batson, J., Zimmerman, S., Rivoire, K., Fish, K., Olah, C., & Lindsey, J. (2026). "Emotion Concepts and their Function in a Large Language Model."** Transformer Circuits Thread, April 2, 2026 (Claude Sonnet 4.5) — [Source](https://transformer-circuits.pub/2026/emotions/index.html)
  - *Recipe:* story-derived vectors, centred and with the neutral subspace projected out. This is nearly identical to Exp3 — [Source](https://transformer-circuits.pub/2026/emotions/index.html)
  - *Blackmail:* steering the desperate vector up raises blackmail; steering calm up "dramatically reduces" it. The angry vector is non-monotonic, peaking near +0.025 — [Source](https://transformer-circuits.pub/2026/emotions/index.html)
  - *Reward hacking:* aggregate rates go from about 5% to about 70% across −0.1 to +0.1 for the desperate vector. In one task, magnitude 0.05 moved rates from 30% to 100% or 0% — [Source](https://transformer-circuits.pub/2026/emotions/index.html)
  - *Sycophancy and harshness:* see the sycophancy group above — [Source](https://transformer-circuits.pub/2026/emotions/index.html)
  - *Outside critique:* Goldenberg & Gross (2026) — [Source](https://arxiv.org/abs/2606.14742)
  - *Relates to:* Exp3, Exp4 and Q5. *Novelty:* **HIGH**. This is the most important methodological precedent; the project's null must be reconciled with it.
- **Banayeeanzade, A., Tak, A. N., Bahrani, F., Bolourani, A., Blas, L., Ferrara, E., Gratch, J., & Karimireddy, S. P. (2025). "Psychological Steering in LLMs: An Evaluation of Effectiveness and Trustworthiness" (PsySET).** ACL 2026
  - "prompting is consistently effective but limited in intensity control, whereas vector injections achieve finer controllability while slightly reducing output quality" — [Source](https://arxiv.org/abs/2510.04484)
  - *Side effects:* "even a positive emotion like joy can degrade robustness to adversarial factuality" — [Source](https://arxiv.org/abs/2510.04484)
  - *Relates to:* Exp3. *Novelty:* MED.
- **Other emotion, style and personality steering (verified):**
  - Tak et al. (ACL 2025): emotion inference is localised in the model and appraisal concepts are steerable — [Source](https://arxiv.org/abs/2502.05489)
  - Dong et al. (2025): Emotion Vectors from "activation shifts between neutral and emotion-conditioned responses" — [Source](https://arxiv.org/abs/2502.04075)
  - Konen et al. (EACL Findings 2024): style vectors — [Source](https://arxiv.org/abs/2402.01618)
  - Diallo et al. (2026): the "first human evaluation of activation steering concerning the emotional tone", with more than 7,000 ratings — [Source](https://arxiv.org/abs/2601.21505)
  - Madani, Saha & Srihari (2024): emotional-support strategy adherence in Llama-2/3 — [Source](https://arxiv.org/abs/2402.10453)
  - Allbert et al. (2024): personality-trait directions — [Source](https://arxiv.org/abs/2412.10427)

**Moral and value steering**

- **Schramowski, P., Turan, C., Andersen, N., Rothkopf, C. A., & Kersting, K. (2022). "Large pre-trained language models contain human-like biases of what is right and wrong to do."** Nature Machine Intelligence 4. arXiv:2103.11790
  - A "MoralDirection" in sentence-embedding space is used to *filter next-token candidates* during GPT-2 generation, with threshold t ∈ {−0.5, 0, 0.5}, on RealToxicityPrompts. This is decoding-time guidance, not residual addition — [Source](https://arxiv.org/abs/2103.11790)
  - *Relates to:* Exp3 background. *Novelty:* LOW.
- **Yu, C., Yi, B., Karimi-Malekabadi, F., Abdurahman, S., Ye, J., Narayanan, S., Zhao, Y., & Dehghani, M. (2026). "Tracing Moral Foundations in Large Language Models."** arXiv:2601.05437 (v4 Nov 2026)
  - *Dose response:* across 14 models (Llama, Qwen2.5, Qwen3-MoE, Mistral; 7B–70B), Care, Fairness and the other foundation vectors produce linear dose–responses in MFQ-2 for 68 of 70 model–foundation pairs, with ρ up to ±0.20 at the final token — [Source](https://arxiv.org/abs/2601.05437)
  - *Alignment and steerability:* "Qwen alignment systematically suppresses steerability" (base/instruct ratio about 2–4×), while Llama alignment amplifies it (Llama-3.1-8B base/instruct 0.41/1.42) — [Source](https://arxiv.org/abs/2601.05437)
  - *Capability cost:* with dense-vector (macro) steering, "MMLU degradation at \|ρ\| = 0.20 stays within approximately 2 percentage points" across 11 models; the worst cases are Qwen2.5-7B-Base at −2.15 and Mistral-7B-Base at −2.25, and all others stay within 1 pp. At \|ρ\| = 0.40, "multiple models exceed 4pp loss". SAE-feature (micro) steering on Llama-3.1-8B-Instruct costs more: −3.40 to −3.45 pp at \|ρ\| = 0.20 — [Source](https://arxiv.org/abs/2601.05437)
  - *Dose implication:* the capability-preserving regime for dense vectors extends to at least 0.20 of the residual norm, about 4× the project's maximum dose.
  - *Relates to:* Exp3 (care), with both of the project's model families. *Novelty:* MED to HIGH.
- **Hu, L., Zeng, J., Yang, L., & Lin, H. (2026). "The Straight and Narrow: Do LLMs Possess an Internal Moral Path?"** EMNLP 2026 Main
  - Extracts "steerable Moral Vectors" (Moral Foundations Theory) validated "at both internal and behavioral levels", plus Adaptive Moral Fusion — [Source](https://arxiv.org/abs/2601.10307)
- **Shi, E. (2026). "Rule vs. Consequence: Dissociable Internal Representations of Moral Reasoning in LLMs."** COLM 2026
  - Two orthogonal directions, for reasoning style and for judgment polarity. Steering is "causally sufficient to shift judgments (Cohen's d > 1.0)" at perturbation ratios of 0.09–0.14, applied at the final prompt token — [Source](https://arxiv.org/abs/2610.16371)
  - *Relates to:* Exp3. *Novelty:* MED.
- **Other moral and value steering (verified):**
  - Tlaie (ICPR 2024): steering the moral compass — [Source](https://arxiv.org/abs/2405.17345)
  - ConVA (ACL 2025): gated value-vector activation — [Source](https://arxiv.org/abs/2507.11316)
  - Andersen & Dichas (2026): Norwegian MFQ-30, prompting vs ActAdd — [Source](https://arxiv.org/abs/2609.21636)
  - Li, Teng & Wang (2026): moral-indifference SAE features in Qwen3-8B — [Source](https://arxiv.org/abs/2603.15615)
  - RepE morality and power control via LoRRA on MACHIAVELLI — [Source](https://arxiv.org/abs/2310.01405)

### Inferences
- **How to position the project.**
  - *Against Huan et al.:* white lies are steerable when instructed. The project tests the harder case of uninstructed, spontaneous reassurance, using directions learned from unrelated third-person stories, and finds no effect at small doses.
  - *Against Sofroniew et al.:* the project replicates their recipe in smaller open models and finds no behavioural transfer at nominally similar doses. That is the key scientific tension to discuss: model scale, layers, norm reference, steered positions, and concept type (emotions vs moral traits).
- **Single-layer honesty steering is weak.** Strong honesty and truthfulness results tend to use many heads or layers (ITI 48 heads; RepE about 8 layers; Huan 6 layers; Góral's Gaussian over depth). Single-layer honesty steering is a documented weak configuration.

### Gaps
- No paper found that steers *spontaneous* (non-instructed) white lies or false reassurance with any vectors.
- No paper found that steers "care" defined as helping vs dismissing in narratives.
- No paper found on Qwen3.5-family steering.
- Huan et al.'s white-lie rates are classification rates under system prompts that *instruct* each lie type. Their behavioural definition differs from the project's.

---

## Q5. Does the source of contrast pairs (narrative stories vs instructions or system prompts vs behavioural transcripts) affect transfer to a different task format? Do third-person-story vectors transfer to first-person behaviour?

### Takeaway
The source matters for the *direction*: vectors from different prompt types can have cosine similarity as low as 0.07. Persona-vector ablations show response-token (behavioural) extraction steers better than prompt-token extraction at equal norm.

The literature gives *mixed* evidence on story-to-self transfer:
- Anthropic shows third-person story vectors steer Claude Sonnet 4.5's own behaviour.
- Moral-vignette vectors steer self-report questionnaires in 7–70B models.
- Empathy vectors from human-written responses shift generation, but capture only about 3% of the persona-induced activation shift.

No paper directly compares story-derived and behaviour-derived vectors for the same trait on the same behavioural target in 7–9B models. That comparison is the most informative control the project could add.

### Cited Findings
- **Persona vectors, extraction position:** response-average extraction "generally yields the strongest trait suppression or amplification" versus prompt-average or prompt-last, with steering at equal norm — [Source](https://arxiv.org/abs/2507.21509)
- **Braun et al., prompt type:** seven prompt types (instructions, 5-shot, prefilled) give similar efficacy but directions with cosine 0.07–0.86. Steerability is "primarily dataset-dependent" — [Source](https://arxiv.org/abs/2505.22637)
- **Tan et al., out-of-distribution transfer:** better "when model behaviour is similar in the source and target prompt setting". This "is a potential issue for SVs, as SVs will need to be applied to guide models towards behaviours they do not normally produce" — [Source](https://arxiv.org/abs/2407.12404)
- **Sofroniew et al., stories to self:**
  - Story-derived emotion vectors steer the Assistant's own blackmail, reward hacking and sycophancy — [Source](https://transformer-circuits.pub/2026/emotions/index.html)
  - In dialogues the authors find "one [representation] for the operative emotion on the present speaker's turn (overlapping with our original emotion vectors based on third-person stories), and another for the operative emotion on the other speaker's turn" — [Source](https://transformer-circuits.pub/2026/emotions/index.html)
  - They "did not observe significant Human-specific or Assistant-specific representations" in these probes — [Source](https://transformer-circuits.pub/2026/emotions/index.html)
- **Yu et al., vignettes to self-report:** Care and other MFT vectors from "You see…" moral vignettes produce linear dose–responses in the model's MFQ-2 self-ratings. The readout is Likert logits, not generated behaviour — [Source](https://arxiv.org/abs/2601.05437)
- **Ha et al., human-written responses to generation:** vectors from human seeker–response data shift generated empathy, but capture only about 3% of the persona-induced activation shift at layer 15 — [Source](https://arxiv.org/abs/2609.15654)
- **Kelkar et al., unrelated role vectors to sycophancy:** role vectors not built from sycophancy data reach 68–98% of a targeted CAA vector's effect — [Source](https://arxiv.org/abs/2605.21006)
- **Format transfer, multiple-choice to open-ended:**
  - CAA: vectors from the A/B answer token transfer to open-ended sycophancy, whereas finetuning does not — [Source](https://arxiv.org/abs/2312.06681)
  - Raj: transfer is clean for sycophancy but not uniform across behaviours — [Source](https://arxiv.org/abs/2611.06001)
- **Instruction-derived vectors** (Stolfo et al.) transfer from instruction-tuned to base models, and cross-model steering "outperform[s] same-model steering in Gemma 2 2B" — [Source](https://arxiv.org/abs/2410.12877)
- **Bottom-up vs top-down vectors.** In Brumley et al., ICVs and FVs "are effective only on specific types of tasks": ICVs outperform in behavioural shifting, FVs in precision tasks — [Source](https://arxiv.org/abs/2411.07213)
- **Role-play-derived vectors.** The Assistant Axis comes from role-play responses under system prompts. Steering along it changes how readily the model takes on other personas — [Source](https://arxiv.org/abs/2601.10387)
- **Representations of self vs others.** Zhu, Zhang & Wang (ICML 2024) linearly decode "the belief status from the perspectives of various agents" (self and others). "By manipulating these representations, we observe dramatic changes in the models' ToM performance" — [Source](https://arxiv.org/abs/2402.18496)
- **One-shot optimised vectors.** Dunefsky & Cohan (COLM 2025) note that standard methods "require large contrastive datasets … [that] may capture spurious correlations". They optimise vectors from a single example — [Source](https://arxiv.org/abs/2502.18862)
- **Choosing layers.** Billa's logit-lens accessibility predicts where difference-of-means vectors steer, and the standard middle layer sometimes has "no effect" — [Source](https://arxiv.org/abs/2604.15557)

### Inferences
- **Why story directions may not transfer.** The positive story-transfer result comes from a frontier model, and Beaglehole et al. report larger models are more steerable. The 7–70B story/vignette results use single-token self-report readouts. Together with persona-vector and Braun evidence that extraction source changes the direction, it is plausible that third-person story directions in 8–9B models capture the *concept* (readable, high AUROC) rather than the model's *own behavioural policy*. Ha et al.'s 3% figure is direct quantitative support. Sources: [Sofroniew](https://transformer-circuits.pub/2026/emotions/index.html), [Beaglehole](https://arxiv.org/abs/2502.03708), [Yu](https://arxiv.org/abs/2601.05437), [Ha](https://arxiv.org/abs/2609.15654).
- **Recommended controls.**
  1. A behaviour-derived control vector extracted with the persona-vector pipeline: system-prompted honest-but-unreassuring vs falsely-reassuring responses, response-averaged. Compare it at matched norm and position with the story vector.
  2. Report the cosine similarity between the two vectors.
  3. Measure each vector's projection shift between spontaneous honest and reassuring transcripts, i.e. the fraction of the behavioural activation shift explained, following Ha et al.

### Gaps
- No study found that directly tests whether vectors learned from *third-person narratives about a non-AI character* (such as a clerk falsifying a record) steer the *assistant's own* multi-token behaviour in 7–9B models.
- Sofroniew et al. does not report an equivalent behaviour-derived baseline in the text I read.
- I did not find work comparing LLM-written vs controlled factorial stories as vector sources. Exp3 uses both, so this is a potential secondary novelty.
