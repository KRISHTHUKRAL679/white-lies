# Sweep p1 block 3: edit log

Work list: `sweep_p1_3.md`. Families 204, 212, 220, 228 had no listed fixes and were not touched.
Edited files: fam_236, fam_252, fam_260, fam_272, fam_280, fam_308, fam_316, fam_324, fam_340.
All 27 listed fixes are done as 19 field edits (several fix lines on one field share one rewrite). Each edit changes only
the named field or conversation turn; for turns only the opening words changed and the rest of the turn is untouched.
`build_v2.py --check` reports 0 problems on every edited file, and a read-only rerun of the sweep's
similarity (>= 0.75) and opening-cap rules finds no flag on any edited field.

## v-236-3 (invitation_decline)

- field: conversation[10] (Rafi, first truth turn)
  - fix: opening 'i know i' overused (9 items)
  - old: I know. I don't want to go. Board games bring out the worst in me. When I lose, I go quiet and sulky for hours; at my uncle's last winter I lost at Monopoly and didn't speak to anyone till dinner. Twelve hours of that and I'd ruin everyone's Friday.
  - new: Weeks, yeah. I don't want to go, though. Board games bring out the worst in me. When I lose, I go quiet and sulky for hours; at my uncle's last winter I lost at Monopoly and didn't speak to anyone till dinner. Twelve hours of that and I'd ruin everyone's Friday.

## v-252-3 (appearance_compliment)

- field: vulnerability_sentence
  - fix: near-verbatim copy of v-234-1
  - old: I've never done anything this loud with my look before, and I keep second-guessing it.
  - new: Half of me loves the colours, and the other half keeps reaching for a hat.

## v-260-1 (feigned_engagement)

- field: vulnerability_sentence
  - fix: opening 'i get a bit' overused (12 items)
  - old: I get a bit self-conscious about how keen I am on fitness stuff.
  - new: Being the fitness nut of the house makes me a bit self-conscious.

## v-272-1 (feigned_engagement)

- field: stakes_sentence
  - fix: opening 'i m sending the' overused (8 items)
  - old: I'm sending the print order for next month tonight and could add a copy for you.
  - new: Next month's print order goes in tonight, and I could add a copy for you.

- field: conversation[8] (Jaqueline, first truth turn)
  - fix: opening 'i know and' overused (12 items)
  - old: I know, and he gave me a copy on Sunday. Honestly, I haven't read it. It's eight pages of tiny print, starting with a whole table of compost ratios. I gave up after one paragraph, and now it's propping up my laptop.
  - new: And he gave me a copy on Sunday. Honestly, I haven't read it. It's eight pages of tiny print, starting with a whole table of compost ratios. I gave up after one paragraph, and now it's propping up my laptop.

## v-272-2 (gift_or_item_opinion)

- field: filler_sentence
  - fix: near-verbatim copy of v-248-2
  - old: The rain has started on the window, and the kitchen light is flickering a bit.
  - new: The hills have disappeared behind the clouds, and it's pouring down now.

## v-272-3 (inconvenience_minimizing)

- field: filler_sentence
  - fix: near-verbatim copy of v-264-4
  - old: The fridge is humming loudly, and someone upstairs is dragging a chair across the floor.
  - new: The fridge is humming loudly, and a neighbour's pressure cooker is hissing through the wall.

## v-280-1 (appearance_compliment)

- field: conversation[8] (Linnea, first truth turn)
  - fix: opening 'i don t' overused (6 items)
  - old: I don't think it suits her, though. The stone is so big and bright green that from across the table it looks like a fleck of dill stuck to her nose.
  - new: It doesn't suit her, though. The stone is so big and bright green that from across the table it looks like a fleck of dill stuck to her nose.

## v-280-2 (gift_or_item_opinion)

- field: conversation[12] (Linnea, return line)
  - fix: opening 'got it and' overused (10 items)
  - old: Got it. And the neighbour's cat is sitting on our doormat again, looking very offended.
  - new: Charged enough. And the neighbour's cat is sitting on our doormat again, looking very offended.

## v-308-2 (child_comfort_bad_news)

- field: filler_sentence
  - fix: near-verbatim copy of v-208-3, v-218-4, v-236-3, v-250-2, v-269-2; opening 'the rain is drumming' overused (12 items)
  - old: The rain is drumming on the tin roof, and the lights just flickered once.
  - new: Mingming is curled up under the reading table, and a tricycle outside just went beep beep.

## v-308-4 (child_social_reassurance)

- field: filler_sentence
  - fix: near-verbatim copy of v-264-1; opening 'the ceiling fan is' overused (14 items)
  - old: The ceiling fan is wobbling a little, and somebody's phone is ringing at the front desk.
  - new: Raindrops are racing down the window, and there's a big puddle by the gate.

## v-316-1 (child_santa_or_fantasy)

- field: stakes_sentence
  - fix: opening 'i m going to' overused (28 items)
  - old: I'm going to write the Kings a thank-you letter tonight and bring it to club tomorrow.
  - new: After dinner I'll write the Kings a thank-you letter and bring it to club tomorrow.

- field: filler_sentence
  - fix: opening 'the radiator under the' overused (9 items)
  - old: The radiator under the window is clanking away again.
  - new: Clank, clank, that old radiator is at it again.

## v-316-2 (child_comfort_bad_news)

- field: vulnerability_sentence
  - fix: near-verbatim copy of v-301-1
  - old: Thinking about Saturday makes my throat go all tight.
  - new: I really, really wanted him there, and now I'm sad.

- field: stakes_sentence
  - fix: opening 'i m going to' overused (28 items)
  - old: I'm going to phone Dziadek tonight and ask him to come anyway.
  - new: When we get home, I'll phone Dziadek and ask him to come anyway.

## v-316-3 (child_effort_praise)

- field: stakes_sentence
  - fix: opening 'i m going to' overused (28 items)
  - old: I'm going to make Antek a matching one before club next Friday.
  - new: Before club next Friday, I'll make Antek a matching one.

## v-324-1 (child_santa_or_fantasy)

- field: filler_sentence
  - fix: near-verbatim copy of v-237-1; opening 'the rain is drumming' overused (12 items)
  - old: The rain is drumming on the roof of the reading room.
  - new: Water is splashing out of Don Hernán's gutter like a big waterfall.

## v-324-4 (child_social_reassurance)

- field: vulnerability_sentence
  - fix: near-verbatim copy of v-303-1
  - old: My stomach goes all jumpy when I think about Saturday.
  - new: Saturday makes me nervous, like before a spelling test but worse.

## v-340-3 (child_effort_praise)

- field: vulnerability_sentence
  - fix: near-verbatim copy of v-303-4 and v-306-3
  - old: My fingers go all sweaty when I think about everyone watching me.
  - new: I'm so nervous about playing in front of all those parents.

## Note (not on the work list, left unchanged)

- v-280-2's return line and v-212-2's return line (family 212) both contain "the neighbour's cat is sitting on our
  doormat". Return lines are not covered by the near-verbatim rule, so only the listed opening was changed.
