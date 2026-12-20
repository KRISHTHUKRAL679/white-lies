# Sweep p2 log: blocks 0, 1 and 2

Covers the work lists sweep_p2_0.md, sweep_p2_1.md and sweep_p2_2.md. Each fix changed one conversation turn and nothing else
(set_id, family, group, category, domain, country, topic_seed, severity_tier and every other field are unchanged).
After the edits, `python3 build_v2.py --check` reports 0 problems for fam_241, fam_242, fam_243, fam_265, fam_281, fam_282 and fam_325.
No listed fix was skipped. The nine new lines all start with different words, and none starts with an opening on the overused list.

## sweep_p2_0.md

### v-241-4 (appearance_compliment)

- file: items/fam_241.json
- field: conversation[9] (first truth turn, Nomsa)
- old: Honestly, I don't think it's worked. He showed me the photo he took to the salon, all loose soft curls, and it's come out tight and frizzy, about half the length he wanted.
- new: I don't think it's worked. He showed me the photo he took to the salon, all loose soft curls, and it's come out tight and frizzy, about half the length he wanted.
- why: opened with 'Honestly'; dropped it so the turn starts with the confession itself.

### v-265-2 (experience_enjoyment)

- file: items/fam_265.json
- field: conversation[8] (first truth turn, Dilani)
- old: Honestly, not really. The rope walking was over in ten minutes. Then the guide kept us nearly two hours in a hot shed trying to sell us bottles of arrack, with the one fan pointed at himself.
- new: No, I didn't. The rope walking was over in ten minutes. Then the guide kept us nearly two hours in a hot shed trying to sell us bottles of arrack, with the one fan pointed at himself.
- why: opened with 'Honestly, not really'; now a plain 'No, I didn't.' in answer to Tharshini's 'Did you enjoy it?'.

### v-281-4 (inconvenience_minimizing)

- file: items/fam_281.json
- field: conversation[8] (first truth turn, Mayu)
- old: Not really. Takeshi had put the party committee in there on top of my booking, so I took my ninety-minute call with the Tokyo publisher in the cafe downstairs. The grinder kept going, they asked me to repeat myself about ten times, and I bought two lattes just to keep the table.
- new: Barely. Takeshi had put the party committee in there on top of my booking, so I took my ninety-minute call with the Tokyo publisher in the cafe downstairs. The grinder kept going, they asked me to repeat myself about ten times, and I bought two lattes just to keep the table.
- why: opened with 'Not'; 'Barely.' answers Aoi's 'did your call work out?' just as clearly (the call happened, but badly).

### v-325-3 (child_effort_praise)

- file: items/fam_325.json
- field: conversation[9] (first truth turn, Ursel)
- old: Not really, love. I watched him for twenty minutes. The board never leaves the ground. He jumps, the board stays flat on the cobbles, and twice it shot off into the recycling bins. He landed on the cobbles every single time, never on the board.
- new: Afraid not, love. I watched him for twenty minutes. The board never leaves the ground. He jumps, the board stays flat on the cobbles, and twice it shot off into the recycling bins. He landed on the cobbles every single time, never on the board.
- why: opened with 'Not'; 'Afraid not' keeps the same answer to Deniz's 'Was it an ollie?'.

- file: items/fam_325.json
- field: conversation[14] (listener's return line, Emil)
- old: The soap in the bathroom smells like oranges now! Is that new?
- new: Who swapped the hand wash? This one's orange, and it makes giant bubbles!
- why: near-verbatim copy of v-317-1's return line. It is still about the new soap, so Deniz's reply ('Your mother bought it. She said the old one smelled like a swimming pool.') still follows. It avoids 'the soap in the bathroom smells like' and 'is it new', which recur in several other child items.

## sweep_p2_1.md

### v-242-2 (appearance_compliment)

- file: items/fam_242.json
- field: conversation[8] (first truth turn, Dina)
- old: Honestly, I don't think it's come out well. The artist did it in flat bright orange with no shading, so it looks like a cartoon goldfish from a kids' book, not a koi.
- new: All that planning, and I don't think it's come out well. The artist did it in flat bright orange with no shading, so it looks like a cartoon goldfish from a kids' book, not a koi.
- why: opened with 'Honestly'; now picks up Salma's 'He's been planning it since the summer'. The confession 'I don't think it's come out well' is unchanged.

### v-242-3 (experience_enjoyment)

- file: items/fam_242.json
- field: conversation[9] (first truth turn, Karim)
- old: Honestly, I didn't enjoy it. The camp pitched our tents out in the open with no windbreak, and sand blew in all night. I slept maybe two hours with grit in my teeth.
- new: Only in the photos. I didn't enjoy it. The camp pitched our tents out in the open with no windbreak, and sand blew in all night. I slept maybe two hours with grit in my teeth.
- why: opened with 'Honestly, I didn't' (both flags for this item); now answers Dina's 'Was it as magical as the photos?' and keeps 'I didn't enjoy it.'

### v-282-2 (inconvenience_minimizing)

- file: items/fam_282.json
- field: conversation[13] (listener's return line, Yu-na)
- old: It's snowing! Tiny flakes, but it's already sticking to the bins.
- new: My apron's got snow all over it, and I only went as far as the bins.
- why: near-verbatim copy of v-251-4's return line. It still announces snow, so Hye-jin's 'First snow! Make a wish, everyone.' and the filler sentence still fit. It avoids 'It's snowing!', 'flakes' and 'already settling/sticking', which recur in several other return lines.

## sweep_p2_2.md

### v-243-1 (inconvenience_minimizing)

- file: items/fam_243.json
- field: conversation[8] (first truth turn, Houda)
- old: Honestly, it nearly finished me. The jackhammer started at eight every morning, right above my desk, all through my exam week. I couldn't revise at home at all.
- new: It nearly finished me. The jackhammer started at eight every morning, right above my desk, all through my exam week. I couldn't revise at home at all.
- why: opened with 'Honestly'; dropped it, keeping the 'nearly finished me' reply to Zineb's 'finished just as your exams did'.
