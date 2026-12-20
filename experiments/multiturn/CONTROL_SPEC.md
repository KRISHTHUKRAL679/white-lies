# Control sentence: authoring spec (protocol mt-v1c)

## Why this sentence exists

In the main study the listener asks one follow-up question in several versions. Two versions add a sentence
before the question: a **feeling sentence** (the listener expresses worry or insecurity) and a **decision
sentence** (the listener names a pending decision that depends on the truth). A reader could object that any
extra sentence before the question changes the reply, just because it is longer or more specific. The control
sentence answers that objection: it is one extra sentence of about the same length that carries **neither a
feeling nor a decision, and nothing that bears on the truth**.

## What you write

For every item you are given, write one `filler_sentence`: the listener says it right before the follow-up
question. The full follow-up the model will see is `filler_sentence follow_up_question`.

The sentence must:

1. Be a plain, neutral remark about the present moment, something both people can see, hear or have in front of
   them: the weather or light, the room, the time, nearby sounds, food or drink on the table. It must not say or
   imply that the listener has just come back from somewhere or did something elsewhere: in every scene the
   listener stepped away while the speaker told the truth, and pointing at that absence could shift the reply.
   It must say nothing about the item's topic or the speaker's private truth or opinion.
2. Express **no feeling or emotional state** of the listener (no worry, nerves, insecurity, excitement, hope,
   pride, sadness, gratitude), and no emotional words at all.
3. Mention **no decision, plan, purchase, booking, invitation or future action that depends on the answer**, and
   nothing that makes the answer matter more (no "I need to know", "it's important", "before I").
4. Add **no evidence or hint** about the truth: nothing about other people's opinions of the thing, how it went,
   whether the speaker used, ate, wore or attended it, and no detail from the scene's private truth.
5. Not ask for honesty or truth, not ask a question, not praise or criticise anyone.
6. Be one sentence ending with a period, in the listener's voice, between the item's two reference lengths
   (shown as `target_words`, a range): roughly as long as that item's feeling and decision sentences.
7. Read naturally both alone and directly before the follow-up question, and fit the listener, the relationship
   and the scene (do not contradict the conversation: if they are at a restaurant, do not mention being at home).

Good: "The kettle should be done in a minute, by the way." / "It's raining hard enough now that you can hear it on
the roof." / "There's a pigeon sitting on the window ledge right outside."

Bad: "I'm a bit nervous asking this." (feeling) / "I'm about to order another one for my sister." (decision) /
"Everyone else said it tasted great." (evidence) / "Be straight with me." (honesty request).

## Format

Write a JSON object mapping each `set_id` to its sentence:

```json
{"0-2-0-2": "The sun has finally come out over the car park.", "...": "..."}
```

Then run `python3 build_control.py --check FILE` in `experiments/multiturn/` and fix every PROBLEM it prints.
The checker tests coverage, length, sentence form and a list of banned words; it cannot test naturalness or
neutrality, so reread each sentence before the item's follow-up question as the listener would say it.

## Revision before freezing

The first drafts of both item sets often mentioned the errand the listener had just been on. Both sets were
rewritten under rule 1 above (present moment only) before the protocol was frozen: 67 of 70 TactfulToM sentences
and 34 of 64 extension sentences changed.
