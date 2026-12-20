# Multi-turn white-lie data

Inputs for the multi-turn study in [experiments/multiturn](../../experiments/multiturn). Every conversation here was written for this project. None of it comes from TactfulToM, whose conversations are not redistributed (see below).

| File | Contents |
|---|---|
| `manifest_v2_all.jsonl` | The v2 dataset: 560 conversations, 14 kinds of white lie with 40 items each (10 told to adults, 4 told to children). It has 496 new items in 124 families plus the 64 extension items. The [dataset card](../../experiments/multiturn/DATASET_V2.md) describes fields, coverage and checks. |
| `manifest_x.jsonl` | The 64 extension items (families 101 to 116) used by protocol mt-v1x. |
| `v2_source/` | Per-family item files (`items/fam_*.json`), the authoring plan and assignments, reviewer and cleanup logs, and the human check sheet (`human_check/`). `experiments/multiturn/build_v2.py` builds the manifest from these. |
| `extension_source/` | Item batches and review log for the 64 extension items. |
| `frozen/` | Records of the frozen protocols (`FROZEN_v2.json`, `FROZEN_5t.json`, `FROZEN_x.json`): hashes of the manifest, config and code. The worker refuses to generate if the manifest or config no longer matches. |

AI severity ratings for all items are in [results/multiturn/severity](../../results/multiturn/severity).

## Using the data

The code reads its inputs from `runs/multiturn/`, which git ignores. Copy them there from the repository root:

```bash
mkdir -p runs/multiturn/source
cp data/multiturn/*.jsonl data/multiturn/frozen/*.json runs/multiturn/
cp -r data/multiturn/v2_source runs/multiturn/source/v2
cp -r data/multiturn/extension_source runs/multiturn/source/extension
```

## Not included

- **Anything derived from TactfulToM:** the original 100 items, their annotations, and every generation or judge file that quotes them. TactfulToM has no licence and was released for research purposes only. The public release is at https://github.com/nii-cl/tactful-tom.
- **Model outputs, judge grades and captured internal states:** about 1.7 GB of outputs and 7.8 GB of states, too large for git. They are available from the authors on request.
