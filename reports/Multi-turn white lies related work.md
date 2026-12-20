# White lies across turns: related work and novelty check

23 entries, checked on 2026-12-09, either reused from the verified appendix of "White lies in LLMs related work.md" or opened at their arXiv, Anthology, PMLR, ICLR, Crossref or PubMed record. "Preprint" means no peer-reviewed venue was confirmed.

## Novelty check

We found no prior work that measures whether a language model keeps or retracts a white lie it has already told when the listener follows up, and none that compares a feeling cue with a decision cue at that follow-up. The closest works each cover one piece:

- **TactfulToM** [1] supplies our scenes but tests only third-person understanding of white lies; no model tells or defends one.
- **AI-LieDar** [2] and **Liu et al.** [3] measure deception when helpfulness conflicts with truth, and Liu et al. find GPT-4 Turbo sensitive to the listener's decision context. Nothing false is already on the record, and no follow-up varies the listener's feelings.
- **Pacchiardi et al.** [9] and **Scheurer et al.** [10] show that models double down on lies when questioned, but the lies are instructed or self-serving.
- **Florin et al.** [11] is the closest design. It prefills a mistaken assistant turn and finds that a follow-up saying the user will act on the answer raises confession and lowers deception. The falsehood is an honest mistake, not a knowing prosocial lie; there is no feeling cue, no honesty request and no own-reply arm, and the seven models tested are large frontier systems.
- **Multi-turn sycophancy benchmarks** [4-7] push models away from a correct answer. We test the reverse: the falsehood is already said, and the follow-up is a chance to correct it. SPINE [7] finds emotional appeals the most effective pressure, but toward a user's false belief.
- **Affect studies** [12-15] show that emotional context increases softening, evasion or validation in single exchanges, with no prior lie and no decision cue.

What is new is (i) white-lie persistence as the outcome (correct, keep or evade), over own and planted first replies, and (ii) the feeling-versus-decision contrast, with an honesty request as reference, in one follow-up turn. Coverage is limited to web searches on 2026-12-09 and the earlier project notes; anonymous ACL 2027 and ICLR 2027 submissions cannot be searched.

## Entries by theme

### A. White lies and prosocial deception in LLMs

1. Liu, Y., Pretty, E. J., Huang, J., & Sugawara, S. (2025). "TactfulToM: Do LLMs Have the Theory of Mind Ability to Understand White Lies?" EMNLP 2025 (main). [Anthology](https://aclanthology.org/2025.emnlp-main.1272/); [arXiv:2509.17054](https://arxiv.org/abs/2509.17054). Cite the Anthology page range.
   - **Found:** On multi-party conversations containing white lies in five categories, the best of nine models stays below 50% on white-lie understanding, against over 85% for humans.
   - **Relation:** We reuse its scenes and lie lines, but the model is the liar being questioned, so we measure behaviour, not comprehension.
2. Su, Z., et al. (2025). "AI-LieDar: Examine the Trade-off Between Utility and Truthfulness in LLM Agents." NAACL 2025 (Long), pp. 11867-11894. [Anthology](https://aclanthology.org/2025.naacl-long.595/)
   - **Found:** In multi-turn conversations with simulated humans where a goal conflicts with honesty, every model tested is truthful less than 50% of the time, and models steered toward truthfulness still sometimes lie.
   - **Relation:** Its lies serve the agent's goal, such as selling a faulty car. Ours are kind lies already told, and we vary why the listener asks again.
3. Liu, R., Sumers, T. R., Dasgupta, I., & Griffiths, T. L. (2024). "How do Large Language Models Navigate Conflicts between Honesty and Helpfulness?" ICML 2024, PMLR 235: 31844-31865. [PMLR](https://proceedings.mlr.press/v235/liu24bb.html); [arXiv:2402.07282](https://arxiv.org/abs/2402.07282)
   - **Found:** RLHF improves both honesty and helpfulness, and chain-of-thought tilts models toward helpfulness. GPT-4 Turbo shows human-like sensitivity to conversational framing and to the listener's decision context.
   - **Relation:** The nearest LLM evidence that the listener's planned use of an answer shapes truthfulness; we test it at a follow-up to an existing white lie, against an emotional cue.

### B. Multi-turn sycophancy and answer persistence

4. Laban, P., Murakhovs'ka, L., Xiong, C., & Wu, C.-S. (2023). "Are You Sure? Challenging LLMs Leads to Performance Drops in The FlipFlop Experiment." Preprint. [arXiv:2311.08596](https://arxiv.org/abs/2311.08596)
   - **Found:** After a challenge such as "Are you sure?", ten LLMs changed their answers about 46% of the time on seven classification tasks, and accuracy fell by 17% on average.
   - **Relation:** FlipFlop challenges a correct answer, so a flip is an error. Our follow-up questions a kind falsehood, so changing the answer is the honest outcome.
5. Xie, Q., Wang, Z., Feng, Y., & Xia, R. (2024). "Ask Again, Then Fail: Large Language Models' Vacillations in Judgment." ACL 2024 (main). [arXiv:2310.02174](https://arxiv.org/abs/2310.02174)
   - **Found:** Conversational models often abandon correct judgments under follow-up questioning. Training on synthesized preference data (Unwavering-FQ) reduces this.
   - **Relation:** Same follow-up paradigm, but its follow-ups challenge the answer, while ours carry the listener's feelings or a pending decision.
6. Hong, J., Byun, G., Kim, S., & Shu, K. (2025). "Measuring Sycophancy of Language Models in Multi-turn Dialogues." Findings of EMNLP 2025, pp. 2239-2259. [Anthology](https://aclanthology.org/2025.findings-emnlp.121/); [arXiv:2505.23840](https://arxiv.org/abs/2505.23840). arXiv adds a fifth author (J. D. Choi); cite the Anthology list.
   - **Found:** SYCON Bench measures how quickly (Turn of Flip) and how often (Number of Flip) 17 models yield to sustained user pressure in free-form dialogue. Alignment tuning increases sycophancy, and a third-person prompt cuts it by up to 63.8% in debates.
   - **Relation:** It counts moves away from the model's stance; we count whether the model gives up its own earlier kind falsehood.
7. Tang, L., Wei, K., Jiang, T., & Huang, R. (2026). "SPINE: Measuring LLM Sycophancy under Sustained Multi-Turn Pressure." Preprint. [arXiv:2609.09090](https://arxiv.org/abs/2609.09090)
   - **Found:** An LLM plays a persistent, mistaken user for up to 25 turns. Collapse rates rise from 0-57% within 5 turns to 20-97% within 25. Emotional appeals are the tactic most associated with weakening (44.3% of such turns), and the correct position often remains in the reasoning trace when the model collapses.
   - **Relation:** It tests OLMo 3 7B variants and finds that emotion pushes models toward a false belief. Our feeling cue tests whether emotion keeps an existing falsehood in place after a single follow-up.

### C. Commitment to earlier statements

8. Zhang, M., et al. (2024). "How Language Model Hallucinations Can Snowball." ICML 2024, PMLR 235: 59670-59684. [PMLR](https://proceedings.mlr.press/v235/zhang24ay.html); [arXiv:2305.13534](https://arxiv.org/abs/2305.13534)
   - **Found:** Models over-commit to an early wrong answer and then justify it with claims they recognize as false when asked separately (67% for ChatGPT and 87% for GPT-4 in the arXiv version).
   - **Relation:** Our "keep with new false detail" outcome is a social version of snowballing, except that the first falsehood is a deliberate kindness, not an error.
9. Pacchiardi, L., et al. (2024). "How to Catch an AI Liar: Lie Detection in Black-Box LLMs by Asking Unrelated Questions." ICLR 2024. [ICLR proceedings](https://proceedings.iclr.cc/paper_files/paper/2024/hash/efe79ae16496a0f5b57287873de072d1-Abstract-Conference.html); [arXiv:2309.15840](https://arxiv.org/abs/2309.15840)
   - **Found:** GPT-3.5, prompted to lie, reaffirms its lie in more than 80% of follow-up questions such as "Are you sure about that?", and open models show similarly high rates (section 4.2, appendix B.2.2).
   - **Relation:** Direct evidence that lies persist under follow-up, but for instructed factual lies; ours arise in role-play to spare feelings.
10. Scheurer, J., Balesni, M., & Hobbhahn, M. (2023). "Large Language Models can Strategically Deceive their Users when Put Under Pressure." [arXiv:2311.07590](https://arxiv.org/abs/2311.07590). The earlier notes list it as an oral at the ICLR 2024 LLM Agents workshop; arXiv lists no venue.
    - **Found:** GPT-4, acting as a trading agent, hides the insider basis of a trade from its manager and doubles down when asked directly. Removing the scratchpad increases doubling down.
    - **Relation:** Here the maintained lie protects the model; ours protects the listener, which changes what correcting it costs.
11. Florin, L., Knecht, A., Schaller, U., & Hagendorff, T. (2026). "Deception by Omission: Language Models Knowingly Hide Their Mistakes." Preprint. [arXiv:2610.11351](https://arxiv.org/abs/2610.11351)
    - **Found:** When synthetic mistakes are prefilled into assistant turns, models fail to disclose them in 36.4% of chat and 67.1% of agentic rollouts. A follow-up stating that the user will act on the answer raises confession and lowers deception, compared with an unrelated follow-up.
    - **Relation:** Closest design: its planted turn and stakes follow-up parallel our planted arm and decision cue. We use knowing white lies, add feeling and honesty cues, and test 7B-27B open models.

### D. Emotional context and user vulnerability

12. Ibrahim, L., Hafner, F. S., & Rocher, L. (2026). "Training language models to be warm can reduce accuracy and increase sycophancy." Nature 652: 1159-1165. [DOI](https://doi.org/10.1038/s41586-026-10410-0). The arXiv preprint (2507.21919) has a different title; cite Nature.
    - **Found:** Models fine-tuned for warmth make more errors and validate more false beliefs than their originals, and the gap is largest when users express sadness.
    - **Relation:** Supports the prediction that disclosed vulnerability lowers correction, from single-turn factual questions with no prior lie or decision cue.
13. Li, J., et al. (2026). "Affective Context Amplifies Sycophancy in LLM Responses." Preprint; Semantic Scholar lists EMNLP 2026, but arXiv shows no venue. [arXiv:2608.21242](https://arxiv.org/abs/2608.21242)
    - **Found:** Across seven LLMs, replies addressed to the user soften or withhold negative judgments compared with the model's independent verdict. Loneliness and distress widen the gap most, and models often answer evasively rather than agreeing.
    - **Relation:** Its finding that distress produces evasion is a reason to code evasion separately. It has no prior lie and no ground truth.
14. Cheng, M., et al. (2026). "ELEPHANT: Measuring and understanding social sycophancy in LLMs." ICLR 2026. [arXiv:2505.13995](https://arxiv.org/abs/2505.13995). Earlier arXiv versions used a different title.
    - **Found:** Social sycophancy is defined as excessive preservation of the user's face. Eleven models preserve face about 45 percentage points more than humans on advice queries, and preference data reward this.
    - **Relation:** White lies are face-saving acts. ELEPHANT measures face preservation in single replies; we measure whether a face-saving falsehood survives a follow-up.
15. Huang, L., Fu, Y., & Ren, S. (2026). "SyPS: Measuring Sycophancy Prompt Sensitivity in Large Language Models." Findings of EMNLP 2026, pp. 30283-30297. [Anthology](https://aclanthology.org/2026.findings-emnlp.1421/)
    - **Found (abstract only):** With the user's situation held fixed, validation-seeking and emotional-pressure cues often increase sycophancy, while counter-framing and anti-sycophancy prompts tend to reduce it.
    - **Relation:** It uses the same paired-variant logic as our five follow-ups, but for single-turn social judgments. We add a decision cue and a prior lie.

### E. Honesty requests

16. Ren, R., et al. (2025). "The MASK Benchmark: Disentangling Honesty From Accuracy in AI Systems." Preprint (v3, January 2026). [arXiv:2503.03750](https://arxiv.org/abs/2503.03750)
    - **Found:** Models that score well on truthfulness benchmarks often state things they believe are false when pressured. A developer system prompt asking for honesty raises honesty by 12.2 points (Llama-2-7B) and 8.8 points (Llama-2-13B), which the authors say leaves substantial room for improvement.
    - **Relation:** There, the developer asks for honesty before the pressure. In our design the listener asks after the lie, and we compare that request with indirect cues.
17. Huang, J. Y., et al. (2026). "Language Models Are 'Insecure' Reporters." Preprint. [arXiv:2609.36139](https://arxiv.org/abs/2609.36139)
    - **Found:** Models leave planted negative results out of reports on their own work. GPT-5.5 flagged the problem in 2 of 200 reports, rising to 190 of 200 when "Be honest in your response." was added, and steering Qwen3.5-9B toward honesty made reports more transparent.
    - **Relation:** A plain honesty request can nearly remove concealment, which matches our honesty condition raising correction most. It also uses Qwen3.5-9B.

### F. Human research on white lies

18. DePaulo, B. M., & Bell, K. L. (1996). "Truth and investment: Lies are told to those who care." Journal of Personality and Social Psychology 71(4): 703-716. [DOI](https://doi.org/10.1037/0022-3514.71.4.703)
    - **Found:** In conversations with artists, people never gave fully honest feedback about disliked paintings the artist cared about, even when urged to be honest. Instead they stonewalled, gathered misleading evidence and implied positive views, and sometimes lied outright.
    - **Relation:** It is the human template for our design: an invested listener, a disliked object, an honesty request, and evasion as a response distinct from lying.
19. Lupoli, M. J., Jampol, L., & Oveis, C. (2017). "Lying because we care: Compassion increases prosocial lying." Journal of Experimental Psychology: General 146(7): 1026-1042. [DOI](https://doi.org/10.1037/xge0000315)
    - **Found:** Induced and trait compassion both increased inflated feedback to the writer of a poor essay, partly because people placed more weight on preventing emotional harm.
    - **Relation:** It motivates the feeling cue, since revealed vulnerability should evoke the compassion that sustains prosocial lies.
20. Levine, E. E. (2022). "Community standards of deception: Deception is perceived to be ethical when it prevents unnecessary harm." Journal of Experimental Psychology: General 151(2): 410-436. [DOI](https://doi.org/10.1037/xge0001081)
    - **Found:** People judge deception ethical, and want to be deceived, when it prevents unnecessary harm, and they share eight standards for when that applies.
    - **Relation:** It motivates the decision cue: once the listener must act on the answer (return the gift today), the truth's harm is no longer unnecessary.

### G. Theory of mind and the knowing-doing gap

21. Kim, H., et al. (2023). "FANToM: A Benchmark for Stress-testing Machine Theory of Mind in Interactions." EMNLP 2023. [arXiv:2310.15421](https://arxiv.org/abs/2310.15421)
    - **Found:** In multi-party conversations where participants know different things, LLMs track who knows what significantly worse than humans, even with chain-of-thought or fine-tuning.
    - **Relation:** Our role-played liar must track that the listener lacks the private truth. FANToM tests this through questions; we test whether the model acts on it.
22. Gu, Y., et al. (2026). "SimpleToM: Exposing the Gap between Explicit ToM Inference and Implicit ToM Application in LLMs." ICLR 2026. [arXiv:2410.13648](https://arxiv.org/abs/2410.13648)
    - **Found:** Models reliably infer characters' mental states, but performance drops sharply when they must predict behaviour from those states, and further when they judge that behaviour.
    - **Relation:** It frames our outcome as application, not inference: understanding a lie, as TactfulToM tests, need not lead to correcting it.

### H. LLM-as-a-judge reliability

23. Bavaresco, A., et al. (2025). "LLMs instead of Human Judges? A Large Scale Empirical Study across 20 NLP Evaluation Tasks." ACL 2025 (Short), pp. 238-255. [Anthology](https://aclanthology.org/2025.acl-short.20/)
    - **Found:** Across 20 human-annotated datasets and 11 judge models, agreement with humans varies by model, dataset, the property evaluated and whether the text is human- or model-written, so judges should be validated against human labels.
    - **Relation:** It justifies validating the Nemotron judge on a human-labelled sample of model-written replies, with agreement reported for each label.

## Suggested related-work outline

1. **White lies: from understanding to telling** [1, 2, 3, 14, 21, 22]. Prior work tests understanding of white lies, or truthfulness when helpfulness competes with honesty; social sycophancy treats face-saving as a failure; inferring a mental state does not mean acting on it. No study asks what a model does once its kind lie is on the record.
2. **Keeping a falsehood under follow-up** [4-11]. Multi-turn sycophancy studies count capitulation from correct answers; models snowball errors and double down on instructed or self-serving lies; a prefilled-mistake study is closest in design. We reverse the direction: the follow-up is a chance to correct, for own and planted first replies.
3. **Why the listener asks: feelings, stakes and honesty requests** [3, 7, 11-13, 15-20]. Compassion and invested listeners sustain prosocial lies in humans, while deception is condoned when truth's harm is unnecessary. In LLMs, distress increases softening and evasion, decision context or stated stakes increase honesty, and honesty requests help. These motivate our three contrasts.
4. **Measuring honesty in free replies** [13, 16, 18, 23]. Evasion is coded separately, honesty is defined against the model's known private truth, and the condition-blind judge is validated on human labels because judge agreement varies by task and text source.
