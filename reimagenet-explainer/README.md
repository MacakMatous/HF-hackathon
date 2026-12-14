---
title: The Key Changed, Not the Model — ReImageNet Explainer
emoji: 🔑
colorFrom: red
colorTo: yellow
sdk: static
pinned: false
---

# The Key Changed, Not the Model (`arXiv:2608.13783`)

An interactive single-screen explainer for **Doomed to Re-Annotate, Forever: The ImageNet Story** ([arXiv:2608.13783](https://arxiv.org/abs/2608.13783)).

## Why I chose this concept and what confused me

Looking closely at the subset filter and text prompting on `vrg-prague/ReImageNet@4230bf2` is what pulled me in. On a benchmark like ImageNet, small evaluation details—how uncertain `-1` annotations are filtered, and whether class names are lowercased for SigLIP 2's case-sensitive Gemma text tokenizer—move the numbers dramatically. Re-running both models on the December 2026 release (`vrg-prague/ReImageNet@4230bf2`) with lowercased 80-template OpenAI CLIP prompts for SigLIP 2 under the upstream `eval_reimagenet` `A\N` rule (`--no-strict-an`, `n = 47,979`) and a strict `-1`-free filter (`--strict-an`, `n = 45,759`), EVA-02-Large gains `+0.41 pp` (`+0.95 pp` strict), while SigLIP 2 gains `+2.89 pp` (`+3.23 pp` strict).

That flip convinced me the interesting object was not the model ranking. It was the grading key.

The intuition took longer. A table of accuracy deltas did not click for me at first. The numbers were correct, but they hid the mechanism. What made the trade-off obvious was freezing one prediction and toggling only the 2009 versus 2026 answer key. Take a tractor prediction in a scene that also contains a plow, a plate prediction beside a cucumber, or a digital watch prediction against a narrow synset that separates digital watches from stopwatches. With the prediction held fixed, the only thing that changes is what the key accepts. `Wrong → Correct` and `Correct → Wrong` stop being abstract aggregates and become visible edits to individual rows. The reverse case makes the same point from the other direction: on `ILSVRC2012_val_00033712`, the Dungeness crab prediction becomes a rock crab under the revised key, and EVA-02-Large flips `CORRECT → WRONG`.

The ImageNet-1k benchmark forces every image into a single label, its synsets are often narrow, `2,021` `N` photos are effectively unclassifiable, and a single dataset revision changed `5,931` rows. Those are not small annotation details. They are properties of the measuring instrument. That is why I wanted the explainer to separate model weights from the grading key so clearly. The weights never move. The key does. `Wrong → Correct` and `Correct → Wrong` flips trade off across images, a pattern consistent with zero-shot vision-language models benefiting more when valid secondary objects and updated synsets are credited. The benchmark-skepticism angle and the debugging angle meet there: the delta table tells you who moved, but the key-flip view tells you why the movement was possible.

## What this Space shows

- **Interactive Key-Flip (One Screen):** Guess (or click Reveal) to unlock a model's frozen top-1 prediction, then flip only the grading key between 2009 single-label ImageNet (`ImGT`) and 2026 multi-label ReImageNet (`ReGT`) across four validation examples (`ILSVRC2012_val_00027610`, `ILSVRC2012_val_00049993`, `ILSVRC2012_val_00035698`, and `ILSVRC2012_val_00033712`), covering both `WRONG → CORRECT` and `CORRECT → WRONG` flips.
- **Measured Modal Rerun (`vrg-prague/ReImageNet@4230bf2`, 4x L40S, 8.1 min):**
  - **Headline subset (`n = 47,979`, upstream `A\N`):** Zero-shot `SigLIP 2 SO400M` (80-prompt, lowercased) rises `81.74% → 84.63%` (**`+2.89 ± 0.276 pp`**; lowercased single-prompt ablation: `79.91% → 82.93%`, `+3.02 ± 0.274 pp`), while ImageNet-supervised `EVA-02-Large` moves `91.39% → 91.80%` (**`+0.41 ± 0.274 pp`**).
  - **Strict `-1`-free subset (`n = 45,759`, zero uncertain `-1` boxes):** `SigLIP 2 SO400M` rises `82.18% → 85.41%` (**`+3.23 ± 0.275 pp`**; single-prompt lowercased ablation: `80.36% → 83.74%`, `+3.38 ± 0.273 pp`), and `EVA-02-Large` moves `91.63% → 92.58%` (**`+0.95 ± 0.272 pp`**).
  - **Paper target (`arXiv:2608.13783v1`, Table 1, `n = 48,114` & [NeurIPS 2026 poster abstract](https://neurips.cc/virtual/2026/loc/paris/poster/139569)):** `SigLIP 2` `85.82% → 88.43%` (`+2.61 pp`), `EVA-02` `91.33% → 91.38%` (`+0.05 pp`; `0.2–1.3 pp` supervised range in `arXiv:2608.13783v1` / NeurIPS poster abstract; authors' official NeurIPS blog at [`klarajanouskova/ImageNet`](https://github.com/klarajanouskova/ImageNet) [`neurips-blog/index.html`] notes `0.7–1.4 pp` supervised, `+3.56 pp` SigLIP 2, `+0.70 pp` EVA-02).
  - **Verdict (`partially reproduced`):** Consistent with broader language-vision pretraining aligning more often with newly credited secondary objects, `SigLIP 2` gains `+2.48 pp` more than `EVA-02`. Both EVA-02 (`+0.41 pp` vs. `0.2–1.3 pp`) and SigLIP 2 (`+2.89 pp` vs. `+2.61 ± 0.5 pp`) fall inside their target ranges; we report **partially reproduced** solely because the **7 Dec 2026** dataset update (**5,931** images modified) yields `n = 47,979` rather than `48,114`.

## Scope & Limitations

- **SigLIP 2 prompting & lowercasing:** Zero-shot `SigLIP 2 SO400M` uses lowercased primary synset names (matching its Gemma tokenizer's lowercased training text) across 80 OpenAI CLIP templates (`81.74% → 84.63%`, `+2.89 pp`), with a logged lowercased single-prompt ablation (`79.91% → 82.93%`, `+3.02 pp`). Remaining gap to Table 1's `85.82%` reflects `patch14-384` vs. `so400m/16-384` and prompt-formatting differences.
- **2 models only:** Evaluates `SigLIP 2 SO400M` and `EVA-02-Large` (omitting `GPT-5.4`, `Qwen3-VL`, `Gemma 4`, and `EfficientNet-L2`).
- **`48,114` subset not reachable:** On the released Dec 2026 `vrg-prague/ReImageNet` revision (`4230bf2`), upstream `A\N` yields `47,979` images (`50,000` minus `949` empty `[]` and `1,072` `[-1]`-only rows), not `48,114`.
- **Image licensing:** Zero raw ImageNet JPEGs are hosted; official validation images live at [`ILSVRC/imagenet-1k`](https://huggingface.co/datasets/ILSVRC/imagenet-1k). Stand-in assets: `assets/plow_tractor.webp` (Wikimedia Commons, `CC BY-SA 4.0`), `assets/digital_watch.webp` (Wikimedia Commons, `CC BY-SA 4.0`), Example 3 inline SVG (author-drawn illustration stand-in, `CC BY 4.0`, paired with real validation row `ILSVRC2012_val_00035698.JPEG`), and `assets/rock_crab.webp` (Wikimedia Commons, `CC BY-SA 2.0`).

## Rerun Entrypoint & Companion Artifacts

- **Entrypoint (Modal-based harness):** `bash harbor_task/run.sh` (from `reimagenet-repro/`)
- **Explainer Space:** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer)
- **Reproduction Space (Gradio tables & diagnostics):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro)
- **Per-Image Predictions Dataset (both subsets):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-predictions`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-predictions)
- **Scrubbed Agent Trace Dataset:** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces)
- **GitHub Repository:** [`MacakMatous/HF-hackathon`](https://github.com/MacakMatous/HF-hackathon)
