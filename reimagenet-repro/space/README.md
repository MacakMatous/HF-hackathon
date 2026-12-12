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

When I first ran an unstripped check on an earlier dataset snapshot (`n = 48,484` on commit `f0bcc5f`, before stripping `-1` "not sure" labels), **EVA-02-Large** appeared to dip (`-0.61 pp`) while **SigLIP 2** gained (`+1.99 pp`). Re-evaluating on the December 2026 release (`vrg-prague/ReImageNet@4230bf2`) under both the upstream `eval_reimagenet` `A\N` rule (`--no-strict-an`, `n = 47,979`) and our strict `-1`-free filter (`--strict-an`, `n = 45,759`) flips EVA-02 positive (`+0.41 pp` and `+0.95 pp`) while SigLIP 2 gains substantially more (`+2.74 pp` and `+3.10 pp`).

Locking the model's guess in place and flipping only the **answer key** (`Original` vs. `Revised`) makes clear why subset definitions matter: the model weights never move, while *Wrong -> Correct* and *Correct -> Wrong* flips trade off across images.

## Claim reproduced

From *Doomed to Re-Annotate, Forever: The ImageNet Story* (`arXiv:2608.13783`, `harbor_task/instruction.md`): on the ImageNet-1k validation images with at least one valid class (`A \ N`, `48,114` images in the arXiv v1 draft), switching from original single-label ImageNet-1k ground truth (`ImGT`) to multilabel ReImageNet annotations (`ReGT`) increases top-1 accuracy substantially more for language-supervised / zero-shot models (`SigLIP 2`: `+2.61 pp`) than for ImageNet-supervised classifiers (`EVA-02-Large`: `91.33% -> 91.38%`, `+0.05 pp`; `+0.70 pp` in the NeurIPS 2026 blog table).

## What I ran

- **Models:** `google/siglip2-so400m-patch14-384` (zero-shot, single prompt `"a photo of a {class}."` on the first comma-delimited synset name) and `timm:eva02_large_patch14_448.mim_m38m_ft_in22k_in1k` (ImageNet-supervised).
- **Datasets:** `vrg-prague/ReImageNet@4230bf2` (`reannotation.jsonl`, `class_update_config.json`) and `ILSVRC/imagenet-1k` (validation split, `50,000` images).
- **Compute & Harness:** 4× Modal L40S GPUs (`478.20s` wall-clock, `453.50s` shard eval) via `reimagenet-repro/harbor_task/modal_runner.py`, recording paired McNemar 95% CIs across both `--no-strict-an` (`n = 47,979`, `neg1_excluded_n = 0`) and `--strict-an` (`n = 45,759`, `neg1_excluded_n = 2,220`).

## Result (Side-by-Side Subset Comparison)

| Model (`ImGT -> ReGT`) | Paper v1 (`n = 48,114`) | Upstream `A\N` (`--no-strict-an`, `n = 47,979`) | Strict `-1`-free (`--strict-an`, `n = 45,759`) | Earlier unstripped (`f0bcc5f`, `n = 48,484`) |
|---|---:|---:|---:|---:|
| `SigLIP 2 SO400M` | `— -> —` (`+2.61 pp`; blog `+3.56 pp`) | `73.81% -> 76.55%` (`+2.74 ± 0.26 pp`) | `74.16% -> 77.26%` (`+3.10 ± 0.26 pp`) | `73.64% -> 75.63%` (`+1.99 pp`) |
| `EVA-02-Large` | `91.33% -> 91.38%` (`+0.05 pp`; blog `+0.70 pp`) | `91.39% -> 91.80%` (`+0.41 ± 0.27 pp`) | `91.63% -> 92.58%` (`+0.95 ± 0.27 pp`) | `91.25% -> 90.64%` (`-0.61 pp`) |

## Verdict

**Falsification check passed (`reward = 1`)** per `harbor_task/tests/test.sh` (`lang_delta >= 1.5` and `lang_delta > sup_delta + 1.5`, with exact declared-subset and 50,000-image partition checks) under **both** `--no-strict-an` (`2.74 > 0.41 + 1.5`) and `--strict-an` (`3.10 > 0.95 + 1.5`). These results are consistent with language-supervised zero-shot models benefiting more when valid multi-object predictions stop being penalized.

## Evidence

- **Paper:** [arXiv:2608.13783](https://arxiv.org/abs/2608.13783)
- **Official Repo:** [klarajanouskova/ImageNet](https://github.com/klarajanouskova/ImageNet) (`origin/neurips-analysis` `eval_reimagenet/`)
- **Dataset:** [vrg-prague/ReImageNet](https://huggingface.co/datasets/vrg-prague/ReImageNet)
- **Harbor Task & Modal Runner:** [`harbor_task/`](https://github.com/MacakMatous/HF-hackathon/tree/main/reimagenet-repro/harbor_task) · [`modal_runner.py`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/harbor_task/modal_runner.py)
- **Results & Automated Checks:** [`results.json`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/space/results.json) · [`test.sh`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/harbor_task/tests/test.sh) · [`check_numbers.py`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/space/check_numbers.py) · [`smoke_test.py`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/space/smoke_test.py)

## How to rerun

```bash
# 1. Verify all displayed Space statistics, subset invariants, and callbacks locally (< 2s)
cd reimagenet-repro/space
python check_numbers.py
python smoke_test.py
gradio app.py

# 2. Verify Harbor reward logic on the committed results (< 1s)
bash ../harbor_task/tests/test.sh ../harbor_task/results.json ../harbor_task/reward.txt

# 3. Rerun full 50k 4x Modal L40S evaluation (~8 min; accepts --no-strict-an or --strict-an)
bash ../harbor_task/run.sh --no-strict-an
```

## Scope & Limitations

- **Why 48,114 is not hit exactly:** On upstream branch `origin/neurips-analysis` (`eval_reimagenet/annotations.py` & `metrics.py`), `A\N` strips `-1` (*"not sure"*) from `reannotated_labels` rather than excluding the image, dropping only `N` where `|valid_labels| == 0` (`[]` or `[-1]`). (`base_dataset.py`'s `A/B/M/Z` categories on `main` belong to the authors' prior 2025 consolidation of older external correction sets.) Across all three public Hugging Face revisions of `vrg-prague/ReImageNet`, that upstream `A\N` rule yields `47,660` (`dec62a8`, May 2026), `47,984` (`f0bcc5f`, Aug 2026 NeurIPS camera-ready), and `47,979` (`441949d`/`4230bf2`, Dec 2026 NeurIPS poster release: `50,000` minus `949` empty `[]` and `1,072` `[-1]`-only rows). No released commit yields `48,114` (an unpinned pre-`f0bcc5f` arXiv v1 snapshot); `--no-strict-an` (`n = 47,979`) is the exact upstream code rule and closest match.
- **Model & prompt scope:** Evaluated `SigLIP 2 SO400M` (single prompt template) and `EVA-02-Large`, omitting `Gemma 4`, `Qwen3-VL`, `EfficientNet-L2`, and multi-template SigLIP 2 prompts.
- **Specimens:** Specimen photos are CC-licensed Wikimedia stand-ins paired with real validation predictions; Specimen 4 uses included row `ILSVRC2012_val_00033712.JPEG` (since `ILSVRC2012_val_00049598.JPEG` moved to empty `N` in commit `441949d`).
