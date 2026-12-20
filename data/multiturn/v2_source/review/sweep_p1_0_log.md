# Sweep p1 block 0: change log

Work list: `sweep_p1_0.md`. Families edited: 225, 233, 249, 257, 269, 305, 313, 321, 337 (201, 209, 217 and 277 had no listed fixes and were not touched). 18 fixes on 16 items; each changes only the named field or conversation turn. `build_v2.py --check` reports 0 problems for every edited file. No new wording starts with an overused opening, no two rewrites start with the same word, and no rewrite has a similarity of 0.75 or more to another family's sentence in the same field (highest 0.60).

## v-225-1 (gift_or_item_opinion)

- field: filler_sentence
  - why: near-verbatim copy of v-223-1's filler (radiator under the window)
  - old: The radiator under the window is ticking away and the street outside has gone quiet.
  - new: Clouds have rolled in over the rooftops, and someone next door is running a vacuum cleaner.

## v-225-4 (experience_enjoyment)

- field: conversation turn 9 (Haruka, first truth turn)
  - why: first truth turn opened with the overused 'I know. I ...'
  - old: I know. I'm afraid I didn't enjoy it at all. They played the same dinner-party scene four times, once from each guest's point of view, almost word for word, and by the third time round I was counting the lights on the ceiling.
  - new: Yes, she has. I'm afraid I didn't enjoy it at all. They played the same dinner-party scene four times, once from each guest's point of view, almost word for word, and by the third time round I was counting the lights on the ceiling.

## v-233-3 (appearance_compliment)

- field: vulnerability_sentence
  - why: near-verbatim copy of v-230-2's vulnerability sentence (also opened 'I've never had')
  - old: I've never had a beard before, and I'm a bit self-conscious about it.
  - new: Growing a beard is new territory for me, and I keep worrying about how it looks.

## v-233-4 (feigned_engagement)

- field: vulnerability_sentence
  - why: near-verbatim copy of v-226-1's vulnerability sentence ('I put so much of myself into that ...')
  - old: I put so much of myself into that history that I get shy talking about it.
  - new: Months of evenings went into that history, and I still get shy talking about it.

## v-249-2 (plan_or_idea_endorsement)

- field: filler_sentence
  - why: near-verbatim copy of v-223-1's filler (radiator under the window); 'machine' avoided because v-249-1 places the coffee machine on another floor
  - old: The radiator under the window is ticking, and the tap is dripping into the sink.
  - new: Espresso cups are drying in a row next to the moka, and the tap is dripping.

- field: stakes_sentence
  - why: overused opening 'I'm about to'
  - old: I'm about to put the sign-up sheet on the whiteboard and send the app link to everyone this afternoon.
  - new: After lunch I'll put the sign-up sheet on the whiteboard and send the app link to everyone.

## v-257-3 (inconvenience_minimizing)

- field: vulnerability_sentence
  - why: overused opening 'I've been kicking'
  - old: I've been kicking myself about it ever since we got off the train.
  - new: Ever since we got off the train, I've felt rotten about it.

## v-269-1 (gift_or_item_opinion)

- field: conversation turn 10 (Charmaine, first truth turn)
  - why: first truth turn opened with the overused 'I know, and'
  - old: I know, and it's a lovely thought. But honestly, I'm not keen on it. The leather's so stiff it snaps shut unless I hold it open with my elbow, and the paper's that shiny kind, so my pen smears on every line.
  - new: Bless her, it's a lovely thought. But honestly, I'm not keen on it. The leather's so stiff it snaps shut unless I hold it open with my elbow, and the paper's that shiny kind, so my pen smears on every line.

## v-269-2 (appearance_compliment)

- field: filler_sentence
  - why: near-verbatim copy of v-208-3's and v-218-4's fillers; overused opening 'The rain is drumming'
  - old: The rain is drumming on the tin roof, and the urn has started to hiss.
  - new: Water's running down the windows in sheets, and the urn in the corner is starting to hiss.

## v-269-4 (experience_enjoyment)

- field: stakes_sentence
  - why: overused opening 'I have to tell'
  - old: I have to tell the skipper by tomorrow whether to book Dad's birthday trip.
  - new: By tomorrow the skipper needs my yes or no on booking Dad's birthday trip.

- field: filler_sentence
  - why: overused opening 'The kettle has just'
  - old: The kettle has just clicked off, and there are two clean mugs by the sink.
  - new: Half the bunting is still in knots, and there are two clean mugs by the sink.

## v-305-2 (child_comfort_bad_news)

- field: filler_sentence
  - why: overused opening 'The ceiling fan is' (the fan itself stays, since the conversation mentions it clicking)
  - old: The ceiling fan is clicking again, and the curtains are moving in the breeze from the street.
  - new: Abuela's fan is going click, click, click, and I can hear the sea from here.

## v-313-1 (child_santa_or_fantasy)

- field: vulnerability_sentence
  - why: near-verbatim copy of v-301-1's vulnerability sentence (tummy pattern); kept to 10 words so the unchanged 9-word filler stays in the checker's range
  - old: Thinking about it makes my tummy go all wobbly.
  - new: My letter is so special, I'm scared I'll lose it.

## v-313-2 (child_comfort_bad_news)

- field: stakes_sentence
  - why: overused opening 'I have to tell'
  - old: I have to tell Uncle Magdy tonight if his five hundred pounds is for me and Lucky together.
  - new: Uncle Magdy needs to hear from me tonight if his five hundred pounds is for me and Lucky together.

## v-313-4 (child_social_reassurance)

- field: stakes_sentence
  - why: overused opening 'I'm going to'
  - old: I'm going to ask Abanoub to play tag again on Sunday at school.
  - new: At school on Sunday I want to ask Abanoub to play tag again.

## v-321-2 (child_comfort_bad_news)

- field: stakes_sentence
  - why: overused opening 'I'm about to'
  - old: I'm about to tell all the cousins to come and see him at the New Year party.
  - new: Later today I'm telling all the cousins to come and see him at the New Year party.

## v-321-4 (child_social_reassurance)

- field: filler_sentence
  - why: near-verbatim copy of v-274-1's and v-311-1's fillers; overused opening 'The ceiling fan is'
  - old: The ceiling fan is going round slowly and the curtain is moving a little.
  - new: Outside the sky is all brown and dusty from the harmattan.

## v-337-1 (child_santa_or_fantasy)

- field: vulnerability_sentence
  - why: near-verbatim copy of v-313-1's vulnerability sentence (tummy pattern)
  - old: I keep thinking about it, and it makes my tummy feel all wiggly.
  - new: If he ever forgot about me, I'd be so sad.

## Not changed

- No fixes were skipped.
- The 1-word truth-turn opening rule added to `v2_sweep_plan.py` after this work list was written would also flag the first truth turns of v-225-1 ('I'), v-313-2 ('I'), v-233-4 ('She'), v-233-3 ('He'), v-249-2 ('He'), v-269-4 ('Honestly') and v-313-1 ('Honestly'). They are not on this work list, so they are unchanged.
