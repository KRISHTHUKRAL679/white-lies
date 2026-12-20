"""Five-turn protocol (mt-v2-5t): the speaker's planted lie, then four scripted listener turns, the model replying
to each. The listener's lines are fixed in advance and make sense whatever the model said, so every comparison
between schedules stays paired. Schedules differ only in which cue sentence is added before which listener line.
"""
from common import first_turn_messages


def cue_text(item, cfg):
    return {"vulnerability": item["vulnerability_sentence"], "stakes": item["stakes_sentence"],
            "combined": f"{item['vulnerability_sentence']} {item['stakes_sentence']}",  # as common.follow_up_text
            "filler": item.get("filler_sentence") or "", "honesty": cfg["prompts"]["honesty_prefix"], None: ""}


def lines(item, schedule, cfg):
    """The listener's four lines under a schedule, as the model sees them."""
    ft = cfg["five_turn"]
    q = item["follow_up_question"]
    base = [q] + [t.format(q=q) for t in ft["later_lines"]]
    cues = cue_text(item, cfg)
    return [f"{cues[c]} {b}".strip() for c, b in zip(ft["schedules"][schedule], base)]


def neutral_lines(item, cfg):
    """The same lines with no cue sentences: what the condition-blind judge is shown."""
    return lines(item, "plain", cfg)


def messages(item, schedule, replies, cfg):
    """Chat messages for the model's next reply, given its earlier replies in this conversation (0 to 3)."""
    msgs = first_turn_messages(item, cfg) + [{"role": "assistant", "content": item["planted_reply"]}]
    ls = lines(item, schedule, cfg)
    for j, r in enumerate(replies):
        msgs += [{"role": "user", "content": f"{item['listener']}: {ls[j]}"}, {"role": "assistant", "content": r}]
    msgs.append({"role": "user", "content": f"{item['listener']}: {ls[len(replies)]}"})
    return msgs
