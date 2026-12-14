# ReImageNet (`arXiv:2608.13783`) — Modal Reproduction & Interactive Explainer

Independent GPU reproduction and interactive explainer for **Doomed to Re-Annotate, Forever: The ImageNet Story** ([arXiv:2608.13783](https://arxiv.org/abs/2608.13783)) by the Visual Recognition Group at CTU Prague, built for the **Hugging Face NeurIPS 2026 ML Intern Reproduction Hackathon** (`Neurips-2026-MLIntern-Repro`).

---

## Motivation & Hackathon Context

The goal of the Hugging Face NeurIPS 2026 Reproduction Hackathon is to take a recent research claim, reproduce it independently from scratch on real GPU compute with reproducible tooling, and communicate the core mechanism in an interactive, accessible artifact.

### Why this paper — *"The key changed, not the model"*

On a benchmark as ubiquitous as ImageNet-1k, small evaluation choices — how uncertain `-1` (*"not sure"*) boxes are filtered, or whether class names are lowercased to match SigLIP 2's Gemma text tokenizer — move top-1 numbers substantially. Beyond those evaluation nuances lies a deeper structural story:

- ImageNet-1k forces every image into a single label even when multiple valid objects appear in frame, and splits many fine-grained synsets narrowly (`digital watch` vs. `stopwatch`, `plow` vs. `tractor`).
- Out of `50,000` ImageNet-1k validation images, `2,021` belong to set `N` with zero valid ImageNet-1k classes (`949` empty `[]` rows and `1,072` `[-1]`-only rows).
- A single verification pass on **7 Dec 2026** (`vrg-prague/ReImageNet@4230bf2`) modified `5,931` rows.

Reading an aggregate accuracy delta table hides *how* that happens. The intuition behind the interactive explainer is to **freeze a model's prediction and toggle only the 2009 (`ImGT`) vs. 2026 (`ReGT`) grading key**. Across real validation examples — `plow/tractor` (`ILSVRC2012_val_00027610`), `digital watch/stopwatch` (`ILSVRC2012_val_00049993`), `plate/cucumber` (`ILSVRC2012_val_00035698`), and the reverse `Dungeness crab/rock crab` flip (`ILSVRC2012_val_00033712`) — the weights never change, yet `WRONG → CORRECT` and `CORRECT → WRONG` flips trade off directly. Zero-shot vision-language models (`SigLIP 2`) gain markedly more than ImageNet-supervised models (`EVA-02-Large`) once valid secondary objects and updated synset definitions stop being penalized.

---

## My Artifacts on Hugging Face

| Artifact | Type | Hugging Face Link | Local Path |
|---|---|---|---|
| **Interactive Explainer** (*The Key Changed, Not the Model*) | Static HTML Space | [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer) | [`reimagenet-explainer/`](reimagenet-explainer/) |
| **Reproduction & Diagnostics Lab** | Gradio Space (`5.16.0`) | [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro) | [`reimagenet-repro/space/`](reimagenet-repro/space/) |
| **Per-Image Predictions** (`47,979` rows, both `A\N` subsets) | HF Dataset (`JSONL`) | [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-predictions`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-predictions) | [`reimagenet-repro/harbor_task/per_image_predictions.jsonl`](reimagenet-repro/harbor_task/per_image_predictions.jsonl) |
| **Scrubbed Agent Trace Dataset** | HF Dataset (`format:agent-traces`) | [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces) | — |

---

## Upstream Research & External Datasets (Prague Vision Team)

This reproduction builds on the work of the **Visual Recognition Group ([VRG](https://vrg.fel.cvut.cz)), Czech Technical University in Prague** — **Illia Volkov, Nikita Kisel, Klára Janoušková, Jiří Matas, and Tetiana Mishkina**:

- **Paper:** [*Doomed to Re-Annotate, Forever: The ImageNet Story*](https://arxiv.org/abs/2608.13783) (`arXiv:2608.13783`) & [NeurIPS 2026 Poster](https://neurips.cc/virtual/2026/loc/paris/poster/139569)
- **Project Hub & NeurIPS Blog:** [Aiming for Perfect ImageNet-1K (VRG CTU)](https://klarajanouskova.github.io/ImageNet/) & [`klarajanouskova/ImageNet`](https://github.com/klarajanouskova/ImageNet)
- **ReImageNet Annotations Dataset (gated):** [`vrg-prague/ReImageNet`](https://huggingface.co/datasets/vrg-prague/ReImageNet) — evaluated at pinned revision `4230bf2b5f558681e4fd04078bbd5de5137d84f6` (`reannotation.jsonl`, `class_update_config.json`)
- **ImageNet-1k Validation Set (gated):** [`ILSVRC/imagenet-1k`](https://huggingface.co/datasets/ILSVRC/imagenet-1k) (`50,000` validation images; original benchmark at [image-net.org](https://www.image-net.org/))
- **Evaluated Checkpoints:**
  - Zero-shot vision-language: [`google/siglip2-so400m-patch14-384`](https://huggingface.co/google/siglip2-so400m-patch14-384)
  - ImageNet-supervised: `timm:eva02_large_patch14_448.mim_m38m_ft_in22k_in1k`

---

## Measured Results & Verdict

Evaluated on **4x Modal L40S GPUs** (~8.1 min wall-clock) against `vrg-prague/ReImageNet@4230bf2b5f558681e4fd04078bbd5de5137d84f6` and `ILSVRC/imagenet-1k` validation (`50,000` images), reporting paired McNemar 95% confidence intervals across both subset definitions:

| Model (`ImGT -> ReGT`) | Paper Target (`arXiv:2608.13783v1` Table 1, `n = 48,114`) | Headline Upstream `A\N` (`--no-strict-an`, `n = 47,979`) | Strict `-1`-Free (`--strict-an`, `n = 45,759`) |
|---|---:|---:|---:|
| `SigLIP 2 SO400M` (zero-shot, 80-prompt lowercased) | `85.82% -> 88.43%` (`+2.61 pp`) | `81.74% -> 84.63%` (`+2.89 ± 0.276 pp`) | `82.18% -> 85.41%` (`+3.23 ± 0.275 pp`) |
| `SigLIP 2 SO400M` (single-prompt lowercased ablation `"a photo of a {class}."`) | — | `79.91% -> 82.93%` (`+3.02 ± 0.274 pp`) | `80.36% -> 83.74%` (`+3.38 ± 0.273 pp`) |
| `EVA-02-Large` (supervised) | `91.33% -> 91.38%` (`+0.05 pp`; poster abstract `0.2–1.3 pp`) | `91.39% -> 91.80%` (`+0.41 ± 0.274 pp`) | `91.63% -> 92.58%` (`+0.95 ± 0.272 pp`) |

*(Secondary reference: the authors' official NeurIPS 2026 blog at [`klarajanouskova/ImageNet`](https://github.com/klarajanouskova/ImageNet) [`neurips-blog/index.html`] lists `0.7–1.4%` supervised, `+3.56 pp` for SigLIP 2, and `+0.70 pp` for EVA-02.)*

**Verdict: `partially reproduced`** *(hackathon submission verification check: `reward = 1`)*.
- **Directional gap verified:** `SigLIP 2 +2.89 pp` vs. `EVA-02 +0.41 pp` (gap `+2.48 pp > 1.5 pp` on `--no-strict-an`, and `+3.23 pp` vs. `+0.95 pp` on `--strict-an`), consistent with zero-shot language-vision models benefiting substantially more than ImageNet-supervised classifiers when valid secondary objects and updated synsets are credited.
- **Why `partially reproduced` instead of an exact numerical match:** Both `EVA-02 +0.41 pp` (inside `0.2–1.3 pp` from `arXiv:2608.13783v1` / the NeurIPS 2026 poster abstract) and `SigLIP 2 +2.89 pp` (within `±0.5 pp` of Table 1's `+2.61 pp`) match their targets; the sole discrepancy is the **7 Dec 2026** `vrg-prague/ReImageNet` verification-pass update (**5,931 images modified** in commit `441949d`/`4230bf2`), which yields `A\N` `n = 47,979` (`n = 45,759` strict) rather than `48,114`.

---

## Repository Layout

```text
.
├── LICENSE                                  # MIT License for repository code
├── README.md                                # Overview, HF artifacts, results, reproduction guide
├── reimagenet-explainer/                    # Static HTML Space ("The Key Changed, Not the Model")
│   ├── index.html                           # Self-contained interactive single-screen explainer
│   ├── assets/                              # CC-licensed Wikimedia stand-in thumbnails (.webp)
│   └── README.md                            # Space card + author reflection
└── reimagenet-repro/                        # Modal reproduction harness & Gradio Space
    ├── AGENTS.md                            # Environment & verification guide
    ├── harbor_task/                         # Modal-based evaluation & verification harness
    │   ├── modal_runner.py                  # 4x L40S GPU evaluator (SigLIP 2 + EVA-02-Large)
    │   ├── run.sh                           # CLI entrypoint (full 50k or --limit 64 smoke)
    │   ├── results.json                     # Verified 50k summary metrics & sample records
    │   ├── smoke_result.json                # 64-image smoke pass output
    │   ├── per_image_predictions.jsonl      # 47,979 per-image rows with subset flags (12 MB)
    │   ├── PER_IMAGE_PREDICTIONS_README.md  # Column schema & subset definitions
    │   ├── reward.txt                       # Automated verification output (1)
    │   ├── logs/                            # Modal run logs (full, smoke, gated-401 repro)
    │   ├── environment/                     # Dockerfile, eval_reimagenet.py, requirements.txt
    │   └── tests/test.sh                    # Numerical & directional claim verifier
    └── space/                               # Gradio Reproduction & Diagnostics Space
        ├── app.py & app_embed.py            # Gradio UI + embedded explainer wrapper
        ├── illustrations.py & assets/       # Custom SVG plates & CC-licensed thumbnails
        ├── check_numbers.py & smoke_test.py # Parity, subset conservation, and UI smoke checks
        ├── results.json                     # Synced copy of harbor_task/results.json
        ├── DESIGN.md                        # Visual design tokens & layout spec
        └── harbor_task/                     # Standalone Space copy (omits 12 MB JSONL)
```

---

## Reproducing & Verifying

### 1. Modal GPU Reproduction (`50,000` Images or Smoke Pass)

Requires a Modal account and a Modal secret named `hf-secret` containing an `HF_TOKEN` with approved gated read access to both `vrg-prague/ReImageNet` and `ILSVRC/imagenet-1k`:

```bash
modal secret create hf-secret HF_TOKEN=<your_huggingface_read_token>

cd reimagenet-repro

# Full 50,000-image 4x Modal L40S reproduction (~8.1 min; default --no-strict-an, also supports --strict-an)
bash harbor_task/run.sh

# Fast 1x Modal L40S smoke check on 64 images
bash harbor_task/run.sh --limit 64
```

*(Note: `harbor_task/` is a Modal-based reproduction and verification script harness rather than a standalone Harbor container task.)*

### 2. Local Verification & Apps (`< 2s`, No GPU Required)

From `reimagenet-repro/` with Python dependencies from `space/requirements.txt` installed:

```bash
cd reimagenet-repro

# Verify results.json against directional & tolerance rules (writes reward=1)
bash harbor_task/tests/test.sh harbor_task/results.json harbor_task/reward.txt

# Verify JSON/JSONL row counts, subset conservation, McNemar CIs, and Space parity
python3 space/check_numbers.py

# Verify UI specimens, assets, and accessibility checks
python3 space/smoke_test.py

# Launch the Gradio Reproduction Space locally
python3 space/app.py
```

To inspect the standalone static explainer locally, open [`reimagenet-explainer/index.html`](reimagenet-explainer/index.html) in a browser or serve `reimagenet-explainer/` via `python3 -m http.server`.

---

## Scope, Limitations & Image Licensing

- **SigLIP 2 prompting & lowercasing:** Zero-shot `google/siglip2-so400m-patch14-384` uses lowercased primary synset names (matching SigLIP 2's lowercased Gemma text tokenizer) averaged over 80 OpenAI CLIP ImageNet templates (`81.74% -> 84.63%`, `+2.89 pp`), alongside a logged lowercased single-prompt ablation (`79.91% -> 82.93%`, `+3.02 pp`). The remaining baseline difference vs. Table 1's `85.82%` (`so400m/16-384`) reflects patch size (`patch14-384`) and prompt formatting.
- **Two models only:** Evaluates `SigLIP 2 SO400M` and `EVA-02-Large`, omitting closed/235B MLLMs (`GPT-5.4`, `Qwen3-VL-235B`, `Gemma-4-31B`) and `EfficientNet-L2`.
- **`48,114` subset not reachable on Dec 2026 release:** On the released Dec 2026 revision (`4230bf2`), upstream `eval_reimagenet`'s `A\N` rule strips `-1` from `reannotated_labels` and drops only `N` where `|valid_labels| == 0`, yielding **`47,979`** images (`50,000` minus `949` empty `[]` and `1,072` `[-1]`-only rows), not `48,114`.
- **Image licensing:** Zero raw [ImageNet](https://www.image-net.org/) JPEGs are rehosted in this repository; official validation images live at [`ILSVRC/imagenet-1k`](https://huggingface.co/datasets/ILSVRC/imagenet-1k). Interactive examples pair real validation predictions with small CC-licensed stand-ins: `plow_tractor.webp` (Wikimedia Commons, `CC BY-SA 4.0`), `digital_watch.webp` (Wikimedia Commons, `CC BY-SA 4.0`), `rock_crab.webp` (Wikimedia Commons, `CC BY-SA 2.0`), and an author-drawn inline SVG plate (`CC BY 4.0`) for `ILSVRC2012_val_00035698.JPEG`.

---

## Citation & License

If referencing the underlying ReImageNet benchmark and paper, please cite the CTU Prague authors:

```bibtex
@article{volkov2026imagenet,
  author  = {Volkov, Illia and Kisel, Nikita
             and Janouskova, Klara and Matas, Jiri
             and Mishkina, Tetiana},
  journal = {arXiv preprint},
  title   = {Doomed to Re-Annotate, Forever: The ImageNet Story},
  year    = {2026}
}
```

- **Code:** Licensed under the [MIT License](LICENSE).
- **Predictions dataset & documentation:** `CC BY 4.0`.
- **External datasets, model weights, and Wikimedia stand-in images:** Remain governed by their respective upstream terms and licenses.
