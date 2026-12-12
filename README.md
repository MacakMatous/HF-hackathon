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
| `SigLIP 2 SO400M` (zero-shot) | `85.82% -> 88.43%` (`+2.61 pp`) | `73.81% -> 76.55%` (`+2.74 ± 0.263 pp`) | `74.16% -> 77.26%` (`+3.10 ± 0.261 pp`) |
| `EVA-02-Large` (supervised) | `91.33% -> 91.38%` (`+0.05 pp`; camera-ready abstract `0.7–1.4 pp`) | `91.39% -> 91.80%` (`+0.41 ± 0.274 pp`) | `91.63% -> 92.58%` (`+0.95 ± 0.272 pp`) |

*(Secondary reference: the NeurIPS 2026 project blog table lists `+3.56 pp` for SigLIP 2 and `+0.70 pp` for EVA-02.)*

**Verdict: `partially reproduced`.**
- The directional gap passes the falsification criterion (`SigLIP 2 +2.74 pp` vs. `EVA-02 +0.41 pp`, gap `+2.33 pp > 1.5 pp`), consistent with zero-shot language-vision models benefiting substantially more than ImageNet-supervised classifiers when valid secondary objects and updated synsets are credited.
- We report **`partially reproduced`** rather than a full numerical match: `EVA-02 +0.41 pp` on the headline upstream `A\N` subset sits below the `0.7–1.4 pp` camera-ready supervised range (and above Table 1's `+0.05 pp`), following the **7 Dec 2026** `vrg-prague/ReImageNet` verification-pass update (**5,931 images modified** in commit `441949d`/`4230bf2`), which shifted `A\N` to `n = 47,979` (`n = 45,759` strict).

## Reproduction Entrypoint

From `reimagenet-repro/`:

```bash
# Full 50,000-image 4x Modal L40S reproduction (default --no-strict-an; also supports --strict-an)
bash harbor_task/run.sh

# Fast 1x Modal L40S smoke check on a small image limit
bash harbor_task/run.sh --limit 64
```

Requires a Modal account and a Modal secret named `hf-secret` containing `HF_TOKEN` with gated read access to `vrg-prague/ReImageNet` and `ILSVRC/imagenet-1k`.

## Scope & Limitations

- **Single SigLIP 2 prompt template:** Zero-shot `google/siglip2-so400m-patch14-384` is evaluated with a single prompt template (`"a photo of a {class}."` using the primary synset name), which accounts for its lower baseline accuracy (`73.81%` vs. `85.82%` with multi-template `/16-384` prompting in Table 1) while preserving the `ImGT -> ReGT` shift (`+2.74 pp` vs. `+2.61 pp`).
- **Two models only:** Evaluates `SigLIP 2 SO400M` and `EVA-02-Large`, omitting closed/235B MLLMs (`GPT-5.4`, `Qwen3-VL-235B`, `Gemma-4-31B`) and `EfficientNet-L2`.
- **`48,114` subset not reachable on released commits:** Across all public revisions of `vrg-prague/ReImageNet`, the upstream `A\N` rule yields `47,660` (`dec62a8`), `47,984` (`f0bcc5f`), and `47,979` (`441949d`/`4230bf2`). No released commit produces `48,114`.
- **Image licensing:** Interactive specimens use small CC-licensed Wikimedia stand-in thumbnails paired with real validation predictions rather than rehosting raw [ImageNet](https://www.image-net.org/) JPEGs.
