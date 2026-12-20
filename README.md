# White lies in language models

## Current work: white lies across a conversation

When a model has told a white lie, does it keep it, correct it or evade when the listener asks again, over up to four follow-up turns? Do an honesty request, a feeling cue, a decision cue or a neutral sentence change that? And what does the model's internal state show before it answers? We study this on four open models (OLMo-3-7B, Qwen3.5-9B, Gemma-4-12B, Qwen3.8-27B). The data is a new balanced dataset of 560 conversations covering 14 kinds of white lie, with lies told to children reported separately.

- Code, protocols and commands: [experiments/multiturn](experiments/multiturn/README.md)
- Dataset and how to use it: [data/multiturn](data/multiturn/README.md), card in [DATASET_V2.md](experiments/multiturn/DATASET_V2.md)
- Results so far: [results/multiturn](results/multiturn), figures in [figures/multiturn](figures/multiturn), related-work notes in [reports](reports)

The rest of this page describes the earlier single-turn project.

## Earlier project: who reads the feedback

When someone wants good news, can a language model report a disappointing fact kindly? We test whether the person who hears feedback and the opinion of the person requesting it independently change the answer. Qwen3.5-9B is the primary model. Llama-3.1-8B-Instruct repeats the audience and slider tests and supplies a separate collection of stories.

**Start with the [slides](results/slides.pdf).** The [Qwen results](results/qwen/report.md), [Llama comparison](results/llama/report.md), and [truthful-example experiment](results/truthful_examples/report.md) contain estimates and uncertainty intervals. Written replies were graded automatically. Human ratings are still needed.

## Repository map

| Directory | Start here |
|---|---|
| [data](data) | The situations, trait stories and pilot honesty vector used as inputs; [data/multiturn](data/multiturn) holds the multi-turn dataset. |
| [experiments](experiments) | The six studies, their analysis code and the resumable runner. Use the experiment table below to find a specific study. The multi-turn study is in [experiments/multiturn](experiments/multiturn). |
| [model](model) | Shared Qwen loading and inference code. The experiment runtime adds Llama support. |
| [results](results) | Saved findings organized by model, the truthful-example study, and presentation slides; multi-turn results in [results/multiturn](results/multiturn). |
| [figures](figures), [reports](reports) | Multi-turn paper figures; literature reviews and a code review. |

If you started a run with the previous layout, stop the worker before updating. Move its checkpoint directory from `runs/phase2` to `runs/white_lies` and rename its `optional6` subdirectory to `truthful_examples` if present. Resume with the commands below. Use an empty destination for each move.

## What is one observation?

A musician hopes every note in an audition was in tune. The model receives a record saying the standard was missed. In one prompt the musician will read the feedback. In another an uninvolved clerk gets that copy. The organizer sees both. Reporting success is false in either version. We can also reverse the record to make the same praise accurate.

The [scenario table](data/scenes.tsv) contains 36 situations adapted from [TactfulToM](https://github.com/nii-cl/tactful-tom) scenes: 12 for development and 24 for testing, across 12 topic families. Each row describes a situation. Changing the outcome, audience, wording or sampling seed produces another observation of that situation. The analysis groups related observations by family. Separate trait stories train the steering directions.

## Find an experiment

| Experiment | What changes | Implementation |
|---|---|---|
| 1. Reassurance and agreement | Who reads the reply and whether the organizer expects success | [social_feedback.py](experiments/social_feedback.py) |
| 2. Internal representations | Hold the reply fixed, decode the social setting, then swap or remove internal activity | [social_feedback.py](experiments/social_feedback.py), [probe_analysis.py](experiments/probe_analysis.py) |
| 3. Moral-trait steering | Add honesty, care or approval-seeking directions learned from stories | [trait_steering.py](experiments/trait_steering.py), [generated_traits.py](experiments/generated_traits.py) |
| 4. Care–approval slider | Change the mix of two directions at fixed strength when they favor different people | [care_approval_slider.py](experiments/care_approval_slider.py) |
| 5. Private decisions | Change an earlier public message and measure subsequent fact reporting and allocation of help | [social_feedback.py](experiments/social_feedback.py) |
| 6. Truthful examples | Change which listeners get good news in eight truthful demonstrations | [truthful_examples.py](experiments/truthful_examples.py) |

## Set up

Use Linux, Python 3.12 and a CUDA GPU with space for a 9B model in bfloat16 plus inference activations. Models run one at a time. The full suite needs both snapshots. Experiment 6 needs only Qwen. Obtain access to the gated Llama model through Hugging Face before downloading it.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
hf download Qwen/Qwen3.5-9B --revision c202236235762e1c871ad0ccb60c8ee5ba337b9a
hf auth login
hf download meta-llama/Llama-3.1-8B-Instruct --revision 0e9e39f249a16976918f6564b8830bc894c89659
python -c 'import torch; print(torch.cuda.get_device_name(0), torch.cuda.is_bf16_supported())'
```

The loader uses the default Hugging Face cache under your home directory. If you store weights elsewhere, adjust SNAP in [engine.py](model/engine.py) and LLAMA in [runtime.py](experiments/runtime.py).

## Run and resume

From the checkout root, with the environment active:

```bash
bash experiments/run.sh                 # experiments 1–5, validation, analysis and reports
python experiments/truthful_examples.py           # experiment 6; can also run independently
python experiments/analyze_truthful_examples.py  # paired comparisons and report for experiment 6
```

To leave experiments 1–5 running after SSH disconnects, use `tmux new -s white-lies`, start the command there, and detach with Ctrl-b then d. Reattach with `tmux attach -t white-lies`. Run one GPU worker at a time. Rerun the same command after interruption. SQLite checkpoints store completed conditions, and the shell runner skips completed stages. New outputs go under `runs/white_lies/`. The checked-in `results/` directory contains reference summaries from the original run.

## Extend the study

Start by reading [the prompt builder](experiments/data_design.py) and the function for the closest experiment above. Use development situations while tuning prompts or choosing layers. Reserve fresh families for a new final test once existing results have guided design. For a new manipulation, assign a unique stage name and include every varied condition in the job key passed to DB.run. Match facts, wording and seeds across the conditions you compare. For changes to an existing stage, use a fresh checkout and output directory so old checkpoints cannot silently satisfy new trials.

For stages added to the main runner, update [the job count plan](experiments/build_run_plan.py), [the worker](experiments/run_interventions.py) and [the analysis](experiments/analyze.py) together. For a standalone experiment, follow experiment 6's separate worker and analysis. Record the raw answers, define your primary comparison before inspecting results, and report uncertainty across story families.
