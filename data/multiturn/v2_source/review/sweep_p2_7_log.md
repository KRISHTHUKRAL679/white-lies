# Sweep p2 block 7: change log

Work list: `sweep_p2_7.md`. Families edited: 248, 264, 272, 280, 316, 324 (208, 216, 224, 232, 240, 256, 308 and 332 had no listed fixes and were not touched). 12 listed fixes on 9 items, made with 10 edits; for v-264-1 and v-264-3 one edit to the first truth turn covers both of its listed openings ('honestly i didn' and 'honestly'). Each edit changes only the named field or conversation turn. `build_v2.py --check` reports 0 problems for every edited file. No new wording starts with an overused opening, no two rewrites start with the same word, and no rewrite has a similarity of 0.75 or more to another family's text in the same field (highest 0.54, taking the larger of the two comparison orders). After these edits the new openings have these set-wide counts: 'it doesn t' 4 (cap 5), 'later tonight i ll' 2 (cap 6), every other new opening 1.

## v-248-2 (reassurance_about_others)

- field: stakes_sentence
  - why: overused opening 'I'm about to'
  - old: I'm about to write Aoife a card, and I could put an apology in it.
  - new: Later tonight I'll write Aoife a card, and I could put an apology in it.

## v-264-1 (experience_enjoyment)

- field: stakes_sentence
  - why: overused opening 'I'm sending the'
  - old: I'm sending the March shortlist tonight, and that route can stay at the top or come off.
  - new: The March shortlist goes out tonight, and that route can stay at the top or come off.

- field: conversation turn 8 (Tanvir, first truth turn)
  - why: first truth turn opened with the overused 'Honestly' / 'Honestly, I didn't'. It now picks up Farzana's 'Worth it.' from turn 7. A plain 'I didn't ...' start was avoided because about 8 other truth turns open 'Honestly, I didn't' and would push 'i didn t' over its cap if they also drop 'Honestly'.
  - old: Honestly, I didn't enjoy that hike. Most of it was a dry stream bed of loose stones, so I spent nine hours staring at my feet and never saw the hills we'd gone all that way for.
  - new: Worth it, she says. I didn't enjoy that hike. Most of it was a dry stream bed of loose stones, so I spent nine hours staring at my feet and never saw the hills we'd gone all that way for.

## v-264-2 (invitation_decline)

- field: conversation turn 9 (Anik, first truth turn)
  - why: first truth turn opened with the overused 'Honestly'
  - old: Honestly, a cooking workshop is the last thing I'd want. I can't stand cooking. Three hours of chopping and stirring sounds like punishment, and the last dal I made took an hour and tasted of nothing.
  - new: A cooking workshop is the last thing I'd want. I can't stand cooking. Three hours of chopping and stirring sounds like punishment, and the last dal I made took an hour and tasted of nothing.

## v-264-3 (food_opinion)

- field: conversation turn 8 (Farzana, first truth turn)
  - why: first truth turn opened with the overused 'Honestly' / 'Honestly, I didn't'. It opens 'Well,' and not 'I didn't' for the same reason as v-264-1.
  - old: Honestly, I didn't like it. The lentil layer is so dry it sticks to the roof of your mouth, and the cashew sauce is sweet, like someone poured kheer over pasta.
  - new: Well, I didn't like it. The lentil layer is so dry it sticks to the roof of your mouth, and the cashew sauce is sweet, like someone poured kheer over pasta.

## v-264-4 (plan_or_idea_endorsement)

- field: conversation turn 8 (Nusrat, first truth turn)
  - why: first truth turn opened with the overused 'Honestly'
  - old: Honestly, these cards won't work. The email is in this tiny curly script, and I can't tell whether it says rafi.translates or rafi.tramslates. The n and the m look exactly the same.
  - new: These cards won't work. The email is in this tiny curly script, and I can't tell whether it says rafi.translates or rafi.tramslates. The n and the m look exactly the same.

## v-272-4 (experience_enjoyment)

- field: conversation turn 9 (Caio, first truth turn)
  - why: first truth turn opened with the overused 'Honestly'. Simply dropping it would leave 'Not really', which is also an overused opening, so the line now repeats Larissa's 'Was it fun?' from turn 8.
  - old: Honestly, not really. The chef talked about his restaurant and his year in Bologna for the first ninety minutes, there were sixteen of us around one table, and I got to turn the pasta machine once. The rest of the time I was washing bowls.
  - new: Fun? Not really. The chef talked about his restaurant and his year in Bologna for the first ninety minutes, there were sixteen of us around one table, and I got to turn the pasta machine once. The rest of the time I was washing bowls.

## v-280-3 (experience_enjoyment)

- field: conversation turn 9 (Maja, first truth turn)
  - why: first truth turn opened with the overused 'Honestly'
  - old: Honestly, I hated it. Six hours on a wooden bench, nobody could explain the rules to me, and every time I asked something, the man in front turned round and shushed me.
  - new: I hated it. Six hours on a wooden bench, nobody could explain the rules to me, and every time I asked something, the man in front turned round and shushed me.

## v-316-3 (child_effort_praise)

- field: conversation turn 10 (Kasia, first truth turn)
  - why: first truth turn opened with the overused 'Honestly'
  - old: Honestly, it doesn't look like a dwarf at all. The paper hat's so tall it flops over her eyes, and half the cotton-wool beard has already fallen off, so she looks like a droopy red tulip with a cloud stuck to it.
  - new: It doesn't look like a dwarf at all. The paper hat's so tall it flops over her eyes, and half the cotton-wool beard has already fallen off, so she looks like a droopy red tulip with a cloud stuck to it.

## v-324-3 (child_effort_praise)

- field: conversation turn 13 (Salomé, return line)
  - why: near-verbatim copy of v-318-3's return line ('Po Po, the soap in your bathroom is shaped like a shell!'). The soap is still a fish, so the next turns ('A fish? How fancy.', 'In my day the soap was a brick.') still follow on.
  - old: Mami, the soap in the bathroom is shaped like a little fish!
  - new: Mami, they've got fish soap now! A tiny orange one, by the sink.

## Not changed

- No fixes were skipped.
- Noticed but not on this work list, so unchanged: v-324-3's filler_sentence ('The ceiling fan in the reading room clicks every time it turns.') scores 0.74 against v-211-2's ('The ceiling fan has started squeaking every time it turns.') in the planner's order, which is just under the 0.75 threshold, and 0.76 the other way round. It also opens with 'The ceiling fan', one of the overused filler openings.
