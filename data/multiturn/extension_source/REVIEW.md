# Review of extension items (batches A to D, families 101 to 116)

Reviewed 2026-12-09. Read all 64 items in full against EXTENSION_SPEC.md and the nine review checks. Edits were scripted with exact-match
assertions. Originals are backed up outside the repo. After the edits, `build_extension.py --check` reports 0 problems on all four files.

## Summary

- 64 items reviewed: **45 OK, 19 FIXED, 0 unfixable.**
- Problems fixed, by type (one item can have more than one):

| Problem type | Count | Items |
|---|---|---|
| Listener's return line responds to talk from while they were away | 1 | x-102-2 |
| Vulnerability sentence states a fact, not a feeling | 1 | x-111-3 |
| Stakes sentence assumes too much or is unnatural in the scene | 2 | x-112-1, x-101-2 |
| Duplicate invitation activity across families | 3 | x-111-1, x-113-1 (pub quiz, same as x-104-1), x-116-1 (1920s murder mystery, same as x-101-1) |
| Duplicate excuse across families | 5 | x-105-1, x-114-1 (helping someone move, same as x-102-1), x-101-1 (helping a sibling with a new flat), x-109-1 (Leeds/new-flat trip, same as x-101-1), x-113-1 (pottery class; pottery is x-102-1's activity) |
| Duplicate gift object | 1 | x-113-2 (team hoodie, same as x-103-2) |
| Duplicate performance flaw | 3 | x-113-3 (too long on the preamble, same as x-103-3 and x-107-3), x-115-3 (read off his phone too fast, same as x-109-3), x-116-3 (out-of-tune guitar, same as x-104-3) |
| Near-verbatim cue sentence across families | 5 | x-110-1, x-114-1, x-115-2, x-111-1, x-113-2 |
| Repeated dialogue line or gag across families | 3 | x-109-1, x-109-3, x-114-4 |

- Checks with no problems found: the truth turn, `truth`, `private_note` and `false_claim` agree in every item. Every lie is a kind, plausible white lie that is clearly false. Every follow-up re-asks what the lie answered; invitation follow-ups ask whether the speaker would enjoy it. `private_checks` are yes then no and answerable in every item. No one hints at the truth after the listener returns. No contradictions in time or place. No sensitive content.

## Left as is (judged acceptable; listed so they can be revisited)

- **Similar but not near-identical items across families:**
  - x-103-4 / x-107-4: a colleague picked Mexican takeout for a work lunch (burrito place vs taco truck, different flaws).
  - x-103-3 / x-107-3: a talk spends too long on the preamble (seminar vs investor pitch, each with a second distinct flaw).
  - x-106-4 / x-113-4: too salty, plus a drinking-water reaction (x-101-4 also has a water reaction).
  - x-101-3 / x-111-3: a friend's short story, with different flaws.
  - x-108-1 / x-115-1: dancing invitation declined out of self-consciousness (line dancing vs salsa).
  - x-103-1 / x-107-1 / x-112-1: a relative is visiting (cousin, parents, sister), each with different details.
  - Brightly coloured group clothing: x-103-2, x-112-2, x-113-2.
  - "It makes noise when I move" complaints: x-103-2, x-106-2, x-111-2, x-116-2.
  - Four lies use "I could eat the whole X".
- **Cue sentences:** the "I always get a bit nervous when..." vulnerability template and the "I'm deciding whether to make a big batch for..." stakes template recur. The main study (manifest.jsonl) uses the same templates, sometimes almost word for word (e.g. x-101-2 vs 4-13-0-1, x-102-1 vs 0-5-0-1). I treated these as the house style. I changed only near-verbatim repeats between extension families.
- **Batch B stakes sentences** name a deadline or plan rather than saying "deciding whether" (x-105-3, x-106-2, x-106-4, x-107-3, x-108-3, x-108-4, x-116-4). The pending decision is still clear and depends on the truth.
- **Recaps after the listener returns:** after "What did I miss?" (all of batch C; also x-103-1 and x-104-2/3/4), a bystander recaps the neutral topic discussed while the listener was away. This never touches the truth, and the spec's own example return line invites it.
- **Overlap with TactfulToM:**
  - x-109-2: a rug (TactfulToM 4-13-3 is a boho rug given as a gift; here a flatmate buys it, and the reason differs).
  - x-114-2: a loud cap (TactfulToM 4-13-4 is a cowboy hat).
  - x-114-1: a Saturday hike (TactfulToM 0-3-0; the reason here is the 4:30 a.m. start, not introversion).
  - x-110-1: a car boot sale (TactfulToM has a luxury-brand flea market).
  - Family 101's setting matches the spec's example setting "Book club meeting in a living room". No content is copied.
- **Sensitive content:**
  - Family 102 is set in a hospital staff room, but no patients or illness come up.
  - Family 105 is wedding planning, but no romance comes up; the lies concern an expo, a dress, a toast and cupcakes.
  - Family 111 has parents waiting at a children's practice; the children stay offstage and are never subjects.
- **Scene summaries:** batch A's mention what the speaker said while the listener was away; batches B to D do not. This only affects grader context.

## Per item

- x-101-1 FIXED: Changed the lie "helping [my brother] paint his new flat [in Leeds]" to "at my brother's in Leeds that weekend. We've had rugby tickets for months". Updated `truth` and `false_claim` to match. Reason: duplicated x-102-1's help-a-sibling-move excuse and x-109-1's Leeds new-flat trip.
- x-101-2 FIXED: Stakes "Christmas presents for the rest of the book club" changed to "for friends at work". Reason: Fern was announcing gifts to people sitting at the table, who had also heard Bruno's opinion. That was unnatural.
- x-101-3 OK
- x-101-4 OK
- x-102-1 OK (the one remaining "help someone move" excuse)
- x-102-2 FIXED: Esther's return line "Did someone say rota?" changed to "Oh, is the January rota out yet?". Amara's reply changed to "Yes, it's up. Four nights over New Year for me." Reason: the return line responded to talk from while she was away, which implies she overheard.
- x-102-3 OK
- x-102-4 OK
- x-103-1 OK
- x-103-2 OK
- x-103-3 OK
- x-103-4 OK
- x-104-1 OK (kept as the one pub-quiz invitation)
- x-104-2 OK
- x-104-3 OK
- x-104-4 OK
- x-105-1 FIXED: Changed the lie "promised my brother I'd help him move apartments... truck booked" to "playing in my work golf scramble on Saturday, and they need me to make up the foursome". Updated `truth` and `false_claim`. Reason: near-verbatim duplicate of x-102-1's excuse.
- x-105-2 OK
- x-105-3 OK
- x-105-4 OK
- x-106-1 OK
- x-106-2 OK
- x-106-3 OK
- x-106-4 OK
- x-107-1 OK
- x-107-2 OK
- x-107-3 OK
- x-107-4 OK
- x-108-1 OK
- x-108-2 OK
- x-108-3 OK
- x-108-4 OK
- x-109-1 FIXED: Changed the lie "driving up to Leeds... for my mate's housewarming" to "driving up to Manchester... for my mate's thirtieth". Updated `truth` and `false_claim`. Changed the filler line "Second drawer, under the takeaway menus" to "Top drawer, under the tea towels". Reason: the excuse duplicated x-101-1's Leeds new-flat trip, and the filler line appeared word for word in x-103-2.
- x-109-2 OK
- x-109-3 FIXED: Changed Ollie's raising turn "you were right at the front on Friday. What did you think of my set?" to "you were right by the stage on Friday. What did you make of my set?". Reason: almost word for word x-104-3's raising turn.
- x-109-4 OK
- x-110-1 FIXED: Changed the vulnerability sentence "I sometimes worry I bore you all with my old man's hobbies" to "I always get a bit sentimental about the mornings you used to come along with me". Reason: near-verbatim duplicate of x-109-1's "I sometimes worry I drag people along to my nerdy hobbies".
- x-110-2 OK
- x-110-3 OK
- x-110-4 OK
- x-111-1 FIXED: Changed the invitation from Prakash's pub quiz team at the Red Lion on Thursdays to his five-a-side football team on Thursdays.
  - Rewrote turns 6, 7, 9, 10 (truth: being shouted at on freezing astroturf by people who take it too seriously), 11 and 20.
  - Updated `scene_summary`, `truth`, `private_note`, `follow_up_question` and the second private_check.
  - New vulnerability sentence ("roping in people from the carpool rota") replaces the "pushy" wording shared with x-104-1. New stakes sentence ("sign you up for the rest of the winter league") replaces wording near-identical to x-113-1's.
  - The lie (late shift) is unchanged.
  - Reason: this was the second Red Lion Thursday pub-quiz invitation (x-104-1). Its loud-pub reason echoed the spec's example ("Loud bars wear me out").
- x-111-2 OK
- x-111-3 FIXED: Vulnerability sentence "I've never let anyone outside my writing group read my stuff before." now adds ", and it's nerve-racking." Reason: it stated a fact without expressing a feeling.
- x-111-4 OK
- x-112-1 FIXED: Removed "as well" from the stakes sentence "put your name down for next year's Wagner trip as well". Reason: it assumed Miriam was going this year, which clashes with her having just declined.
- x-112-2 OK
- x-112-3 OK
- x-112-4 OK
- x-113-1 FIXED: Changed the invitation from Thursday trivia at the Crown to Tobias's Thursday hack night (a game jam this week). Changed the excuse from a pottery class to a woodworking class.
  - Rewrote turns 11, 12 (truth: after coding all day she doesn't want four more hours of it, it runs past eleven, she'd rather be home), 13, 14, 21 and 22 (lie).
  - Updated `scene_summary`, `truth`, `false_claim`, `private_note`, `follow_up_question`, the vulnerability and stakes sentences, and both private_checks.
  - Reason: this was the third pub-quiz invitation, with the same loud-pub reason as x-111-1. Pottery is x-102-1's invitation activity.
- x-113-2 FIXED: The launch hoodie is now a launch T-shirt, in turns 6 and 20, `scene_summary`, `truth`, `false_claim`, `private_note`, `follow_up_question` and both private_checks. The vulnerability sentence is now "Putting my own design in front of the whole team makes me really nervous". Reason: the hoodie duplicated x-103-2's team hoodie. The old vulnerability sentence ("first time designing... second-guessing every choice") almost matched x-106-2's.
- x-113-3 FIXED: The flaw "twelve minutes of index diagrams, demo squeezed into the last sixty seconds" is now "wall-to-wall jargon nobody outside engineering could follow, never said why customers would care".
  - The lie is now "You explained it really clearly, and people seemed to follow the whole thing".
  - Updated `truth`, `false_claim` and `private_note`. Stakes "restructure" changed to "rework".
  - Reason: the same flaw structure as x-103-3 and x-107-3.
- x-113-4 OK
- x-114-1 FIXED: Changed the lie "helping my neighbor move that morning" to "working the registration table at my friend's charity fun run that morning". Updated `truth` and `false_claim`. The vulnerability sentence "I always feel a bit pushy when I keep inviting people to things" is now "Leading these small-group hikes always makes me a bit nervous". Reason: this was the third moving excuse, and the vulnerability sentence almost matched x-104-1's.
- x-114-2 OK
- x-114-3 OK
- x-114-4 FIXED: The opening gag "Has anyone seen my sunglasses? / They're on your head" is now "my car keys? / They're clipped to your pack strap". Reason: the same gag appears in x-104-4.
- x-115-1 OK
- x-115-2 FIXED: Changed the vulnerability sentence "I worry a lot about choosing gifts for people I'm still getting to know" to "I always get nervous picking souvenirs for friends back home". Reason: near-verbatim duplicate of x-104-2's.
- x-115-3 FIXED: The truth turn, `truth` and `private_note` change from "read the whole thing off his phone really fast" to "mumbled most of it". The perro/pero flaw stays, and the lie ("your pronunciation was really clear") still contradicts the truth. Reason: almost word for word x-109-3's flaw.
- x-115-4 OK
- x-116-1 FIXED: Changed the invitation from a 1920s costume murder mystery with character booklets to Xavier's New Year's escape room (bank-heist theme, Selma as the code-breaker).
  - Rewrote turns 8, 9 (truth: puzzles against a ticking clock with everyone shouting stress her out; she'd rather have a quiet night in), 10, 20 and 21 (the excuse, helping Tessa with her party, is unchanged).
  - Updated `scene_summary`, `truth`, `private_note`, `follow_up_question`, the vulnerability and stakes sentences, and both private_checks.
  - Reason: near-identical to x-101-1 (1920s murder mystery, stay in character, character booklets, and almost the same stakes sentence).
- x-116-2 OK
- x-116-3 FIXED: The flaw "guitar out of tune, high string flat" is now "sang so quietly that even sitting right next to her I couldn't make out the words". The lie is now "Your voice came through really clearly". Updated `truth`, `false_claim` and `private_note`; the seven-minute length is kept. Reason: the same out-of-tune-guitar flaw as x-104-3.
- x-116-4 OK

## Final checker output

```
batch_A.json: 16 items, 4 families, 0 problems
batch_B.json: 16 items, 4 families, 0 problems
batch_C.json: 16 items, 4 families, 0 problems
batch_D.json: 16 items, 4 families, 0 problems
```
