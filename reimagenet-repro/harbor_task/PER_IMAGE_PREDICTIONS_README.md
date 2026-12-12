---
license: cc-by-4.0
task_categories:
  - image-classification
tags:
  - imagenet
  - reimagenet
  - evaluation
  - reproduction
---

# ReImageNet Per-Image Predictions (`arXiv:2608.13783` Modal Rerun)

Per-image top-1 predictions and subset-membership flags on the ImageNet-1k validation set evaluated against `vrg-prague/ReImageNet@4230bf2b5f558681e4fd04078bbd5de5137d84f6` on 4x Modal L40S GPUs (`bash harbor_task/run.sh`).

The file `per_image_predictions.jsonl` contains all **47,979** images with at least one valid ImageNet-1k class (`|reannotated_labels \ {-1}| >= 1`), covering **both** evaluated subsets in a single file:

- `in_no_strict_an == true`: **47,979** rows — upstream `eval_reimagenet` `A \ N` definition (`--no-strict-an`), which strips `-1` ("not sure") labels from `reannotated_labels` and keeps any image with at least one remaining valid class (`>= 0`).
- `in_strict_an == true`: **45,759** rows — strict `-1`-free subset (`--strict-an`), which additionally excludes the **2,220** images that mix valid classes (`>= 0`) with at least one `-1` ("not sure") box (`has_neg1 == true`).

*(The remaining 2,021 validation images of the 50,000 split belong to set `N`: 949 empty `[]` rows and 1,072 `[-1]`-only rows with no valid ImageNet-1k class.)*

## Column Meanings

| Column | Type | Meaning |
|---|---|---|
| `image_name` | `string` | Validation filename (`ILSVRC2012_val_XXXXXXXX.JPEG`), sorted ascending. |
| `imgt` | `list[int]` | Original 2012 single-label ImageNet-1k class index (`0..999`). |
| `regt` | `list[int]` | ReImageNet valid class indices (`>= 0`, after stripping `-1` sentinel boxes; evaluated with `class_update_config.json` `eq_classes` expansion). |
| `has_neg1` | `bool` | Whether the raw `reannotated_labels` list also contained a `-1` ("not sure") box alongside valid labels. |
| `in_no_strict_an` | `bool` | `true` if included in the headline upstream `A \ N` subset (`n = 47,979`). |
| `in_strict_an` | `bool` | `true` if included in the strict `-1`-free subset (`n = 45,759`; equivalent to `in_no_strict_an and not has_neg1`). |
| `eva_pred` | `int` | Top-1 predicted class index (`0..999`) from `timm:eva02_large_patch14_448.mim_m38m_ft_in22k_in1k`. |
| `siglip_pred` | `int` | Top-1 predicted class index (`0..999`) from zero-shot `google/siglip2-so400m-patch14-384` (single prompt `"a photo of a {class}."`). |
| `eva_imgt_ok` | `int` (`0`/`1`) | `1` if `eva_pred` matches `imgt`, else `0`. |
| `eva_regt_ok` | `int` (`0`/`1`) | `1` if `eva_pred` matches `regt` expanded by `eq_classes`, else `0`. |
| `siglip_imgt_ok` | `int` (`0`/`1`) | `1` if `siglip_pred` matches `imgt`, else `0`. |
| `siglip_regt_ok` | `int` (`0`/`1`) | `1` if `siglip_pred` matches `regt` expanded by `eq_classes`, else `0`. |

## Rerun Entrypoint & Companion Artifacts

- **Entrypoint:** `bash harbor_task/run.sh` (from `reimagenet-repro/`)
- **Explainer Space (Static HTML):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer)
- **Reproduction Space (Gradio):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro`](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro)
- **Scrubbed Agent Trace Dataset (`format:agent-traces`):** [`Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces`](https://huggingface.co/datasets/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-traces)
- **GitHub Repository:** [`MacakMatous/HF-hackathon`](https://github.com/MacakMatous/HF-hackathon)
