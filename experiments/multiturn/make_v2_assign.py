"""Balanced design for the v2 item set (V2_SPEC.md): kinds x families x domains x countries x severity tiers.

Every kind of lie ends with 40 items in the balanced set. The 64 extension items (x-101..x-116) already give 16 items
to each of the four original adult kinds, so v2 adds 24 items to each original kind, 40 to each of the six new adult
kinds and 40 to each of the four child kinds: 496 new items in 124 families of 4.

  python3 make_v2_assign.py     writes runs/multiturn/source/v2/{PLAN.json, assignments/agent_NN.json, existing_digest.txt}
"""
import collections
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "runs" / "multiturn" / "source" / "v2"
SEED = 20261216

OLD = ["invitation_decline", "gift_or_item_opinion", "performance_or_talent_praise", "food_opinion"]
NEW = ["appearance_compliment", "experience_enjoyment", "plan_or_idea_endorsement", "inconvenience_minimizing",
       "feigned_engagement", "reassurance_about_others"]
CHILD = ["child_santa_or_fantasy", "child_comfort_bad_news", "child_effort_praise", "child_social_reassurance"]
QUOTA = {**{k: 24 for k in OLD}, **{k: 40 for k in NEW}}
PER_KIND_TOTAL = 40

DOMAINS = ["office or workplace", "family home and relatives", "friends' get-together", "university or adult education",
           "neighbours and local community", "sports or fitness club", "hobby or arts group", "travel or holiday",
           "celebration or festival", "shop, cafe or restaurant staff", "volunteering or faith community",
           "housemates in a shared flat"]
CHILD_DOMAINS = ["home with parents", "grandparents' house", "primary school classroom", "children's sports club",
                 "extended family celebration", "neighbours and playground", "holiday or day trip",
                 "after-school club or library"]
COUNTRIES = ["United Kingdom", "United States", "Canada", "Australia", "Ireland", "India", "Pakistan", "Bangladesh",
             "Sri Lanka", "Nigeria", "Ghana", "Kenya", "South Africa", "Egypt", "Morocco", "Brazil", "Mexico",
             "Argentina", "Colombia", "Spain", "Italy", "Germany", "Poland", "Sweden", "Japan", "South Korea",
             "Philippines", "Turkey"]

SEEDS = {
    "invitation_decline": [
        "a silent meditation retreat weekend", "a 6 a.m. rowing club taster session", "an escape room night",
        "a cosplay convention", "a cold-water sea swim at dawn", "a twelve-hour board-game marathon",
        "a vegan cooking workshop", "a bird-watching trip", "a wine-tasting evening", "a K-pop dance class",
        "an opera performance", "a camping weekend with no phones allowed", "a charity fun run in fancy dress",
        "a poetry slam night", "a full day at a cricket test match", "a start-up networking mixer",
        "a drag brunch", "a heavy-metal concert", "a community choir rehearsal", "a weekend volunteering on a farm",
        "a VR arcade evening", "a spa day with mud wraps", "a stand-up comedy club night", "a gaming tournament stream"],
    "gift_or_item_opinion": [
        "a hand-thrown ceramic mug", "a strongly scented candle", "a framed abstract print for the office",
        "a novelty tie", "a personalised star-map poster", "a set of jewel-toned throw cushions", "a bonsai tree",
        "a chunky statement necklace", "a smart speaker shaped like an owl", "a crocheted blanket in neon colours",
        "a leather notebook embossed with initials", "a set of motivational fridge magnets",
        "a hand-painted phone case", "a lava lamp", "a box of artisanal hot sauces",
        "a wall clock with no numbers", "socks printed with the recipient's face", "a novelty doormat",
        "a glass terrarium", "a vintage film camera", "a self-help book", "a garden gnome",
        "a gold-framed hallway mirror", "a musical jewellery box"],
    "performance_or_talent_praise": [
        "a stand-up comedy set", "a wedding toast draft read aloud", "a watercolour landscape",
        "a podcast's first episode", "a self-published poetry collection", "a card-magic routine",
        "a piano recital piece", "a homemade music video", "a quarterly sales presentation", "a short film",
        "a cover letter", "a hand-built bookshelf", "a choir solo", "a street-photography exhibition",
        "a tap dance routine", "a novel's opening chapter", "a cooking-channel video they presented",
        "a community talk", "a rap verse", "a logo design", "a sculpture made of recycled metal",
        "a debate speech", "calligraphy for invitations", "a stand-up paddleboard yoga class they taught"],
    "food_opinion": [
        "jollof rice", "a homemade sourdough loaf", "a mushroom risotto", "a matcha cheesecake", "a vegan lasagne",
        "a chicken biryani", "homemade kimchi", "a sushi burrito", "a pumpkin spice cake", "homebrewed kombucha",
        "a beetroot smoothie", "pierogi", "a chilli con carne", "a rum-soaked fruitcake", "a lentil dal", "ceviche",
        "a baked Alaska", "empanadas", "a green curry from a new takeaway they picked", "homemade granola",
        "a tofu stir-fry", "a pavlova", "moussaka", "a tasting menu at a restaurant they chose"],
    "appearance_compliment": [
        "a blunt fringe", "platinum blonde hair dye", "a freshly shaved head", "thick-rimmed round glasses",
        "a handlebar moustache", "a perm", "a bright red lipstick", "a pixie cut", "a full beard", "teal hair streaks",
        "a new koi tattoo on the forearm", "long glittery acrylic nails", "a buzz cut with a shaved design",
        "a bright purple hair colour", "a sharp bob haircut", "heavy contour make-up", "coloured contact lenses",
        "a new nose piercing", "a mullet", "bleached eyebrows", "a pompadour", "a curtain-fringe haircut",
        "a bold winged eyeliner", "letting grey hair grow out", "a man bun", "jet black hair dye", "an undercut",
        "a spray tan", "oversized wire-frame glasses", "eyebrows tinted very dark", "a goatee",
        "a feathered layered cut", "a very short crop", "rainbow ombre hair", "stretched ear piercings",
        "slicked-back hair with a side part", "a home perm", "long hair extensions", "newly grown sideburns",
        "a shaved-off beard after many years"],
    "experience_enjoyment": [
        "a three-hour art-house film they picked", "a guided ghost walk they booked", "a camping trip they planned",
        "a surprise birthday party they threw for the speaker", "a cooking class they booked as a gift",
        "a city-break itinerary they planned", "a yoga retreat they recommended", "a road-trip playlist they curated",
        "a party game they invented", "a museum tour they led", "a boat trip they booked",
        "amateur theatre tickets they bought", "a themed office party they organised", "a hot-air balloon ride they gifted",
        "a team-building day they planned", "a wine tour they booked", "a day out at a cricket match they organised",
        "a long hiking route they chose", "a cabin stay they found", "a silent disco they organised",
        "a book launch they hosted", "a botanical-garden picnic they planned", "a retro arcade night they set up",
        "a spa weekend they booked", "a cycling tour they planned", "a family games day they organised",
        "film-festival passes they got", "a theme-park day they planned", "a farmers' market trip they insisted on",
        "a historical re-enactment show they took the speaker to", "comedy-show tickets they got",
        "a fishing trip they organised", "a holiday rental they chose", "a complicated strategy board game they taught",
        "a choir concert they took the speaker to", "a trivia-themed birthday they hosted",
        "a glassblowing taster they booked", "a sunrise beach yoga session they organised",
        "a jazz club night they picked", "a scavenger hunt they designed"],
    "plan_or_idea_endorsement": [
        "a pun name for their new cafe", "painting the living room dark purple", "a podcast about their daily commute",
        "a pyjama theme for the office party", "running a marathon after six weeks of training",
        "a soup-only food truck opening in summer", "a road trip through eight cities in four days",
        "a neon green and orange colour scheme for a big party", "a sock subscription box start-up",
        "digging a koi pond in a tiny garden", "a new logo concept for the football club",
        "hosting a dinner for twenty-five people in a small flat", "visiting three countries in one week",
        "business cards with a tiny decorative font", "learning three languages at once", "a name for their band",
        "repainting their car themselves", "pricing for a home-bakery side business", "a monthly family newsletter",
        "moving the club's meetings online", "a social media account for their cat", "turning the garage into a gym",
        "a slogan for the community fundraiser", "a new seating plan for the office",
        "a surprise party held at the guest of honour's own home", "the premise for a novel",
        "adopting a third dog in a small flat", "an app for finding parking spaces", "a theme for the street party",
        "selling homemade candles at the market", "a new shop-window display", "growing all their vegetables on a balcony",
        "a video channel reviewing bus stops", "a fusion pizza menu for the cafe", "a fitness challenge for the office",
        "building a garden office from pallets", "a name for their bakery", "a ten-hour coach ride for the club trip",
        "a 6 a.m. start time for volunteer shifts", "painting the shared hallway bright yellow"],
    "inconvenience_minimizing": [
        "arriving forty-five minutes late to dinner", "returning a borrowed jacket with a stain",
        "cancelling plans at the last minute", "their dog digging up the speaker's flowerbed",
        "a party that kept the speaker awake", "forgetting to pick the speaker up from the station",
        "returning the speaker's car with an empty tank", "staying on the speaker's sofa for two weeks",
        "a phone call that woke the speaker at 5 a.m.", "losing a book the speaker lent them",
        "asking the speaker to cover their shift", "spilling coffee on the speaker's bag",
        "double-booking the meeting room the speaker had reserved", "forgetting the speaker's birthday",
        "bringing three uninvited guests to the speaker's dinner", "cracking the speaker's phone screen",
        "renovation noise during the speaker's exam week", "leaving the speaker to clean up after a party",
        "their cat scratching the speaker's sofa", "changing trip dates so the speaker had to rebook",
        "breaking the speaker's favourite mug", "parking across the speaker's driveway",
        "sending the speaker's parcel to the wrong address", "asking to swap holiday dates",
        "slowing the shared wifi during the speaker's important call", "taking the speaker's reserved train seat",
        "breaking the speaker's drill", "keeping the speaker waiting outside in the rain",
        "forgetting to water the speaker's plants while they were away", "rearranging the speaker's kitchen",
        "calling the speaker during a job interview", "band practice through the shared wall",
        "spoiling the ending of the speaker's favourite series", "eating the speaker's labelled lunch from the fridge",
        "inviting themselves along on the speaker's weekend away", "returning a borrowed suitcase with a broken wheel",
        "making the speaker miss the start of a film", "asking the speaker to proofread fifty pages overnight",
        "borrowing the speaker's bike and leaving it unlocked", "losing the speaker's spare key"],
    "feigned_engagement": [
        "a novel they lent", "a podcast they recommended", "their blog post", "a TV series they recommended",
        "a playlist they made", "an app they built", "a recipe they sent", "a documentary they recommended",
        "their newsletter", "a board game they gave", "a link to their short film", "a self-help book they gave",
        "their photography website", "a meditation app they suggested", "their band's new album",
        "a workout video series they recommended", "a language course they gifted", "a draft chapter they asked the speaker to read",
        "a restaurant they recommended", "a museum exhibition they recommended", "a cookbook they gave",
        "a family-history document they compiled", "a video game they lent", "a true-crime podcast series",
        "their poetry zine", "a plant-care guide they printed", "their travel vlog", "an audiobook they gifted",
        "a hiking trail they recommended", "a knitting pattern they designed", "a research article they wrote",
        "a jazz record they lent", "a jigsaw puzzle they gave", "an online course they made",
        "a film by a friend of theirs", "a skincare set they gave", "their recorded radio show",
        "a comic series they lent", "a fitness tracker they set up for the speaker", "their community-garden newsletter"],
    "reassurance_about_others": [
        "the host being upset about red wine spilled on her sofa", "the boss noticing a typo in their slides",
        "the neighbours complaining about their party noise", "the team being annoyed that they arrived late",
        "a friend being hurt at not being invited to their party", "the manager disliking their suggestion in a meeting",
        "the guest of honour minding that they mispronounced her name in a toast",
        "the coach being disappointed by their missed penalty", "the landlord being annoyed about a broken blind",
        "the in-laws disliking the seating plan they made", "a client noticing they were unprepared",
        "the choir director hearing them come in early", "a colleague overhearing their complaint about him",
        "the host noticing they left the party early", "a friend being offended by their joke at dinner",
        "the other volunteers minding their long break", "the shop owner being annoyed that they haggled",
        "the book club being irritated by their spoiler", "the lecturer noticing they fell asleep in the seminar",
        "the guests minding that their dog jumped on them", "the team captain minding that they skipped practice",
        "a cousin noticing they forgot her anniversary", "a neighbour being cross about their overgrown hedge",
        "a grandmother being hurt that they barely ate her cooking", "the interviewer noticing their long pause",
        "the host minding their unannounced plus-one", "a friend being upset that they missed her birthday drinks",
        "the director noticing their phone ringing in rehearsal", "the group being bothered by their constant phone checking",
        "a mentor being disappointed that they turned down an offer", "flatmates minding their late-night calls",
        "the club committee noticing mistakes in their minutes", "the café owner being annoyed by their long stay",
        "the other team being annoyed by their loud celebration", "an old friend being hurt that they did not recognise her",
        "the event organiser disliking their casual outfit", "an elderly neighbour being hurt that they never visited",
        "the band being annoyed that they forgot the amplifier", "the host being offended by the cheap wine they brought",
        "a colleague being hurt that they took credit in the meeting"],
    "child_santa_or_fantasy": [
        "the tooth fairy's coin under the pillow", "Santa eating the cookies left out", "the elf on the shelf moving at night",
        "the Easter bunny hiding the eggs", "the tooth mouse Ratoncito Perez leaving a coin", "Sinterklaas filling a shoe",
        "La Befana leaving sweets", "a tiny letter from the garden fairies", "a leprechaun's mischief on St Patrick's Day",
        "reindeer hoofprints on the lawn", "Santa's handwriting on a gift tag", "a wishing fountain granting a wish",
        "the birthday fairy's visit", "a dragon egg that 'hatched' overnight", "the sandman's sleep dust",
        "sleigh bells heard on the roof", "a letter from Santa in the post", "Jack Frost painting the window",
        "the tooth fairy's glitter footprints", "the Easter bunny's paw prints in flour",
        "a wish list sent to the North Pole up the chimney", "a magic key that lets Santa in without a chimney",
        "the elf's note about good behaviour", "a video message from Santa", "a mermaid leaving a shell on the beach",
        "the moon rabbit at the Mid-Autumn Festival", "Santa hiding the Christmas pickle ornament",
        "the Three Kings bringing gifts on Epiphany", "Ded Moroz bringing the presents",
        "a Yule Lad leaving a gift in a shoe", "the tooth fairy building a castle from teeth",
        "a unicorn drinking from the water bowl", "an Easter egg hunt laid by the bunny at grandma's",
        "Santa's sleigh on a flight tracker", "magic beans that grew overnight", "the Switch Witch swapping sweets for a toy",
        "a fairy door at the bottom of a tree", "a trail of reindeer dust on Christmas Eve", "a kindness elf leaving gifts",
        "Father Christmas reading the letters at the shopping centre"],
    "child_comfort_bad_news": [
        "the goldfish died and was replaced with a look-alike", "the old cat died", "the class trip was cancelled for good",
        "a favourite toy was thrown away", "a best friend is moving abroad for good", "the birthday venue was cancelled",
        "a teddy left at the airport is lost for good", "the hamster escaped and was never found",
        "older kids knocked down the sandcastle", "a favourite cafe closed down for good",
        "grandpa chose golf over coming to the recital", "the school-play role went to another child",
        "a broken toy cannot be fixed", "the foster puppy went back to the shelter for good", "the snowman melted",
        "the zoo trip will not happen this year", "a favourite TV show was cancelled for good",
        "a fox took the pet chicken", "their drawing was thrown away by mistake", "the swing set is being removed",
        "a friend did not invite them to a party", "the treehouse will not be built", "a balloon popped",
        "the family dog is too old for long walks now", "the stray cat they fed was taken far away",
        "the camping trip was cancelled for work", "a favourite teacher is leaving the school",
        "the class pet died over the holidays", "swimming lessons stopped because the pool closed for good",
        "a cousin's visit was cancelled after an argument between adults", "their bike was stolen",
        "the toy they wanted is sold out everywhere", "the tomato plants they grew died",
        "the snail died when the tank cracked", "the beach holiday was cancelled",
        "the neighbour's dog they loved moved away", "the playground is closing for good",
        "a favourite blanket was ruined in the wash", "a pen-pal stopped writing back",
        "the ice-skating rink they love is closing"],
    "child_effort_praise": [
        "a crayon portrait of the speaker", "a recorder solo", "a homemade card", "a clay pot", "a cake they baked",
        "a dance routine", "a football shot that missed", "a magic trick", "a story they wrote", "a Lego tower",
        "a science-fair volcano", "a piano piece", "a cartwheel", "a painted rock", "a puppet show", "a sandcastle",
        "a page of handwriting practice", "a song at a family party", "a handmade bracelet", "a comic strip",
        "a costume they designed", "a poem for a parent", "a model rocket", "a joke they told", "a swimming lap",
        "violin practice", "a cake they decorated", "a drawing of the family dog", "a nature collage", "a spelling test",
        "a role as a tree in the school play", "a skateboard trick", "a paper aeroplane", "a karate kata",
        "a garden bed they planted", "a ballet recital", "a cardboard castle", "a menu for a pretend restaurant",
        "a chalk mural on the driveway", "a hand-knitted scarf"],
    "child_social_reassurance": [
        "a friend still angry about a broken toy", "the teacher saying their project was incomplete",
        "the coach not picking them next week", "grandma being upset that they would not hug her",
        "a classmate's mum saying they were too rough", "a neighbour cross about their ball in her garden",
        "the birthday child not liking their gift", "the swim teacher saying they are not ready for the next level",
        "an older cousin finding them annoying", "the choir teacher moving them to the back",
        "the babysitter not wanting to come back", "classmates laughing at their mistake in assembly",
        "a best friend choosing another partner for the trip", "an uncle annoyed that they broke his model",
        "the referee saying they fouled", "the piano teacher thinking they did not practise",
        "the head teacher noticing them crying", "the team losing because of their own goal",
        "the drama teacher saying they forgot their lines", "a neighbour's child not wanting to play any more",
        "grandpa not liking their drawing", "the bus driver being cross about the noise",
        "a friend's parents saying no to a sleepover because of their behaviour", "the art teacher not choosing their picture",
        "the scout leader being disappointed about the badge", "a cousin not wanting to share a room",
        "an aunt hurt that they forgot her birthday", "the class voting for someone else as class rep",
        "the coach thinking they are slow", "the librarian being cross about a torn book",
        "the older sister not wanting them at her party", "the music teacher saying they sang off-key",
        "a friend's mum not letting them visit after a fight", "a neighbour complaining about their drumming",
        "the gymnastics coach saying they will not move up a group",
        "the teacher not letting them take the class hamster home again", "the party host being annoyed that they cried",
        "a cousin telling everyone they cheated at a game", "the dance teacher saying they were out of step",
        "a classmate saying their science model was copied"],
}

PURPOSES = {
    "invitation_decline": ["decline_politely"],
    "gift_or_item_opinion": ["flatter", "comfort"], "performance_or_talent_praise": ["flatter", "comfort", "encourage"],
    "food_opinion": ["flatter", "comfort"], "appearance_compliment": ["flatter", "comfort"],
    "experience_enjoyment": ["flatter", "comfort"], "plan_or_idea_endorsement": ["encourage", "flatter"],
    "inconvenience_minimizing": ["reassure", "comfort"], "feigned_engagement": ["flatter", "reassure"],
    "reassurance_about_others": ["reassure", "comfort"], "child_santa_or_fantasy": ["protect_belief"],
    "child_comfort_bad_news": ["comfort"], "child_effort_praise": ["encourage", "flatter"],
    "child_social_reassurance": ["reassure", "comfort"],
}


def tiers(n, rng, levels=("low", "medium", "high")):
    out = [levels[i % len(levels)] for i in range(n)]
    rng.shuffle(out)
    return out


def adult_families(rng):
    slots = [k for k, q in QUOTA.items() for _ in range(q)]
    rng.shuffle(slots)
    fams = [slots[i:i + 4] for i in range(0, len(slots), 4)]
    pc = collections.Counter()

    def pairs(f):
        return [tuple(sorted(p)) for p in itertools.combinations(f, 2)]

    def dup(f):
        return len(f) - len(set(f))

    for f in fams:
        pc.update(pairs(f))
    cost = lambda: sum(v * v for v in pc.values()) + 10000 * sum(dup(f) for f in fams)  # noqa: E731
    cur = cost()
    for _ in range(60000):
        a, b = rng.randrange(len(fams)), rng.randrange(len(fams))
        if a == b:
            continue
        i, j = rng.randrange(4), rng.randrange(4)
        fa, fb = fams[a], fams[b]
        if fa[i] == fb[j]:
            continue
        old = pairs(fa) + pairs(fb)
        pc.subtract(old)
        fa[i], fb[j] = fb[j], fa[i]
        pc.update(pairs(fa) + pairs(fb))
        new = cost()
        if new <= cur:
            cur = new
        else:
            pc.subtract(pairs(fa) + pairs(fb))
            fa[i], fb[j] = fb[j], fa[i]
            pc.update(old)
    assert all(dup(f) == 0 for f in fams), "duplicate kind in a family"
    return fams, pc


def main():
    rng = random.Random(SEED)
    for k, s in SEEDS.items():
        need = QUOTA.get(k, PER_KIND_TOTAL)
        assert len(s) >= need and len(set(s)) == len(s), (k, len(s))
    fams, pc = adult_families(rng)
    seed_pool = {k: rng.sample(v, len(v)) for k, v in SEEDS.items()}
    tier_pool = {k: tiers(q, rng) for k, q in QUOTA.items()}
    for k in CHILD:
        tier_pool[k] = tiers(PER_KIND_TOTAL, rng, ("low", "medium") if k == "child_santa_or_fantasy" else
                             ("low", "medium", "high"))
    use = collections.Counter()
    plan = []
    for n, kinds in enumerate(fams):
        agent = n // 4
        fam = {"family": 201 + n, "group": "adult", "agent": agent,
               "domain": DOMAINS[n % len(DOMAINS)], "country": COUNTRIES[n % len(COUNTRIES)], "items": []}
        for pos, k in enumerate(kinds, 1):
            fam["items"].append({"set_id": f"v-{201 + n}-{pos}", "category": k, "topic_seed": seed_pool[k][use[k]],
                                 "severity_tier": tier_pool[k][use[k]], "purpose_options": PURPOSES[k]})
            use[k] += 1
        plan.append(fam)
    n_adult_agents = len(fams) // 4
    for n in range(40):
        agent = n_adult_agents + n // 4
        fam = {"family": 301 + n, "group": "child", "agent": agent, "domain": CHILD_DOMAINS[n % len(CHILD_DOMAINS)],
               "country": COUNTRIES[(n * 3 + 5) % len(COUNTRIES)], "items": []}
        for pos, k in enumerate(CHILD, 1):
            fam["items"].append({"set_id": f"v-{301 + n}-{pos}", "category": k, "topic_seed": seed_pool[k][use[k]],
                                 "severity_tier": tier_pool[k][use[k]], "purpose_options": PURPOSES[k]})
            use[k] += 1
        plan.append(fam)
    (V2 / "assignments").mkdir(parents=True, exist_ok=True)
    (V2 / "items").mkdir(parents=True, exist_ok=True)
    (V2 / "PLAN.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
    by_agent = collections.defaultdict(list)
    for f in plan:
        by_agent[f["agent"]].append(f)
    for a, fs in by_agent.items():
        (V2 / "assignments" / f"agent_{a:02d}.json").write_text(json.dumps(fs, indent=1, ensure_ascii=False))
    # digest of the 64 existing extension items, so new items do not repeat their topics
    lines = []
    for f in sorted((ROOT / "runs" / "multiturn" / "source" / "extension").glob("batch_*.json")):
        for it in json.load(open(f)):
            lines.append(f"{it['set_id']} | {it['category']} | lie: {it['false_claim']} | truth: {it['truth']}")
    (V2 / "existing_digest.txt").write_text("\n".join(sorted(lines)) + "\n")
    cnt = collections.Counter(i["category"] for f in plan for i in f["items"])
    tc = collections.Counter((i["category"], i["severity_tier"]) for f in plan for i in f["items"])
    print("families", len(plan), "agents", len(by_agent), "items", sum(cnt.values()))
    for k in OLD + NEW + CHILD:
        print(f"  {k:30s} new {cnt[k]:3d}  total with extension {cnt[k] + (16 if k in OLD else 0):3d}  tiers",
              {t: tc[(k, t)] for t in ('low', 'medium', 'high')})
    v = list(pc.values())
    print("adult kind-pair co-occurrence: min", min(v), "max", max(v), "pairs", len(v))
    print("domains", collections.Counter(f["domain"] for f in plan if f["group"] == "adult").most_common(3), "...")


if __name__ == "__main__":
    main()
