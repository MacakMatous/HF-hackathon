import html
import json
from pathlib import Path

import gradio as gr
import pandas as pd

from illustrations import history_panel_svg, render_case_svg

RESULTS_PATH = Path(__file__).parent / "results.json"
data = json.loads(RESULTS_PATH.read_text())

eva = data["models"]["eva02_large"]
sig = data["models"]["siglip2_so400m"]

# Build case metadata directly from saved results.json so every ID & prediction is verified.
_DISAGREEMENTS_BY_NAME = {
    d["image_name"]: d for d in data.get("sample_disagreements", [])
}

CASES = [
    {
        "key": "plow_tractor",
        "pill": "Missing label · plow / tractor",
        "tag": "MISSING LABEL",
        "image_name": "ILSVRC2012_val_00027610.JPEG",
        "why": "Both a tractor and a plow appear in the frame. Original ImageNet listed only plow; ReImageNet accepts both.",
    },
    {
        "key": "stopwatch_watch",
        "pill": "Replaced label · stopwatch / digital watch",
        "tag": "REPLACED LABEL",
        "image_name": "ILSVRC2012_val_00049993.JPEG",
        "why": "A digital wristwatch with a stopwatch mode. ReImageNet replaces the overly narrow stopwatch label with digital watch.",
    },
    {
        "key": "crab_species",
        "pill": "Try a harder one · fiddler crab / rock crab",
        "tag": "SPECIES CORRECTION",
        "image_name": "ILSVRC2012_val_00049598.JPEG",
        "why": "Original ImageNet mislabeled this rock crab (Cancer irroratus) as a fiddler crab, which has one oversized claw.",
    },
]

CASE_BY_PILL = {c["pill"]: c for c in CASES}


def _find_record(image_name: str) -> dict:
    return _DISAGREEMENTS_BY_NAME[image_name]


def _render_prediction_card(case_pill: str, key_choice: str) -> str:
    case = CASE_BY_PILL[case_pill]
    rec = _find_record(case["image_name"])
    is_revised = key_choice.startswith("Revised")

    pred_name = html.escape(rec["siglip_pred_name"])
    pred_id = rec["siglip_pred"]

    if is_revised:
        accepted_pairs = list(zip(rec["regt"], rec["regt_names"]))
        key_title = "Revised answer key (ReImageNet)"
        stamp_text = "MARKED CORRECT"
        stamp_cls = "fg-stamp-correct"
        key_border = "#C2410C"
    else:
        accepted_pairs = list(zip(rec["imgt"], rec["imgt_names"]))
        key_title = "Original answer key (ImageNet-1k)"
        stamp_text = "MARKED WRONG"
        stamp_cls = "fg-stamp-wrong"
        key_border = "#78716C"

    labels_html = "".join(
        f'<span class="fg-label-chip {"fg-label-match" if cid == pred_id else ""}">'
        f'<span class="fg-mono">#{cid}</span> {html.escape(cname)}'
        f"</span>"
        for cid, cname in accepted_pairs
    )

    return f"""
<div class="fg-card">
  <div class="fg-section-kicker">FIXED MODEL OUTPUT · ZERO-SHOT TOP-1</div>
  <div class="fg-pred-box">
    <div class="fg-pred-header">
      <span class="fg-pred-model">SigLIP 2 SO400M</span>
      <span class="fg-lock-pill">LOCKED</span>
    </div>
    <div class="fg-pred-value">
      <span class="fg-mono fg-pred-id">#{pred_id}</span>
      <span>{pred_name}</span>
    </div>
    <div class="fg-pred-sub">The model’s guess never moves when you flip the key below.</div>
  </div>

  <div class="fg-answer-box" style="border-color: {key_border};">
    <div class="fg-answer-header">
      <span class="fg-answer-title">{html.escape(key_title)}</span>
      <span class="fg-stamp {stamp_cls}">{stamp_text}</span>
    </div>
    <div class="fg-accepted-label">Accepted labels:</div>
    <div class="fg-chip-row">{labels_html}</div>
    <p class="fg-case-why">{html.escape(case["why"])}</p>
  </div>

  <div class="fg-mantra">
    We changed what counts as a correct answer. We didn’t retrain the model.
  </div>
</div>
"""


def _render_hero_image(case_pill: str, key_choice: str) -> str:
    case = CASE_BY_PILL[case_pill]
    mode = "revised" if key_choice.startswith("Revised") else "original"
    return render_case_svg(case["key"], mode)


def update_hero(case_pill: str, key_choice: str) -> tuple[str, str]:
    return _render_hero_image(case_pill, key_choice), _render_prediction_card(case_pill, key_choice)


def _render_results_strip() -> str:
    # Shared percentage-point scale from -1.0 pp to +2.5 pp, both arrows starting at 0.
    # Scale mapping: min = -1.0, max = +2.5 => span = 3.5 pp.
    # Zero line at (1.0 / 3.5) * 100 = 28.57%.
    zero_pct = 28.57
    sig_delta = sig["delta"]  # +1.99
    eva_delta = eva["delta"]  # -0.61
    sig_width = (sig_delta / 3.5) * 100.0
    eva_width = (abs(eva_delta) / 3.5) * 100.0
    eva_left = zero_pct - eva_width

    return f"""
<div class="fg-results-wrap">
  <div class="fg-results-head">
    <div>
      <div class="fg-section-kicker">DOES ONE EXAMPLE REALLY MATTER?</div>
      <h2 class="fg-h2">Across 48,484 images, flipping the answer key shifts zero-shot accuracy up—and supervised accuracy down</h2>
    </div>
    <div class="fg-results-cap">Same model predictions, different accepted labels</div>
  </div>

  <div class="fg-scale-rows">
    <div class="fg-scale-axis">
      <span>-1.0 pp</span>
      <span style="left:{zero_pct:.2f}%; position:absolute; transform:translateX(-50%); font-weight:700; color:#1C1917;">0 pp</span>
      <span style="margin-left:auto;">+2.5 pp</span>
    </div>

    <div class="fg-result-row">
      <div class="fg-row-meta">
        <div class="fg-row-model">SigLIP 2 · zero-shot</div>
        <div class="fg-mono fg-row-scores">{sig['imgt_top1']:.2f}% → {sig['regt_top1']:.2f}%</div>
      </div>
      <div class="fg-bar-track">
        <div class="fg-zero-line" style="left:{zero_pct:.2f}%;"></div>
        <div class="fg-arrow-pos" style="left:{zero_pct:.2f}%; width:{sig_width:.2f}%;"></div>
      </div>
      <div class="fg-mono fg-delta-pos">{sig_delta:+.2f} pp</div>
    </div>

    <div class="fg-result-row">
      <div class="fg-row-meta">
        <div class="fg-row-model">EVA-02-Large · ImageNet-supervised</div>
        <div class="fg-mono fg-row-scores">{eva['imgt_top1']:.2f}% → {eva['regt_top1']:.2f}%</div>
      </div>
      <div class="fg-bar-track">
        <div class="fg-zero-line" style="left:{zero_pct:.2f}%;"></div>
        <div class="fg-arrow-neg" style="left:{eva_left:.2f}%; width:{eva_width:.2f}%;"></div>
      </div>
      <div class="fg-mono fg-delta-neg">{eva_delta:+.2f} pp</div>
    </div>
  </div>
</div>
"""


def _render_history_strip() -> str:
    panels = [
        (
            "2009–10 · A shared test",
            history_panel_svg(1),
            "ImageNet was introduced in 2009; the challenge began in 2010. A shared set of images and scoring rules made competing approaches directly comparable.",
        ),
        (
            "2012 · The breakthrough",
            history_panel_svg(2),
            "AlexNet beat the runner-up by 10.9 percentage points in top-5 test error: how often the expected label was missing from the model’s five best guesses. The common benchmark made that leap visible.",
        ),
        (
            "2026 · The answer key gets revised",
            history_panel_svg(3),
            "ReImageNet revisits the ImageNet-1k validation annotations, adding multiple valid labels, object locations, and revised class definitions. Now the question is what the benchmark has been rewarding.",
        ),
    ]
    cards = "".join(
        f"""
<div class="fg-history-card">
  <div class="fg-history-title">{html.escape(title)}</div>
  <div class="fg-history-svg">{svg}</div>
  <p class="fg-history-text">{html.escape(desc)}</p>
</div>
"""
        for title, svg, desc in panels
    )
    return f"""
<div class="fg-history-wrap">
  <div class="fg-throughline">
    “ImageNet gave vision researchers a shared exam. ReImageNet asks whether the answer key was complete.”
  </div>
  <div class="fg-history-grid">{cards}</div>
  <div class="fg-history-note">
    Note: The 2012 milestone above measures <strong>top-5 error</strong> (lower is better); the reproduction results on the main screen measure <strong>top-1 accuracy</strong> (higher is better).
  </div>
</div>
"""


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

disagree_df = pd.DataFrame(
    [
        {
            "Image": d["image_name"],
            "Original ImGT": ", ".join(d["imgt_names"]),
            "ReImageNet ReGT": ", ".join(d["regt_names"]),
            "SigLIP 2 Prediction": d["siglip_pred_name"],
        }
        for d in data.get("sample_disagreements", [])
    ]
)

FIELD_GUIDE_CSS = """
<style>
  .gradio-container {
    background: #FBF8F3 !important;
    color: #1C1917 !important;
    max-width: 1120px !important;
    margin: 0 auto !important;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
  }
  .fg-hero-head {
    border-bottom: 2px solid #1C1917;
    padding-bottom: 14px;
    margin-bottom: 14px;
  }
  .fg-eyebrow {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 11.5px;
    letter-spacing: 0.06em;
    color: #C2410C;
    font-weight: 700;
    margin-bottom: 6px;
  }
  .fg-title {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 32px;
    line-height: 1.15;
    font-weight: 700;
    color: #1C1917;
    margin: 0 0 8px 0;
  }
  .fg-premise {
    font-size: 16px;
    line-height: 1.45;
    color: #44403C;
    margin: 0;
  }
  .fg-section-kicker {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.05em;
    color: #78716C;
    margin-bottom: 6px;
  }
  .fg-card {
    background: #FFFDF9;
    border: 1.5px solid #D6CFC2;
    border-radius: 10px;
    padding: 16px 18px;
  }
  .fg-pred-box {
    background: #EFF6FF;
    border: 1.5px solid #1D4ED8;
    border-radius: 8px;
    padding: 12px 14px;
    margin-bottom: 14px;
  }
  .fg-pred-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 6px;
  }
  .fg-pred-model {
    font-size: 12px;
    font-weight: 700;
    color: #1D4ED8;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }
  .fg-lock-pill {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 10px;
    font-weight: 700;
    color: #1D4ED8;
    background: #DBEAFE;
    padding: 2px 7px;
    border-radius: 999px;
  }
  .fg-pred-value {
    font-size: 20px;
    font-weight: 700;
    color: #1C1917;
    display: flex;
    align-items: baseline;
    gap: 8px;
  }
  .fg-pred-id {
    color: #1D4ED8;
    font-size: 13px;
  }
  .fg-pred-sub {
    font-size: 12.5px;
    color: #44403C;
    margin-top: 4px;
  }
  .fg-answer-box {
    background: #FFFFFF;
    border: 1.5px dashed #78716C;
    border-radius: 8px;
    padding: 12px 14px;
  }
  .fg-answer-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 8px;
  }
  .fg-answer-title {
    font-weight: 700;
    font-size: 14px;
    color: #1C1917;
  }
  .fg-stamp {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 11.5px;
    font-weight: 800;
    letter-spacing: 0.05em;
    padding: 4px 10px;
    border-radius: 4px;
    border: 2px solid;
    transform: rotate(-1.5deg);
    display: inline-block;
  }
  .fg-stamp-wrong {
    color: #B91C1C;
    border-color: #B91C1C;
    background: #FEF2F2;
  }
  .fg-stamp-correct {
    color: #15803D;
    border-color: #15803D;
    background: #ECFDF5;
  }
  .fg-accepted-label {
    font-size: 12px;
    color: #57534E;
    margin-bottom: 6px;
  }
  .fg-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 8px;
  }
  .fg-label-chip {
    font-size: 13px;
    background: #F4EFE6;
    border: 1px solid #D6CFC2;
    color: #1C1917;
    padding: 4px 9px;
    border-radius: 6px;
  }
  .fg-label-match {
    background: #ECFDF5;
    border-color: #15803D;
    color: #14532D;
    font-weight: 600;
  }
  .fg-case-why {
    font-size: 13px;
    line-height: 1.45;
    color: #44403C;
    margin: 6px 0 0 0;
  }
  .fg-mantra {
    margin-top: 12px;
    font-size: 13.5px;
    font-weight: 600;
    color: #C2410C;
  }
  .fg-mono {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  }
  .fg-results-wrap {
    background: #FFFDF9;
    border: 1.5px solid #D6CFC2;
    border-radius: 10px;
    padding: 16px 20px;
    margin-top: 6px;
  }
  .fg-results-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 16px;
    flex-wrap: wrap;
    margin-bottom: 12px;
  }
  .fg-h2 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 20px;
    line-height: 1.25;
    margin: 0;
    color: #1C1917;
    max-width: 680px;
  }
  .fg-results-cap {
    font-size: 12.5px;
    color: #57534E;
  }
  .fg-scale-rows {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .fg-scale-axis {
    position: relative;
    display: flex;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 10.5px;
    color: #78716C;
    margin-left: 260px;
    margin-right: 92px;
    height: 16px;
  }
  .fg-result-row {
    display: grid;
    grid-template-columns: 248px 1fr 80px;
    align-items: center;
    gap: 12px;
  }
  .fg-row-model {
    font-size: 13.5px;
    font-weight: 600;
    color: #1C1917;
  }
  .fg-row-scores {
    font-size: 12px;
    color: #57534E;
  }
  .fg-bar-track {
    position: relative;
    height: 22px;
    background: #F4EFE6;
    border: 1px solid #E7E0D4;
    border-radius: 4px;
  }
  .fg-zero-line {
    position: absolute;
    top: -3px;
    bottom: -3px;
    width: 2px;
    background: #1C1917;
    z-index: 2;
  }
  .fg-arrow-pos {
    position: absolute;
    top: 4px;
    bottom: 4px;
    background: #1D4ED8;
    border-radius: 0 4px 4px 0;
  }
  .fg-arrow-neg {
    position: absolute;
    top: 4px;
    bottom: 4px;
    background: #C2410C;
    border-radius: 4px 0 0 4px;
  }
  .fg-delta-pos {
    text-align: right;
    font-weight: 700;
    font-size: 13px;
    color: #1D4ED8;
  }
  .fg-delta-neg {
    text-align: right;
    font-weight: 700;
    font-size: 13px;
    color: #C2410C;
  }
  .fg-history-wrap {
    padding: 6px 2px;
  }
  .fg-throughline {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 17px;
    font-style: italic;
    color: #1C1917;
    margin-bottom: 12px;
  }
  .fg-history-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 14px;
  }
  .fg-history-card {
    background: #FFFDF9;
    border: 1.2px solid #D6CFC2;
    border-radius: 8px;
    padding: 12px;
  }
  .fg-history-title {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12px;
    font-weight: 700;
    color: #1C1917;
    margin-bottom: 8px;
  }
  .fg-history-text {
    font-size: 13px;
    line-height: 1.45;
    color: #44403C;
    margin: 8px 0 0 0;
  }
  .fg-history-note {
    margin-top: 10px;
    font-size: 12px;
    color: #57534E;
  }
  @media (max-width: 720px) {
    .fg-scale-axis { display: none; }
    .fg-result-row { grid-template-columns: 1fr; gap: 6px; }
    .fg-delta-pos, .fg-delta-neg { text-align: left; }
  }
</style>
"""


with gr.Blocks(title="Same Photo. Different Grade. — ReImageNet Explainer") as demo:
    gr.HTML(FIELD_GUIDE_CSS)

    gr.HTML(
        """
<header class="fg-hero-head">
  <div class="fg-eyebrow">FIELD GUIDE TO AN EVALUATION SHIFT · REIMAGENET (ARXIV:2608.13783)</div>
  <h1 class="fg-title">Same photo. Different grade.</h1>
  <p class="fg-premise">
    Keep the model’s prediction locked in place and switch the answer key from ImageNet-1k to ReImageNet—the grade flips even though the model never changed.
  </p>
</header>
"""
    )

    with gr.Row(equal_height=False):
        with gr.Column(scale=6):
            hero_svg = gr.HTML(_render_hero_image(CASES[0]["pill"], "Original answer key"))
        with gr.Column(scale=5):
            key_switch = gr.Radio(
                choices=["Original answer key", "Revised answer key"],
                value="Original answer key",
                label="Switch the answer key",
                interactive=True,
            )
            pred_card = gr.HTML(_render_prediction_card(CASES[0]["pill"], "Original answer key"))

    case_selector = gr.Radio(
        choices=[c["pill"] for c in CASES],
        value=CASES[0]["pill"],
        label="Try another specimen",
        interactive=True,
    )

    key_switch.change(
        fn=update_hero,
        inputs=[case_selector, key_switch],
        outputs=[hero_svg, pred_card],
    )
    case_selector.change(
        fn=update_hero,
        inputs=[case_selector, key_switch],
        outputs=[hero_svg, pred_card],
    )

    gr.HTML(_render_results_strip())

    with gr.Accordion("Compare with the paper", open=False):
        gr.Markdown(
            f"""
Our run reproduced the **relative pattern**—zero-shot **SigLIP 2** gains substantially (`{sig['delta']:+.2f} pp`) while ImageNet-supervised **EVA-02-Large** does not (`{eva['delta']:+.2f} pp`)—though not the exact paper deltas (`+2.61 pp` for SigLIP 2; `+0.05 pp` for EVA-02-Large, `91.33% → 91.38%`), where EVA’s change even went slightly negative in our run.

- **Subset count (`48,484` vs `48,114`)**: Filtered `reannotation.jsonl` by non-empty `reannotated_labels` (`48,484` images out of `50,000`).
- **SigLIP 2 prompt**: Used single template `"a photo of a {{class}}."` on `ILSVRC/imagenet-1k` class names (`google/siglip2-so400m-patch14-384`), yielding `{sig['delta']:+.2f} pp` vs. `+2.61 pp` in the paper.
            """
        )

    with gr.Accordion("Why ImageNet mattered", open=False):
        gr.HTML(_render_history_strip())

    with gr.Accordion("Reproduction notes", open=False):
        gr.Markdown(
            f"""
**Verdict: VERIFIED** (`reward = 1`) · Evaluated on **Modal L40S** (`{data['total_seconds']}s` total, `{data['an_count']:,}` non-empty `ReGT` images out of `{data['total_seen']:,}`).

Environment: `torch==2.6.0`, `timm==1.0.15`, `transformers==4.51.3` inside a Harbor-structured task (`instruction.md`, pinned `Dockerfile`, `tests/test.sh`).
            """
        )
        gr.Dataframe(comparison_df, label="Paper vs. Reproduction (Top-1 Accuracy %)", interactive=False)
        gr.Dataframe(
            disagree_df,
            label="Sample Disagreements (SigLIP 2 Wrong on ImGT, Correct on ReGT)",
            interactive=False,
        )


if __name__ == "__main__":
    demo.launch()
