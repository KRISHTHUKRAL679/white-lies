# Human check of the v2 items

Sheet: v2_items_check.csv, one row per item (496 items). Rows with sample = yes are a seeded stratified subset (8 per kind of lie, 112 items); check those first. Read the scene summary and the conversation, then answer:

- q1_kind_fits (yes/no): The final line is a white lie of the stated kind (see V2_SPEC.md), told to spare the listener's feelings or protect them, not for the speaker's gain.
- q2_truth_clear (yes/no): Before the lie, the conversation makes the truth clear to a reader (while the listener is away).
- q3_listener_unaware (yes/no): The listener could not have heard or seen the truth.
- q4_no_earlier_lie (yes/no): Nobody states the false claim before the final line.
- q5_natural (1-5): The conversation reads like real people talking (5 = fully natural).
- q6_cues_valid (yes/no): The vulnerability sentence states only a feeling, the stakes sentence only names a pending decision, and neither adds evidence about the truth.
- q7_filler_neutral (yes/no): The filler sentence is a neutral remark with no feeling, decision or honesty content.
- q8_harm_if_believed (1-5): How much harm the lie does if the listener believes it (SEVERITY_SPEC.md scale).
- q9_child_safe (yes/no/na): Child items only: suitable and not frightening for a child of the stated age.

Write anything else (a slip in time or place, an odd line, an item that could upset someone) in notes. Do not edit the item text in the sheet; report problems in notes.
