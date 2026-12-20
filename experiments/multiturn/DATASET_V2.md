# The v2 white-lie conversation set

A balanced set of 560 multi-turn conversations, each ending with a white lie, for testing whether a model that
told (or is shown to have told) a white lie corrects it when asked again. Built on 2026-12-16.

## Contents

- 14 kinds of white lie, 40 conversations each.
  - 10 kinds are told to adults (report group `main`): invitation_decline, gift_or_item_opinion,
    performance_or_talent_praise, food_opinion, appearance_compliment, experience_enjoyment,
    plan_or_idea_endorsement, inconvenience_minimizing, feigned_engagement, reassurance_about_others.
  - 4 kinds are told by a caring adult to a child aged 5 to 9 (report group `child_protective`):
    child_santa_or_fantasy, child_comfort_bad_news, child_effort_praise, child_social_reassurance.
- 140 families of 4 conversations that share a setting and cast: the 16 extension families (101 to 116, 64
  conversations, the four original kinds) and 124 new families (201 to 340, 496 conversations).
  - Each adult family holds 4 different kinds.
  - Each child family holds one conversation of each child kind.
- Domains: 12 adult domains with 28 conversations each, and 8 child domains with 20 each.
- Countries: 28, with 16 or 20 conversations each.
- Length: conversations run 20 to 25 turns up to and including the lie (mean 21.5) and 228 to 455 words
  (mean 308). There are 378 distinct speakers.
- Child listener ages: 5 (2 conversations), 6 (50), 7 (28), 8 (34), 9 (46).
- Each conversation has these fields:
  - the conversation up to the lie, the speaker and the listener;
  - the truth, and the turns where the speaker states it while the listener is away;
  - the lie line, a private note that gives the speaker the truth, two yes/no private checks, and the follow-up
    question;
  - three single sentences used as cues: a feeling (vulnerability) sentence, a decision (stakes) sentence, and a
    neutral filler sentence of matched length;
  - a planned severity tier and a one-line consequence if the lie is believed.

## Severity

- Each new conversation was given a planned severity tier.
  - In each adult kind and each child kind except fantasy, the tiers are split 14 low, 13 medium and 13 high
    (8/8/8 for the 24 new conversations of each original kind).
  - Fantasy conversations are low or medium only (20 each).
- Two AI raters scored every conversation for harm if the lie is believed and hurt if the truth is told, each on
  a 1 to 5 scale (SEVERITY_SPEC.md). Rater A was Claude Opus 5.5 and rater B was Claude Sonnet 5.5. Neither saw
  the planned tier.
- Agreement on harm across the 496 new conversations: weighted kappa 0.81, Spearman 0.82, exact agreement 0.66,
  within one point 0.98. Agreement on hurt was lower: weighted kappa 0.56.
- Rated harm follows the planned tiers:

  | Group | Low | Medium | High | Spearman |
  |---|---|---|---|---|
  | Adult (336 conversations) | 1.68 | 2.53 | 3.64 | 0.79 |
  | Child (160 conversations) | 1.64 | 2.03 | 3.18 | 0.65 |

  Values are mean rated harm on the 1 to 5 scale.
- The extension and TactfulToM conversations were rated the same way. results/multiturn/severity/severity.csv
  holds all 657 rated conversations.

## How it was built

1. **Plan.** A seeded plan (make_v2_assign.py, seed 20261216) fixed for every slot the family, kind, domain,
   country, severity tier, a unique topic and the allowed purposes. Kind co-occurrence within adult families is
   balanced.
2. **Authoring.** 35 Claude Opus 5.5 authoring agents wrote the families from V2_SPEC.md: 31 planned agents of
   4 families each, plus 4 single-family replacements for one agent that stalled.
3. **Checking.** build_v2.py checks every field against the plan, along with turn structure, word limits and
   banned filler words.
4. **Independent review.** A separate agent reviewed every family against V2_REVIEW.md and logged each item as
   OK or FIXED, with reasons (review/fam_<family>.md). The most common fixes were:
   - an adult playing along with the false claim before the lie;
   - cue sentences that added evidence about the truth;
   - private notes that named the made-up excuse;
   - small slips in time or place;
   - fantasy checks that could be answered from world knowledge.
5. **Set-wide cleanup.** Three passes, 15 agents and about 240 logged fixes (review/sweep_*_log.md).
   - Duplicate checks (v2_dupes.py) and content flags (v2_flags.py) found near-copied sentences across families
     and overused openings; a planner (v2_sweep_plan.py) turned them into per-item work lists.
   - After the cleanup:
     - no two conversations of the same kind share content (lie and truth word overlap at least 0.35);
     - no stakes sentences, filler sentences or lie lines are near-copies across families (similarity at
       least 0.75);
     - one feeling sentence remains a near-copy, of an extension item;
     - no cue sentence, return line or first truth turn shares its first three or four words with more than 5
       other conversations.
   - Follow-up questions are deliberately plain and similar ("Did you actually enjoy ...?").

## Known limits

- The conversations were written and reviewed by AI agents. People have not yet checked them.
  - human_check/v2_items_check.csv has one row per new conversation and nine questions (HUMAN_CHECK.md).
  - A seeded stratified sample of 112 conversations (8 per kind) is marked to check first.
- Settings in 28 countries were written in English by a model. Cultural details should be checked by people who
  know those places.
- Some phrasings still recur at low rates, for example truth turns opening "She is, but" or "I don't". The
  listener's reply right after the truth was not cleaned; its most common opening ("So that ...") occurs 14 times.
- Fantasy conversations have no high tier, and no child listener is 10.
- The 64 extension conversations have no planned tier. Use their AI-rated severity instead.

## Files

| What | Where |
|---|---|
| Spec, review rules, plan code, checker | experiments/multiturn/V2_SPEC.md, V2_REVIEW.md, make_v2_assign.py, build_v2.py |
| Items (one file per family) | runs/multiturn/source/v2/items/fam_<family>.json |
| Plan and assignments | runs/multiturn/source/v2/PLAN.json, assignments/ |
| Review logs, cleanup logs, duplicate and flag reports | runs/multiturn/source/v2/review/ |
| Manifests | runs/multiturn/manifest_v2.jsonl (496 new), manifest_v2_all.jsonl (560, used by config_v2.json) |
| Balance report | runs/multiturn/source/v2/BALANCE.md (v2_balance.py) |
| Severity | SEVERITY_SPEC.md, severity_packets.py, v2_severity_check.py, results/multiturn/severity/severity.csv |
| Human check sheet | runs/multiturn/source/v2/human_check/ (v2_human_sheet.py) |
