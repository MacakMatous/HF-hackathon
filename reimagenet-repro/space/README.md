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

*Field-guide warm-up: single-label ambiguity in ImageNet (`n02123159` "tiger cat"), followed by interactive validation diagnostics and side-by-side subset tables.*

![What is a tiger cat? — Four-panel annotated field-guide contact sheet](./tiger-cat-cover.svg)

## Companion Artifacts & Public Links

- **Explainer Space (Static HTML, one screen):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer)
- **Reproduction Space (Gradio, this app):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro)
- **Per-Image Predictions Dataset (both subsets):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-predictions`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-predictions)
- **Scrubbed Agent Trace Dataset (`format:agent-traces`):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces)
- **GitHub Repository:** [`MacakMatous/HF-hackathon`](https://github.com/MacakMatous/HF-hackathon)

## Claim evaluated

From *Doomed to Re-Annotate, Forever: The ImageNet Story* ([arXiv:2608.13783](https://arxiv.org/abs/2608.13783), Table 1 p. 7 & NeurIPS 2026 camera-ready abstract): on the ImageNet-1k validation images with at least one valid class (`A \ N`, `48,114` images in arXiv v1 Table 1), switching from original single-label ImageNet-1k ground truth (`ImGT`) to multilabel ReImageNet annotations (`ReGT`) raises top-1 accuracy substantially more for zero-shot language-vision models (`SigLIP 2`: `85.82% -> 88.43%`, `+2.61 pp`) than for ImageNet-supervised classifiers (`EVA-02`: `91.33% -> 91.38%`, `+0.05 pp` in Table 1; `0.7–1.4 pp` supervised range in the camera-ready abstract). *(Secondary note: the NeurIPS 2026 project blog table reports `+3.56 pp` for SigLIP 2 and `+0.70 pp` for EVA-02.)*

## What ran on Modal

- **Entrypoint:** `bash harbor_task/run.sh` (from `reimagenet-repro/`)
- **Models:** `google/siglip2-so400m-patch14-384` (zero-shot, single prompt `"a photo of a {class}."` on the primary synset name) and `timm:eva02_large_patch14_448.mim_m38m_ft_in22k_in1k` (ImageNet-supervised).
- **Datasets:** `vrg-prague/ReImageNet@4230bf2b5f558681e4fd04078bbd5de5137d84f6` (`reannotation.jsonl`, `class_update_config.json`) and `ILSVRC/imagenet-1k` (validation split, `50,000` images).
- **Compute & Harness:** 4x Modal L40S GPUs (~8 min wall-clock) via `harbor_task/modal_runner.py`, recording paired McNemar 95% CIs across both `--no-strict-an` (`n = 47,979`, `neg1_excluded_n = 0`) and `--strict-an` (`n = 45,759`, `neg1_excluded_n = 2,220`), plus per-image predictions with `in_no_strict_an` and `in_strict_an` flags.

## Result (Side-by-Side Subset Comparison)

| Model (`ImGT -> ReGT`) | Paper Target (`arXiv:2608.13783v1` Table 1, `n = 48,114`) | Headline Upstream `A\N` (`--no-strict-an`, `n = 47,979`) | Strict `-1`-free (`--strict-an`, `n = 45,759`) | Earlier unstripped (`f0bcc5f`, `n = 48,484`) |
|---|---:|---:|---:|---:|
| `SigLIP 2 SO400M` | `85.82% -> 88.43%` (`+2.61 pp`; blog note `+3.56 pp`) | `73.81% -> 76.55%` (`+2.74 ± 0.263 pp`) | `74.16% -> 77.26%` (`+3.10 ± 0.261 pp`) | `73.64% -> 75.63%` (`+1.99 pp`) |
| `EVA-02-Large` | `91.33% -> 91.38%` (`+0.05 pp`; abstract `0.7–1.4 pp`; blog note `+0.70 pp`) | `91.39% -> 91.80%` (`+0.41 ± 0.274 pp`) | `91.63% -> 92.58%` (`+0.95 ± 0.272 pp`) | `91.25% -> 90.64%` (`-0.61 pp`) |

## Verdict: `partially reproduced` (submission form category: `verified`)

- **Tolerance & directional check:** Derived directly from the `tolerance` field in `results.json`. The directional claim is **verified** (`reward = 1` per `harbor_task/tests/test.sh`: `lang_delta >= 1.5` and `lang_delta > sup_delta + 1.5`, with `2.74 > 0.41 + 1.5` on `--no-strict-an` and `3.10 > 0.95 + 1.5` on `--strict-an`). These shifts are consistent with zero-shot language-vision models benefiting more when valid secondary objects and updated synset definitions stop being penalized.
- **Why partially reproduced (not a full numerical match):** On the headline upstream `A\N` subset (`n = 47,979`), `EVA-02` gains `+0.41 ± 0.274 pp`, which falls below the `0.7–1.4 pp` camera-ready supervised range (while exceeding Table 1's `+0.05 pp`). On **7 Dec 2026**, `vrg-prague/ReImageNet` updated its verification-pass annotations (**5,931 images modified** in commit `441949d`/`4230bf2`), changing `A\N` from `47,984` (`f0bcc5f`) to `47,979` (`45,759` strict).

## How to rerun

```bash
# 1. Full 50k 4x Modal L40S evaluation (~8 min; default --no-strict-an, also accepts --strict-an)
cd reimagenet-repro
bash harbor_task/run.sh

# 2. Fast 1x Modal L40S smoke pass on a small image limit
bash harbor_task/run.sh --limit 64

# 3. Run automated reward, number-parity, and UI smoke checks locally (< 2s)
bash harbor_task/tests/test.sh harbor_task/results.json harbor_task/reward.txt
python3 space/check_numbers.py
python3 space/smoke_test.py
```

## Scope & Limitations

- **Single SigLIP 2 prompt template:** Zero-shot `google/siglip2-so400m-patch14-384` uses a single prompt template (`"a photo of a {class}."`), accounting for its lower absolute top-1 baseline (`73.81%`) compared with the paper's multi-template `so400M/16-384` setup (`85.82%`) while matching the `ImGT -> ReGT` gain (`+2.74 pp` vs. `+2.61 pp`).
- **2 models only:** Evaluates `SigLIP 2 SO400M` and `EVA-02-Large`, omitting `GPT-5.4`, `Qwen3-VL-235B`, `Gemma-4-31B`, and `EfficientNet-L2`.
- **`48,114` subset not reachable on released commits:** On upstream branch `origin/neurips-analysis` (`eval_reimagenet/`), `A\N` strips `-1` (*"not sure"*) from `reannotated_labels` rather than excluding the image, dropping only `N` where `|valid_labels| == 0` (`[]` or `[-1]`). Across all three public Hugging Face revisions of `vrg-prague/ReImageNet`, that exact rule yields `47,660` (`dec62a8`, May 2026), `47,984` (`f0bcc5f`, Aug 2026 camera-ready), and `47,979` (`441949d`/`4230bf2`, Dec 2026 poster release: `50,000` minus `949` empty `[]` and `1,072` `[-1]`-only rows). No released commit yields `48,114`.
- **Dataset revision change (7 Dec 2026):** Commit `441949d` (7 Dec 2026) modified `5,931` validation rows relative to `f0bcc5f`. Earlier unstripped runs (`n = 48,484` on `f0bcc5f`, before `-1` stripping) gave `-0.61 pp` for EVA-02 (500 `[-1]`-only `N` rows could never match a `0..999` prediction).
- **Image licensing:** Specimen thumbnails are small CC-licensed Wikimedia stand-ins paired with real validation predictions (`ILSVRC2012_val_00027610`, `ILSVRC2012_val_00049993`, `ILSVRC2012_val_00033712`); official validation images are hosted at [ImageNet](https://www.image-net.org/).
