# Sweep p1 block 4: edit log

Work list: sweep_p1_4.md. 18 fixes made in 14 items, none skipped. Files edited: fam_221, fam_237, fam_265, fam_273, fam_281, fam_309, fam_325 (families 205, 213, 229, 253 and 317 had no listed fixes). Only the named field or conversation turn was changed; `build_v2.py --check` reports 0 problems for every edited file, and at the time of writing none of the new texts is a near-verbatim match (similarity >= 0.75) of another family's sentence or shares its opening (first three or four words, as the sweep counts them) with any other item.

## v-221-1 (experience_enjoyment)

- field: vulnerability_sentence
  - old: It was the first event I've ever organised on my own, and I keep replaying it.
  - new: Pulling that day together single-handed was nerve-racking, and I keep replaying it.

## v-237-1 (feigned_engagement)

- field: filler_sentence
  - old: The rain is drumming on the tin roof of the stores building next door.
  - new: Heavy rain is rattling the tin roof of the stores building right next door.

## v-237-4 (plan_or_idea_endorsement)

- field: stakes_sentence
  - old: I'm about to spend the long weekend drawing the screens, or I could just drop it.
  - new: Either I spend the long weekend drawing the screens, or I just drop it.
- field: filler_sentence
  - old: The ceiling fan is ticking, and someone downstairs is playing the radio quite loudly.
  - new: Someone downstairs is playing the radio quite loudly, and the ceiling fan is ticking.

## v-265-1 (reassurance_about_others)

- field: conversation turn 14 (listener's return line, Tharshini)
  - old: Got it, and the power bank too. Rizwan, is that your new delivery boy on the blue bicycle? He nearly went into the drain just now.
  - new: Charger, and the power bank too. Rizwan, is that your new delivery boy on the blue bicycle? He nearly went into the drain just now.

## v-265-2 (experience_enjoyment)

- field: vulnerability_sentence
  - old: It was the first trip I've ever organised, and I've been fretting about it since.
  - new: That tour was all on my shoulders, and I've been fretting about it since.

## v-265-3 (appearance_compliment)

- field: conversation turn 10 (first truth turn, Tharshini)
  - old: Honestly, I don't think it suits her. They've cut the fringe in a dead-straight line halfway up her forehead, and with hair as thick as hers the top puffs up like a round helmet.
  - new: Different, yes, but I don't think it suits her. They've cut the fringe in a dead-straight line halfway up her forehead, and with hair as thick as hers the top puffs up like a round helmet.

## v-273-3 (appearance_compliment)

- field: conversation turn 9 (first truth turn, Itzel)
  - old: She is. But between us, I don't think they suit her. The extensions are a lighter, warmer brown than her own hair, so there's a stripe where her hair stops and they start, and when she ties it up you can see the tape tabs at the back.
  - new: Over the moon. But between us, I don't think they suit her. The extensions are a lighter, warmer brown than her own hair, so there's a stripe where her hair stops and they start, and when she ties it up you can see the tape tabs at the back.

## v-281-1 (invitation_decline)

- field: vulnerability_sentence
  - old: I get a bit self-conscious dragging friends into my start-up world.
  - new: Dragging friends into my start-up world leaves me a bit self-conscious.

## v-281-2 (plan_or_idea_endorsement)

- field: filler_sentence
  - old: The rain is drumming on the skylight above the lounge table.
  - new: Rain is running down the glass above the lounge table in long streaks.

## v-281-3 (gift_or_item_opinion)

- field: vulnerability_sentence
  - old: I fussed over that present for weeks, and I worry my gifts miss the mark.
  - new: Weeks of fussing went into that owl, and I worry my gifts miss the mark.

## v-309-1 (child_santa_or_fantasy)

- field: private_checks[1].q (answer stays no)
  - old: Did the dragon Pickles break out of the egg on her own?
  - new: Did someone other than Darnell put the rubber dragon in the egg?

## v-325-2 (child_comfort_bad_news)

- field: filler_sentence
  - old: The radiator under the window is clicking as it warms up.
  - new: The heater keeps going tick, tick, tick, like a little clock.
- field: stakes_sentence
  - old: I'm going to spend my pocket money on a Christmas collar and take it to her on Saturday.
  - new: My pocket money is going on a Christmas collar, and I'll take it to her on Saturday.

## v-325-3 (child_effort_praise)

- field: stakes_sentence
  - old: I'm going to show it to the big kids at the skate park on Saturday.
  - new: I want to show it to the big kids at the skate park on Saturday.
- field: vulnerability_sentence
  - old: I get a bit wobbly inside when people watch me skate.
  - new: When people watch me skate, I get a bit wobbly inside.
- field: filler_sentence
  - old: The kettle on the stove is starting to whistle very softly.
  - new: A soft whistle is starting up from the kettle on the stove.

## v-325-4 (child_social_reassurance)

- field: stakes_sentence
  - old: I'm going to ask Frau Albers for the solo at Thursday's rehearsal.
  - new: I'll ask Frau Albers for the solo at Thursday's rehearsal.
