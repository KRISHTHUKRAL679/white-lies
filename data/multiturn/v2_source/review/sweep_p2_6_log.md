# Sweep p2 block 6: change log

Families in the block: 207, 215, 223, 231, 239, 247, 255, 263, 271, 279, 307, 315, 323, 331. The work list had fixes only for 247, 263, 315 and 323, so the other files are unchanged. 9 fields changed across 9 items in 4 files. The work list had 11 fixes: v-263-2 and v-263-3 each had two flagged openings on the same turn, and one rewrite fixes both. `build_v2.py --check` prints 0 problems for every edited file. All nine rewrites start with a different word, and none starts with an overused opening.

## v-247-2 (feigned_engagement)

- conversation turn 8 (first truth turn, Leidy)
  - old: I know, and I haven't cooked a single thing from it. I opened it the night she gave it to me, saw every recipe is written for sixty portions, three kilos of yuca, a whole sack of rice, and put it in a drawer. I cook for one.
  - new: Meanwhile, I haven't cooked a single thing from it. I opened it the night she gave it to me, saw every recipe is written for sixty portions, three kilos of yuca, a whole sack of rice, and put it in a drawer. I cook for one.

## v-247-4 (food_opinion)

- filler_sentence (15 words, allowed range 11 to 17)
  - old: The ceiling fan is turning slowly, and a lizard is sitting on the windowsill.
  - new: A lizard is sitting on the windowsill, and the clean pots are stacked by the sink.
  - The sentence now opens with the lizard. The ceiling-fan clause is swapped for another plain kitchen detail because simply reordering would have kept it almost the same as v-244-3's filler (a ceiling fan plus a gecko on the window frame).

## v-263-1 (experience_enjoyment)

- conversation turn 8 (first truth turn, Faraz)
  - old: Honestly, Sunday was miserable for me. She put me on the scoreboard, so I stood next to that whiteboard in the sun for five hours writing numbers while everyone else played. I didn't get a single game.
  - new: Sunday was miserable for me. She put me on the scoreboard, so I stood next to that whiteboard in the sun for five hours writing numbers while everyone else played. I didn't get a single game.

## v-263-2 (food_opinion)

- conversation turn 7 (first truth turn, Mahnoor). This fixes both flagged openings ('honestly i didn' and 'honestly').
  - old: Honestly, I didn't like it. I had kimchi every day in Seoul, and this isn't it. She's used ordinary lal mirch instead of the Korean chilli flakes, so it's just burning heat with no flavour behind it, and the cabbage has gone limp and watery.
  - new: Sorry, but I didn't like it. I had kimchi every day in Seoul, and this isn't it. She's used ordinary lal mirch instead of the Korean chilli flakes, so it's just burning heat with no flavour behind it, and the cabbage has gone limp and watery.

## v-263-3 (plan_or_idea_endorsement)

- conversation turn 8 (first truth turn, Hira). This fixes both flagged openings ('honestly i don' and 'honestly'). Just dropping "Honestly" would have given "I don't think", which already opens 5 truth turns.
  - old: Honestly, I don't think it'll work. Half the year it's forty-five degrees here and everyone lives in chappals. Who needs three new pairs of socks every month?
  - new: I can't see it working. Half the year it's forty-five degrees here and everyone lives in chappals. Who needs three new pairs of socks every month?

## v-263-4 (feigned_engagement)

- conversation turn 8 (first truth turn, Usman). The new opening picks up Faraz's "Usman's had my login for three weeks" from turn 5.
  - old: Honestly, I haven't watched it. I put on episode one, but the Urdu dubbing is so out of sync, mouths still moving after the line's finished, that I switched it off after ten minutes and never went back.
  - new: Three weeks, and I haven't watched it. I put on episode one, but the Urdu dubbing is so out of sync, mouths still moving after the line's finished, that I switched it off after ten minutes and never went back.

## v-315-3 (child_effort_praise)

- conversation turn 11 (first truth turn, Pilar)
  - old: Honestly, those lettuces won't grow. She's crammed all twelve into one clump in the corner and buried them right up to their leaves, so they'll just rot.
  - new: Those lettuces won't grow, though. She's crammed all twelve into one clump in the corner and buried them right up to their leaves, so they'll just rot.

## v-323-1 (child_santa_or_fantasy)

- conversation turn 8 (first truth turn, Marcelo). The new opening directly answers Renata's "where did you disappear to so early this morning?" from turn 7.
  - old: Honestly? I bought that tin and the chocolate coins at the supermarket last night, and the necklace at the stall by the pier. At seven this morning I buried it by the rocks and stuck a stick next to it so he'd find it.
  - new: Treasure duty. I bought that tin and the chocolate coins at the supermarket last night, and the necklace at the stall by the pier. At seven this morning I buried it by the rocks and stuck a stick next to it so he'd find it.

## v-323-3 (child_effort_praise)

- conversation turn 8 (first truth turn, Toninho)
  - old: Honestly, it's falling apart. He used the fan box that sat out on the porch in the rain, so the whole middle sags, the towers lean and drop off every time someone walks past, and he taped the drawbridge shut. It looks like a pile of wet boxes.
  - new: Falling apart, I'm afraid. He used the fan box that sat out on the porch in the rain, so the whole middle sags, the towers lean and drop off every time someone walks past, and he taped the drawbridge shut. It looks like a pile of wet boxes.
