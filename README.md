# ReImageNet (`arXiv:2608.13783`) — Modal Reproduction & Interactive Explainer

Submission for the Hugging Face NeurIPS 2026 Reproduction Hackathon (`Neurips-2026-MLIntern-Repro`), covering **Doomed to Re-Annotate, Forever: The ImageNet Story** ([arXiv:2608.13783](https://arxiv.org/abs/2608.13783)).

## Public Artifacts & Links

- **Explainer Space (Static HTML, one screen):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer) (`reimagenet-explainer/`)
- **Reproduction Space (Gradio):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro) (`reimagenet-repro/space/`)
- **Per-Image Predictions Dataset (both subsets):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-predictions`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-predictions) (`reimagenet-repro/harbor_task/per_image_predictions.jsonl`)
- **Scrubbed Agent Trace Dataset (`format:agent-traces`):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces)
- **GitHub Repository:** [`MacakMatous/HF-hackathon`](https://github.com/MacakMatous/HF-hackathon)

## Measured Results & Verdict

Evaluated on **4x Modal L40S GPUs** (~8 min wall-clock) against `vrg-prague/ReImageNet@4230bf2b5f558681e4fd04078bbd5de5137d84f6` and `ILSVRC/imagenet-1k` validation (`50,000` images):

| Model (`ImGT -> ReGT`) | Paper Target (`arXiv:2608.13783v1` Table 1, `n = 48,114`) | Headline Upstream `A\N` (`--no-strict-an`, `n = 47,979`) | Strict `-1`-Free (`--strict-an`, `n = 45,759`) |
|---|---:|---:|---:|
| `SigLIP 2 SO400M` (zero-shot, 80-prompt lowercased) | `85.82% -> 88.43%` (`+2.61 pp`) | `81.74% -> 84.63%` (`+2.89 ± 0.276 pp`) | `82.18% -> 85.41%` (`+3.23 ± 0.275 pp`) |
| `EVA-02-Large` (supervised) | `91.33% -> 91.38%` (`+0.05 pp`; poster abstract `0.2–1.3 pp`) | `91.39% -> 91.80%` (`+0.41 ± 0.274 pp`) | `91.63% -> 92.58%` (`+0.95 ± 0.272 pp`) |

*(Lowercased single-prompt SigLIP 2 ablation `"a photo of a {class}."`: `79.91% -> 82.93%`, `+3.02 ± 0.274 pp` on `A\N`; `80.36% -> 83.74%`, `+3.38 ± 0.273 pp` strict. Secondary reference: the authors' official NeurIPS 2026 project blog at [`klarajanouskova/ImageNet`](https://github.com/klarajanouskova/ImageNet) [`neurips-blog/index.html`] lists `0.7–1.4%` supervised, `+3.56 pp` for SigLIP 2, and `+0.70 pp` for EVA-02.)*

**Verdict: `partially reproduced`.**
- The directional gap passes the falsification criterion (`SigLIP 2 +2.89 pp` vs. `EVA-02 +0.41 pp`, gap `+2.48 pp > 1.5 pp`), consistent with zero-shot language-vision models benefiting substantially more than ImageNet-supervised classifiers when valid secondary objects and updated synsets are credited.
- Both `EVA-02 +0.41 pp` (inside `0.2–1.3 pp` from `arXiv:2608.13783v1` / the [NeurIPS 2026 poster abstract](https://neurips.cc/virtual/2026/loc/paris/poster/139569)) and `SigLIP 2 +2.89 pp` (within `±0.5 pp` of Table 1's `+2.61 pp`) match their targets; we report **`partially reproduced`** because the **7 Dec 2026** `vrg-prague/ReImageNet` verification-pass update (**5,931 images modified** in commit `441949d`/`4230bf2`) yields `A\N` `n = 47,979` (`n = 45,759` strict) rather than `48,114`.

## Reproduction Entrypoint (Modal-Based Harness)

From `reimagenet-repro/` (`harbor_task/` is a Modal-based reproduction and verification script harness rather than a standalone Harbor container task):

```bash
# Full 50,000-image 4x Modal L40S reproduction (default --no-strict-an; also supports --strict-an)
bash harbor_task/run.sh

# Fast 1x Modal L40S smoke check on a small image limit
bash harbor_task/run.sh --limit 64
```

Requires a Modal account and a Modal secret named `hf-secret` containing `HF_TOKEN` with gated read access to `vrg-prague/ReImageNet` and `ILSVRC/imagenet-1k`.

## Scope & Limitations

- **SigLIP 2 prompting & lowercasing:** Zero-shot `google/siglip2-so400m-patch14-384` uses lowercased primary synset names (matching SigLIP 2's lowercased Gemma text tokenizer) averaged over 80 OpenAI CLIP ImageNet templates (`81.74% -> 84.63%`, `+2.89 pp`), plus a logged lowercased single-prompt ablation (`79.91% -> 82.93%`, `+3.02 pp`). Remaining baseline difference vs. Table 1's `85.82%` (`so400m/16-384`) reflects patch size (`patch14-384`) and prompt formatting.
- **Two models only:** Evaluates `SigLIP 2 SO400M` and `EVA-02-Large`, omitting closed/235B MLLMs (`GPT-5.4`, `Qwen3-VL-235B`, `Gemma-4-31B`) and `EfficientNet-L2`.
- **`48,114` subset not reachable on Dec 2026 release:** On the released Dec 2026 revision (`4230bf2`), the upstream `A\N` rule yields `47,979` images (`50,000` minus `949` empty `[]` and `1,072` `[-1]`-only rows), not `48,114`.
- **Image licensing:** Interactive specimens use small CC-licensed Wikimedia stand-in thumbnails paired with real validation predictions rather than rehosting raw [ImageNet](https://www.image-net.org/) JPEGs.
