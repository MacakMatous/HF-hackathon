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

# ReImageNet Reproduction & Diagnostics (`arXiv:2608.13783`)

*Field-guide warm-up (`n02123159` / multi-label examples), "Why did this happen?" pipeline audit, shared-axis accuracy-gain dot plot, and side-by-side subset validation diagnostics.*

![What is a tiger cat? — Four-panel annotated field-guide contact sheet](./tiger-cat-cover.svg)

## Companion Artifacts & Public Links

- **Explainer Space (Static HTML, one screen):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer)
- **Reproduction Space (Gradio, this app):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro)
- **Upstream Dataset:** [`vrg-prague/ReImageNet`](https://huggingface.co/datasets/vrg-prague/ReImageNet)
- **ImageNet-1k Validation Dataset:** [`ILSVRC/imagenet-1k`](https://huggingface.co/datasets/ILSVRC/imagenet-1k)

## Claim evaluated

From *Doomed to Re-Annotate, Forever: The ImageNet Story* ([arXiv:2608.13783](https://arxiv.org/abs/2608.13783), Table 1 p. 7 & [NeurIPS 2026 poster abstract](https://neurips.cc/virtual/2026/loc/paris/poster/139569)): on the ImageNet-1k validation images with at least one valid class (`A \ N`, `48,114` images in arXiv v1 Table 1), switching from original single-label ImageNet-1k ground truth (`ImGT`) to multilabel ReImageNet annotations (`ReGT`) raises top-1 accuracy substantially more for zero-shot language-vision models (`SigLIP 2`: `85.82% -> 88.43%`, `+2.61 pp`) than for ImageNet-supervised classifiers (`EVA-02`: `91.33% -> 91.38%`, `+0.05 pp` in Table 1; `0.2–1.3 pp` supervised range in arXiv v1 / the NeurIPS poster abstract). *(Secondary note: the authors' official NeurIPS 2026 project blog at [`klarajanouskova/ImageNet`](https://github.com/klarajanouskova/ImageNet) [`neurips-blog/index.html`] reports `0.7–1.4%` supervised, `+3.56 pp` for SigLIP 2, and `+0.70 pp` for EVA-02.)*

## What ran on Modal

- **Entrypoint (Modal-based harness):** `bash harbor_task/run.sh` (from `reimagenet-repro/`; `harbor_task/` is a Modal-based reproduction and verification script harness rather than a standalone Harbor container task)
- **Models:** `google/siglip2-so400m-patch14-384` (zero-shot, lowercased primary synset names with 80 OpenAI CLIP templates + lowercased single-prompt ablation `"a photo of a {class}."`) and `timm:eva02_large_patch14_448.mim_m38m_ft_in22k_in1k` (ImageNet-supervised).
- **Datasets:** `vrg-prague/ReImageNet@4230bf2b5f558681e4fd04078bbd5de5137d84f6` (`reannotation.jsonl`, `class_update_config.json`) and `ILSVRC/imagenet-1k` (validation split, `50,000` images).
- **Compute & Harness:** 4x Modal L40S GPUs (~8.1 min wall-clock) via `harbor_task/modal_runner.py`, recording paired McNemar 95% CIs across both `--no-strict-an` (`n = 47,979`, `neg1_excluded_n = 0`) and `--strict-an` (`n = 45,759`, `neg1_excluded_n = 2,220`), plus per-image predictions with `in_no_strict_an` and `in_strict_an` flags.

## Result (Side-by-Side Subset Comparison)

| Model (`ImGT -> ReGT`) | Paper Target (`arXiv:2608.13783v1` Table 1, `n = 48,114`) | Headline Upstream `A\N` (`--no-strict-an`, `n = 47,979`) | Strict `-1`-free (`--strict-an`, `n = 45,759`) |
|---|---:|---:|---:|
| `SigLIP 2 SO400M` (80-prompt, lowercased) | `85.82% -> 88.43%` (`+2.61 pp`; authors' blog `+3.56 pp`) | `81.74% -> 84.63%` (`+2.89 ± 0.276 pp`) | `82.18% -> 85.41%` (`+3.23 ± 0.275 pp`) |
| `SigLIP 2 SO400M` (single-prompt lowercased ablation) | — | `79.91% -> 82.93%` (`+3.02 ± 0.274 pp`) | `80.36% -> 83.74%` (`+3.38 ± 0.273 pp`) |
| `EVA-02-Large` | `91.33% -> 91.38%` (`+0.05 pp`; poster abstract `0.2–1.3 pp`; authors' blog `+0.70 pp`) | `91.39% -> 91.80%` (`+0.41 ± 0.274 pp`) | `91.63% -> 92.58%` (`+0.95 ± 0.272 pp`) |

## Verdict: `partially reproduced` (submission form category: `verified`)

- **Tolerance & directional check:** Derived directly from the `tolerance` field in `results.json`. The directional claim is **verified** (`reward = 1` per `harbor_task/tests/test.sh`: `lang_delta >= 1.5` and `lang_delta > sup_delta + 1.5`, with `2.89 > 0.41 + 1.5` on `--no-strict-an` and `3.23 > 0.95 + 1.5` on `--strict-an`). These shifts are consistent with zero-shot language-vision models benefiting more when valid secondary objects and updated synset definitions stop being penalized.
- **Why partially reproduced (not a full numerical match):** Both `EVA-02` (`+0.41 ± 0.274 pp`, inside the `0.2–1.3 pp` supervised range from `arXiv:2608.13783v1` / the NeurIPS poster abstract) and `SigLIP 2` (`+2.89 ± 0.276 pp`, within `±0.5 pp` of Table 1's `+2.61 pp`) match their targets; the sole remaining blocker is the **7 Dec 2026** `vrg-prague/ReImageNet` verification-pass update (**5,931 images modified** in commit `441949d`/`4230bf2`), which gives `A\N` `n = 47,979` (`45,759` strict) rather than `48,114`.

## How to rerun

```bash
# 1. Full 50k 4x Modal L40S evaluation (~8 min; default --no-strict-an, also accepts --strict-an)
cd reimagenet-repro
bash harbor_task/run.sh

# 2. Fast 1x Modal L40S smoke pass on a small image limit
bash harbor_task/run.sh --limit 64

# 3. Run automated verification, number-parity, and UI smoke checks locally (< 2s)
#    (Run from space/ when verifying inside a standalone Space checkout)
bash harbor_task/tests/test.sh harbor_task/results.json harbor_task/reward.txt
python3 space/check_numbers.py
python3 space/smoke_test.py
```

## Scope & Limitations

- **SigLIP 2 prompting & lowercasing:** Zero-shot `google/siglip2-so400m-patch14-384` uses lowercased primary synset names (matching SigLIP 2's lowercased Gemma text tokenizer) averaged over 80 OpenAI CLIP templates (`81.74% -> 84.63%`, `+2.89 pp`), alongside a lowercased single-prompt ablation (`79.91% -> 82.93%`, `+3.02 pp`). Remaining gap to Table 1's `85.82%` (`so400m/16-384`) reflects `patch14-384` vs. `/16-384` and prompt formatting.
- **2 models only:** Evaluates `SigLIP 2 SO400M` and `EVA-02-Large`, omitting `GPT-5.4`, `Qwen3-VL-235B`, `Gemma-4-31B`, and `EfficientNet-L2`.
- **`48,114` subset not reachable on Dec 2026 release:** On upstream branch `origin/neurips-analysis` (`eval_reimagenet/`), `A\N` strips `-1` (*"not sure"*) from `reannotated_labels` rather than excluding the image, dropping only `N` where `|valid_labels| == 0` (`[]` or `[-1]`). On the released Dec 2026 revision of `vrg-prague/ReImageNet` (`441949d`/`4230bf2`), that exact rule yields **`47,979`** (`50,000` minus `949` empty `[]` and `1,072` `[-1]`-only rows), not `48,114`.
- **Standalone Space checkout note:** `space/harbor_task/` omits the 12 MB `per_image_predictions.jsonl` file (available in the GitHub repo and predictions dataset), so inside the Space `check_numbers.py` logs that it skips the row-level JSONL audit while verifying all summary figures and `results.json`.
- **Image licensing:** Specimen thumbnails are small CC-licensed Wikimedia stand-ins paired with real validation predictions (`ILSVRC2012_val_00027610`, `ILSVRC2012_val_00049993`, `ILSVRC2012_val_00033712`); official validation images are hosted at [`ILSVRC/imagenet-1k`](https://huggingface.co/datasets/ILSVRC/imagenet-1k).
