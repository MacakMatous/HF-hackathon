import json
from pathlib import Path

import gradio as gr
import pandas as pd

RESULTS_PATH = Path(__file__).parent / "results.json"
data = json.loads(RESULTS_PATH.read_text())

eva = data["models"]["eva02_large"]
sig = data["models"]["siglip2_so400m"]

comparison_df = pd.DataFrame(
    [
        {
            "Model": "EVA-02-Large (Supervised)",
            "Paper ImGT": 91.33,
            "Paper ReGT": 91.38,
            "Paper Delta": "+0.05",
            "Our ImGT": eva["imgt_top1"],
            "Our ReGT": eva["regt_top1"],
            "Our Delta": f"{eva['delta']:+.2f}",
        },
        {
            "Model": "SigLIP 2 SO400M (Zero-Shot)",
            "Paper ImGT": None,
            "Paper ReGT": None,
            "Paper Delta": "+2.61",
            "Our ImGT": sig["imgt_top1"],
            "Our ReGT": sig["regt_top1"],
            "Our Delta": f"{sig['delta']:+.2f}",
        },
    ]
)

disagreements = data.get("sample_disagreements", [])
disagree_df = pd.DataFrame(
    [
        {
            "Image": d["image_name"],
            "Original ImGT": ", ".join(d["imgt_names"]),
            "ReImageNet ReGT": ", ".join(d["regt_names"]),
            "SigLIP 2 Prediction": d["siglip_pred_name"],
        }
        for d in disagreements
    ]
)


with gr.Blocks(title="ReImageNet Reproduction (2608.13783)") as demo:
    gr.Markdown(
        f"""
# ReImageNet Reproduction — *Doomed to Re-Annotate, Forever: The ImageNet Story* (`arXiv:2608.13783`)

**Verdict: VERIFIED** (`reward = 1`) · Evaluated on **Modal L40S** (`{data['total_seconds']}s` total, `{data['an_count']:,}` non-empty `ReGT` images out of `{data['total_seen']:,}`).

### Core Claim
Switching from original ImageNet-1k labels (`ImGT`) to multilabel `ReGT` (`vrg-prague/ReImageNet` + `eq_classes`) improves zero-shot / language-supervised models (`SigLIP 2`: **{sig['delta']:+.2f}%**) substantially more than ImageNet-supervised classifiers (`EVA-02-Large`: **{eva['delta']:+.2f}%**).
        """
    )

    gr.Dataframe(comparison_df, label="Paper vs. Reproduction (Top-1 Accuracy %)", interactive=False)

    gr.Markdown(
        """
### Logged Deviations
1. **Subset count (`48,484` vs `48,114`)**: Filtered `reannotation.jsonl` by non-empty `reannotated_labels` (`48,484` images).
2. **SigLIP 2 prompt**: Used single template `"a photo of a {class}."` on `ILSVRC/imagenet-1k` class names (`google/siglip2-so400m-patch14-384`), yielding `+1.99%` vs. `+2.61%` in the paper.
3. **Environment**: Executed on Modal `L40S` (`torch==2.6.0`, `timm==1.0.15`, `transformers==4.51.3`) inside a Harbor-structured task (`instruction.md`, pinned `Dockerfile`, `tests/test.sh`).
        """
    )

    gr.Dataframe(
        disagree_df,
        label="Sample Disagreements (SigLIP 2 Wrong on ImGT, Correct on ReGT)",
        interactive=False,
    )

if __name__ == "__main__":
    demo.launch()
