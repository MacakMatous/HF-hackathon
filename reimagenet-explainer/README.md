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

The first unstripped run (`f0bcc5f`, `n = 48,484`) is what pulled me in. It made EVA-02-Large look like it dropped `-0.61 pp` after the label revision, which felt backwards. A cleaner answer key should not punish a strong ImageNet-supervised model, and it certainly should not reward a zero-shot model like SigLIP 2 by `+1.99 pp` while EVA-02-Large barely moved. That contradiction sent me into the `-1` labels and the dataset update (`4230bf2`). Once I re-ran both models on the release (`vrg-prague/ReImageNet@4230bf2`) under the upstream `eval_reimagenet` `A\N` rule (`--no-strict-an`, `n = 47,979`) and a strict `-1`-free filter (`--strict-an`, `n = 45,759`), the story changed: EVA-02-Large flipped positive at `+0.41 pp` and `+0.95 pp` strict, while SigLIP 2 gained much more at `+2.74 pp` and `+3.10 pp` strict.

That flip convinced me the interesting object was not the model ranking. It was the grading key.

The intuition took longer. A table of accuracy deltas did not click for me at first. The numbers were correct, but they hid the mechanism. What made the trade-off obvious was freezing one prediction and toggling only the 2009 versus 2026 answer key. Take a tractor prediction in a scene that also contains a plow, a plate prediction beside a cucumber, or a digital watch prediction against a narrow synset that separates digital watches from stopwatches. With the prediction held fixed, the only thing that changes is what the key accepts. `Wrong → Correct` and `Correct → Wrong` stop being abstract aggregates and become visible edits to individual rows. The reverse case makes the same point from the other direction: on `ILSVRC2012_val_00033712`, the Dungeness crab prediction becomes a rock crab under the revised key, and EVA-02-Large flips `CORRECT → WRONG`.

The ImageNet-1k benchmark forces every image into a single label, its synsets are often narrow, `2,021` `N` photos are effectively unclassifiable, and a single dataset revision changed `5,931` rows. Those are not small annotation details. They are properties of the measuring instrument. That is why I wanted the explainer to separate model weights from the grading key so clearly. The weights never move. The key does. `Wrong → Correct` and `Correct → Wrong` flips trade off across images, a pattern consistent with zero-shot vision-language models benefiting more when valid secondary objects and updated synsets are credited. The benchmark-skepticism angle and the debugging angle meet there: the delta table tells you who moved, but the key-flip view tells you why the movement was possible.

## What this Space shows

- **Interactive Key-Flip (One Screen):** Guess (or click Reveal) to unlock a model's frozen top-1 prediction, then flip only the grading key between 2009 single-label ImageNet (`ImGT`) and 2026 multi-label ReImageNet (`ReGT`) across four validation specimens (`ILSVRC2012_val_00027610`, `ILSVRC2012_val_00049993`, `ILSVRC2012_val_00035698`, and `ILSVRC2012_val_00033712`), covering both `WRONG → CORRECT` and `CORRECT → WRONG` flips.
- **Measured Modal Rerun (`vrg-prague/ReImageNet@4230bf2`, 4x L40S, 7.8 min):**
  - **Headline subset (`n = 47,979`, upstream `A\N`):** Zero-shot `SigLIP 2 SO400M` rises `73.81% → 76.55%` (**`+2.74 ± 0.263 pp`**), while ImageNet-supervised `EVA-02-Large` moves `91.39% → 91.80%` (**`+0.41 ± 0.274 pp`**).
  - **Strict `-1`-free subset (`n = 45,759`, zero uncertain `-1` boxes):** `SigLIP 2 SO400M` rises `74.16% → 77.26%` (**`+3.10 ± 0.261 pp`**), and `EVA-02-Large` moves `91.63% → 92.58%` (**`+0.95 ± 0.272 pp`**).
  - **Paper target (`arXiv:2608.13783v1`, Table 1, `n = 48,114`):** `SigLIP 2` `+2.61 pp`, `EVA-02` `91.33% → 91.38%` (`+0.05 pp`; `0.7–1.4 pp` supervised range in the camera-ready abstract; secondary project blog table notes `+3.56 pp` / `+0.70 pp`).
  - **Verdict (`partially reproduced`):** Consistent with broader language-vision pretraining aligning more often with newly credited secondary objects, `SigLIP 2` gains `+2.33 pp` more than `EVA-02`. We report **partially reproduced** rather than a full numerical match: `EVA-02 +0.41 pp` sits below the `0.7–1.4 pp` supervised tolerance range following the **7 Dec 2026** dataset update (**5,931** images modified).

## Scope & Limitations

- **Single SigLIP 2 prompt template:** Zero-shot `SigLIP 2 SO400M` uses a single prompt template (`"a photo of a {class}."`), yielding a lower absolute baseline than the paper's multi-template `/16-384` setup while matching the `ImGT → ReGT` gain (`+2.74 pp` vs. `+2.61 pp`).
- **2 models only:** Evaluates `SigLIP 2 SO400M` and `EVA-02-Large` (omitting `GPT-5.4`, `Qwen3-VL`, `Gemma 4`, and `EfficientNet-L2`).
- **`48,114` subset not reachable:** No released `vrg-prague/ReImageNet` revision yields `48,114` images (`47,660` in May 2026, `47,984` in Aug 2026, `47,979` in Dec 2026).
- **Image licensing:** Zero raw ImageNet JPEGs are hosted; official validation images live at [ImageNet](https://www.image-net.org/). Stand-in assets: `assets/plow_tractor.webp` (Wikimedia Commons, `CC BY-SA 4.0`), `assets/digital_watch.webp` (Wikimedia Commons, `CC BY-SA 4.0`), Specimen 3 inline SVG (author-drawn illustration stand-in, `CC BY 4.0`, paired with real validation row `ILSVRC2012_val_00035698.JPEG`), and `assets/rock_crab.webp` (Wikimedia Commons, `CC BY-SA 2.0`).

## Rerun Entrypoint & Companion Artifacts

- **Entrypoint:** `bash harbor_task/run.sh` (from `reimagenet-repro/`)
- **Explainer Space:** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer)
- **Reproduction Space (Gradio tables & diagnostics):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro)
- **Per-Image Predictions Dataset (both subsets):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-predictions`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-predictions)
- **Scrubbed Agent Trace Dataset:** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces)
- **GitHub Repository:** [`MacakMatous/HF-hackathon`](https://github.com/MacakMatous/HF-hackathon)
