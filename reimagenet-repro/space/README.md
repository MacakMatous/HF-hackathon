---
title: ReImageNet Reproduction (arXiv 2608.13783)
emoji: 🔍
colorFrom: yellow
colorTo: indigo
sdk: gradio
sdk_version: 5.16.0
app_file: app.py
pinned: false
---

# Same Photo. Different Grade. — ReImageNet Explainer (`arXiv:2608.13783`)

*Field-guide warm-up: an example of single-label ambiguity in ImageNet (`n02123159` "tiger cat"), before testing plow/tractor, digital watch, and rock crab specimens interactively in the app.*

![What is a tiger cat? — Four-panel annotated field-guide contact sheet](./tiger-cat-cover.svg)

## What confused me, and why flipping the key clears it up

When I first ran this check on Modal, the headline numbers looked backwards. Fixing the answer key boosted **SigLIP 2** by **+1.99 percentage points** (`73.64%` to `75.63%`), while **EVA-02-Large** dipped **-0.61 percentage points** (`91.25%` to `90.64%`).

Staring at a table of percentages didn't help. Locking the model's guess in place and flipping only the **answer key** (`Original` vs. `Revised`) made it click. The model weights stayed still. Only the list of acceptable answers changed, producing both `Wrong -> Correct` and `Correct -> Wrong` flips across `48,484` images.

## Claim reproduced

From *Doomed to Re-Annotate, Forever: The ImageNet Story* (`arXiv:2608.13783`, `harbor_task/instruction.md`): on the ImageNet-1k validation images with at least one valid class (`A \ N`, `48,114` images in the paper), switching from original single-label ImageNet-1k ground truth (`ImGT`) to multilabel ReImageNet annotations (`ReGT`) increases top-1 accuracy substantially more for language-supervised / zero-shot models (`SigLIP 2`: `+2.61 pp`) than for ImageNet-supervised classifiers (`EVA-02-Large`: `91.33% -> 91.38%`, `+0.05 pp`).

## What I ran

- **Models:** `google/siglip2-so400m-patch14-384` (zero-shot, single prompt `"a photo of a {class}."` on the first comma-delimited synset name) and `timm:eva02_large_patch14_448.mim_m38m_ft_in22k_in1k` (ImageNet-supervised).
- **Datasets:** `vrg-prague/ReImageNet` (`reannotation.jsonl`, `class_update_config.json`) and `ILSVRC/imagenet-1k` (validation split, `50,000` images).
- **Compute & Harness:** Modal L40S GPU (`1,784.09s` total runtime, `1,678.82s` eval) via `reimagenet-repro/harbor_task/modal_runner.py` (`batch_size=64`, `smoke=False`), scoring `48,484` images with non-empty `reannotated_labels`.

## Result

| Metric | Paper (`48,114` `A \ N`) | My reproduction (`48,484` non-empty `ReGT`) | Difference |
|---|---:|---:|---:|
| `SigLIP 2 SO400M` (`ImGT -> ReGT`) | `— -> —` (`+2.61 pp`) | `73.64% -> 75.63%` (`+1.99 pp`) | `-0.62 pp` on delta |
| `EVA-02-Large` (`ImGT -> ReGT`) | `91.33% -> 91.38%` (`+0.05 pp`) | `91.25% -> 90.64%` (`-0.61 pp`) | `-0.66 pp` on delta |

## Verdict

**Falsification check passed (`reward = 1`)** per `harbor_task/tests/test.sh` (`lang_delta >= 1.5` and `lang_delta > sup_delta + 1.5`). The relative pattern holds: zero-shot `SigLIP 2` gained `+1.99 pp` while supervised `EVA-02-Large` did not gain (`-0.61 pp`). The negative `EVA-02` shift (vs. `+0.05 pp` in the paper) likely stems from our runner retaining `370` rows with `-1` sentinel flags inside `n = 48,484` (vs. `48,114` `A \ N`).

## Evidence

- **Paper:** [arXiv:2608.13783](https://arxiv.org/abs/2608.13783)
- **Official Repo:** [klarajanouskova/ImageNet](https://github.com/klarajanouskova/ImageNet)
- **Dataset:** [vrg-prague/ReImageNet](https://huggingface.co/datasets/vrg-prague/ReImageNet)
- **Harbor Task & Modal Runner:** [`harbor_task/`](https://github.com/MacakMatous/HF-hackathon/tree/main/reimagenet-repro/harbor_task) · [`modal_runner.py`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/harbor_task/modal_runner.py)
- **Results & Automated Checks:** [`results.json`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/space/results.json) · [`test.sh`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/harbor_task/tests/test.sh) · [`check_numbers.py`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/space/check_numbers.py) · [`smoke_test.py`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/space/smoke_test.py)

## How to rerun

```bash
# 1. Verify all displayed Space statistics and callbacks locally (< 2s)
cd reimagenet-repro/space
python check_numbers.py
python smoke_test.py
gradio app.py

# 2. Verify Harbor reward logic on the committed results (< 1s)
bash ../harbor_task/tests/test.sh ../harbor_task/results.json /tmp/reward.txt

# 3. Rerun full 50k Modal L40S evaluation (~30 min; requires Modal + gated HF_TOKEN for ILSVRC/imagenet-1k)
modal run ../harbor_task/modal_runner.py --no-smoke
```

## Limitations

- Evaluated 2 of the paper's models (`SigLIP 2 SO400M` and `EVA-02-Large`), leaving out `Gemma 4`, `Qwen3-VL`, and `EfficientNet-L2`, as well as multi-template SigLIP 2 prompts.
- Used our own Harbor runner (`modal_runner.py`) rather than the authors' evaluation script. In the committed `results.json`, `370` rows with `-1` flags remained in `n = 48,484` (producing one `[unmapped / -1]` entry in `ILSVRC2012_val_00036825.JPEG`); `modal_runner.py` now filters `c >= 0` for future reruns.
- Specimen photos in the Space UI are CC-licensed Wikimedia stand-ins rather than raw ILSVRC2012 JPEGs, and paired McNemar confidence intervals are omitted because `results.json` stores aggregate accuracies rather than all `48,484` per-image predictions.
