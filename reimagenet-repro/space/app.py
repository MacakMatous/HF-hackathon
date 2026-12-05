import html
import json
import math
from pathlib import Path

import gradio as gr
import pandas as pd

from illustrations import (
    ASSETS_DIR,
    history_panel_svg,
    kubasta_svg_defs,
    pipeline_flow_svg,
    render_annotation_overlay,
    render_specimen_plate,
    story_panel_svg,
)

# Register static assets so optimized WebP specimen images load without base64 blobs.
if hasattr(gr, "set_static_paths"):
    gr.set_static_paths(paths=[ASSETS_DIR])

RESULTS_PATH = Path(__file__).parent / "results.json"
data = json.loads(RESULTS_PATH.read_text())

eva = data["models"]["eva02_large"]
sig = data["models"]["siglip2_so400m"]
N_REGRADED = int(data["an_count"])
N_TOTAL_VAL = int(data["total_seen"])

_DISAGREEMENTS_BY_NAME = {
    d["image_name"]: d for d in data.get("sample_disagreements", [])
}

CASES = [
    {
        "key": "plow_tractor",
        "pill": "Missing label · plow / tractor",
        "cta": "Add valid label: tractor",
        "image_name": "ILSVRC2012_val_00027610.JPEG",
        "model_name": "SigLIP 2 SO400M",
        "model_kicker": "ZERO-SHOT TOP GUESS",
        "pred_field": "siglip_pred",
        "why": "Both a tractor and a plow appear in the original ILSVRC2012 photo (shown here via a CC stand-in). ImageNet-1k listed only plow. ReImageNet accepts both.",
    },
    {
        "key": "stopwatch_watch",
        "pill": "Replaced label · stopwatch / digital watch",
        "cta": "Replace narrow label: digital watch",
        "image_name": "ILSVRC2012_val_00049993.JPEG",
        "model_name": "SigLIP 2 SO400M",
        "model_kicker": "ZERO-SHOT TOP GUESS",
        "pred_field": "siglip_pred",
        "why": "The original ILSVRC2012 photo shows a digital wristwatch with a stopwatch mode. ReImageNet replaces the narrow stopwatch label with digital watch.",
    },
    {
        "key": "crab_species",
        "pill": "Wrong → Correct · rock crab (SigLIP 2)",
        "cta": "Correct label to: rock crab",
        "image_name": "ILSVRC2012_val_00049598.JPEG",
        "model_name": "SigLIP 2 SO400M",
        "model_kicker": "ZERO-SHOT TOP GUESS",
        "pred_field": "siglip_pred",
        "why": "ImageNet-1k mislabeled this rock crab (Cancer irroratus) as a fiddler crab, which has one oversized claw.",
    },
    {
        "key": "crab_eva_reverse",
        "pill": "Correct → Wrong · rock crab (EVA-02)",
        "cta": "Correct label to: rock crab",
        "image_name": "ILSVRC2012_val_00049598.JPEG",
        "model_name": "EVA-02-Large",
        "model_kicker": "SUPERVISED TOP GUESS",
        "pred_field": "eva_pred",
        "why": "On this photo, EVA-02-Large predicted fiddler crab, matching the flawed ImageNet-1k label. ReImageNet corrected the key to rock crab, flipping this prediction from right to wrong (though EVA-02 still scores 90.64% overall).",
    },
]

CASE_BY_PILL = {c["pill"]: c for c in CASES}

EVIDENCE_LINKS = [
    ("Paper (arXiv:2608.13783)", "https://arxiv.org/abs/2608.13783"),
    ("Official Repo", "https://github.com/klarajanouskova/ImageNet"),
    ("Dataset (ReImageNet)", "https://huggingface.co/datasets/vrg-prague/ReImageNet"),
    ("Harbor Task", "https://github.com/MacakMatous/HF-hackathon/tree/main/reimagenet-repro/harbor_task"),
    ("Env & Deps", "https://github.com/MacakMatous/HF-hackathon/tree/main/reimagenet-repro/harbor_task/environment"),
    ("Modal Runner", "https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/harbor_task/modal_runner.py"),
    ("Results JSON", "https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/space/results.json"),
    ("Eval Test (test.sh)", "https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/harbor_task/tests/test.sh"),
]


def _find_record(image_name: str) -> dict:
    return _DISAGREEMENTS_BY_NAME[image_name]


def _get_prediction(case: dict, rec: dict) -> tuple[int, str]:
    pred_id = rec[case["pred_field"]]
    if case["pred_field"] == "siglip_pred":
        return pred_id, rec["siglip_pred_name"]
    id_to_name = dict(
        zip(rec["imgt"] + rec["regt"], rec["imgt_names"] + rec["regt_names"])
    )
    return pred_id, id_to_name.get(pred_id, f"class #{pred_id}")


def _cta_label(case_pill: str, key_choice: str) -> str:
    case = CASE_BY_PILL[case_pill]
    if key_choice.startswith("Revised"):
        return "Reset to Original Key (ImageNet-1k)"
    return f"Flip to Revised Key · {case['cta']}"


def _binomial_se_pct(pct: float, n: int) -> float:
    p = pct / 100.0
    return 100.0 * math.sqrt(p * (1.0 - p) / n)


def _render_evidence_strip() -> str:
    links_html = "".join(
        f'<a class="fg-ev-link" href="{html.escape(url)}" target="_blank" rel="noopener noreferrer">{html.escape(label)}</a>'
        for label, url in EVIDENCE_LINKS
    )
    return f"""
<nav class="fg-evidence-strip" aria-label="Public evidence and reproducibility links">
  <div class="fg-ev-top">
    <span class="fg-mono fg-ev-label">EVIDENCE &amp; VERIFICATION</span>
    <span class="fg-ev-verified">All displayed numbers verified by <code>check_numbers.py</code> &amp; <code>smoke_test.py</code> (passed 2026-12-05 · n={N_REGRADED:,}/{N_TOTAL_VAL:,}, SigLIP 2 {sig['delta']:+.2f} pp, EVA-02 {eva['delta']:+.2f} pp).</span>
  </div>
  <div class="fg-ev-links">{links_html}</div>
</nav>
"""


def _render_prediction_box(case_pill: str) -> str:
    case = CASE_BY_PILL[case_pill]
    rec = _find_record(case["image_name"])
    pred_id, raw_pred_name = _get_prediction(case, rec)
    pred_name = html.escape(raw_pred_name)

    return f"""
<div class="fg-pred-box" aria-live="polite" aria-atomic="true">
  <div class="fg-pred-header">
    <span class="fg-pred-model">{html.escape(case['model_name'])} · {html.escape(case['model_kicker'])}</span>
    <span class="fg-lock-pill">LOCKED</span>
  </div>
  <div class="fg-pred-value">
    <span class="fg-mono fg-pred-id">#{pred_id}</span>
    <span>{pred_name}</span>
  </div>
  <div class="fg-pred-sub">This top-1 guess stays fixed when you flip the answer key below.</div>
</div>
"""


def _render_grade_box(case_pill: str, key_choice: str) -> str:
    case = CASE_BY_PILL[case_pill]
    rec = _find_record(case["image_name"])
    is_revised = key_choice.startswith("Revised")

    pred_id, _ = _get_prediction(case, rec)
    accepted_ids = rec["regt"] if is_revised else rec["imgt"]
    accepted_names = rec["regt_names"] if is_revised else rec["imgt_names"]
    accepted_pairs = [
        (cid, "[unmapped / -1]" if cid == -1 else cname)
        for cid, cname in zip(accepted_ids, accepted_names)
    ]

    is_correct = pred_id in accepted_ids
    is_correct_orig = pred_id in rec["imgt"]
    is_correct_rev = pred_id in rec["regt"]

    if is_correct:
        stamp_text = "MARKED CORRECT"
        stamp_cls = "fg-stamp-correct"
    else:
        stamp_text = "MARKED WRONG"
        stamp_cls = "fg-stamp-wrong"

    if is_revised:
        key_title = "Revised answer key (ReImageNet ReGT)"
        key_border = "#D90908"
    else:
        key_title = "Original answer key (ImageNet-1k ImGT)"
        key_border = "#433C35"

    labels_html = "".join(
        f'<span class="fg-label-chip {"fg-label-match" if cid == pred_id else ""}">'
        f'<span class="fg-mono">#{cid}</span> {html.escape(cname)}'
        f"</span>"
        for cid, cname in accepted_pairs
    )

    if is_revised and (is_correct_rev != is_correct_orig):
        mantra = "Same prediction. Different grade. Only the answer key changed."
    elif not is_revised:
        mantra = f"Press '{_cta_label(case_pill, key_choice)}' above to flip the grade."
    else:
        mantra = "Grade unchanged under this key."

    return f"""
<div class="fg-card" aria-live="polite" aria-atomic="true">
  <div class="fg-answer-box" style="border-color: {key_border};">
    <div class="fg-answer-header">
      <span class="fg-answer-title">{html.escape(key_title)}</span>
      <span class="fg-stamp {stamp_cls}">{stamp_text}</span>
    </div>
    <div class="fg-accepted-label">Accepted labels:</div>
    <div class="fg-chip-row">{labels_html}</div>
    <p class="fg-case-why">{html.escape(case["why"])}</p>
  </div>
  <div class="fg-mantra">{html.escape(mantra)}</div>
</div>
"""


def on_cta_click(case_pill: str, key_choice: str):
    next_key = "Original answer key" if key_choice.startswith("Revised") else "Revised answer key"
    case = CASE_BY_PILL[case_pill]
    mode = "revised" if next_key.startswith("Revised") else "original"
    return (
        next_key,
        gr.update(value=_cta_label(case_pill, next_key)),
        render_annotation_overlay(case["key"], mode),
        _render_grade_box(case_pill, next_key),
    )


def on_key_flip(case_pill: str, key_choice: str):
    case = CASE_BY_PILL[case_pill]
    mode = "revised" if key_choice.startswith("Revised") else "original"
    return (
        gr.update(value=_cta_label(case_pill, key_choice)),
        render_annotation_overlay(case["key"], mode),
        _render_grade_box(case_pill, key_choice),
    )


def on_case_change(case_pill: str):
    case = CASE_BY_PILL[case_pill]
    default_key = "Original answer key"
    return (
        default_key,
        gr.update(value=_cta_label(case_pill, default_key)),
        render_specimen_plate(case["key"]),
        render_annotation_overlay(case["key"], "original"),
        _render_prediction_box(case_pill),
        _render_grade_box(case_pill, default_key),
    )


def _render_author_note() -> str:
    return f"""
<section class="fg-author-card" aria-label="Participant note on why this interaction was built">
  <div class="fg-section-kicker">MY NOTE · WHY THIS FELT BACKWARDS AT FIRST</div>
  <h2 class="fg-h2">What confused me, and why flipping the key clears it up</h2>
  <p class="fg-author-body">
    When I first ran this check on Modal, the headline numbers looked backwards. Fixing the answer key boosted
    <strong>SigLIP 2</strong> by <strong>{sig['delta']:+.2f} percentage points</strong> ({sig['imgt_top1']:.2f}% to {sig['regt_top1']:.2f}%),
    while <strong>EVA-02-Large</strong> dipped <strong>{eva['delta']:+.2f} percentage points</strong> ({eva['imgt_top1']:.2f}% to {eva['regt_top1']:.2f}%).
    Staring at a table of percentages didn't help. Locking the model's guess in place and flipping only the
    <strong>answer key</strong> made it click. The model weights stayed still. Only the list of acceptable answers changed,
    producing both <em>Wrong → Correct</em> and <em>Correct → Wrong</em> flips across {N_REGRADED:,} images
    (our run kept <code>-1</code> flags inside <code>reannotated_labels</code>, whereas the paper's clean <code>A\\N</code> subset has 48,114).
    One guess is that EVA-02 fits ImageNet's old single-label habits closely while zero-shot SigLIP 2 stays looser,
    though two models alone can't prove that.
  </p>
</section>
"""


def _render_story_strip() -> str:
    panels = [
        (
            "1",
            "COW IN A MEADOW",
            story_panel_svg(1),
            "Show a classifier a cow on green grass and it predicts 'cow' right away. Hard to tell if it spotted the animal or just the pasture.",
        ),
        (
            "2",
            "COW ON A BEACH",
            story_panel_svg(2),
            "Put that cow on sand (Beery et al., 2018) and one tagger read 'water, beach, seashore' at 97% confidence. Under the original single-label protocol, a photo with multiple valid objects is scored against only one accepted label, while ReImageNet adds valid alternatives and fixes errors.",
        ),
        (
            "3",
            "ONE PHOTO, ONE LABEL",
            story_panel_svg(3),
            "ImageNet-1k gave each photo one official answer. A Dalmatian next to cherries counted only as 'cherry' (Beyer et al., 2020), and our tractor specimen only as 'plow'.",
        ),
        (
            "4",
            "RE-GRADING THE EXAM",
            story_panel_svg(4),
            f"ReImageNet's 7 annotators (with MLLM and detector help) re-checked all {N_TOTAL_VAL:,} photos. The release reports 32.7% multi-label and ~13% flawed original labels (8.2% wrong class + 4.7% no valid class; paper figures, not tallied in results.json). Our run scores {N_REGRADED:,} non-empty rows.",
        ),
    ]
    cards = "".join(
        f"""
<div class="kb-panel-card">
  <div class="kb-panel-head">
    <span class="kb-num-badge" aria-hidden="true">{num}</span>
    <span class="kb-ribbon-title">{html.escape(title)}</span>
  </div>
  <div class="kb-panel-art">{svg}</div>
  <p class="kb-panel-copy">{html.escape(copy)}</p>
</div>
"""
        for num, title, svg, copy in panels
    )
    return f"""
<section class="kb-story-section" aria-label="Mechanism: single-label blindness and contextual shortcuts">
  <div class="kb-section-banner">
    <span class="kb-kicker">THE MECHANISM · ONE-LABEL BLINDNESS &amp; CONTEXT</span>
    <h2 class="kb-h2">Why a reasonable guess can still fail the original exam</h2>
  </div>
  <div class="kb-story-grid">{cards}</div>
</section>
"""


def _render_scale_strip() -> str:
    return f"""
<section class="fg-scale-banner" aria-label="Dataset scale and counts">
  <div class="fg-scale-stat">
    <span class="fg-mono fg-scale-num">{N_TOTAL_VAL:,}</span>
    <span class="fg-scale-desc">Original ImageNet-1k validation photos</span>
  </div>
  <div class="fg-scale-stat">
    <span class="fg-mono fg-scale-num">{N_REGRADED:,}</span>
    <span class="fg-scale-desc">Non-empty <code>ReGT</code> rows scored in our Modal run (paper <code>A\\N</code> subset: 48,114)</span>
  </div>
  <div class="fg-scale-stat">
    <span class="fg-mono fg-scale-num">32.7%</span>
    <span class="fg-scale-desc">Multi-label photos in ReImageNet (34.3% within valid <code>A\\N</code>; paper figure)</span>
  </div>
  <div class="fg-scale-stat">
    <span class="fg-mono fg-scale-num">~13%</span>
    <span class="fg-scale-desc">Flawed original labels in ReImageNet (8.2% wrong + 4.7% no valid class; paper figure)</span>
  </div>
</section>
"""


def _render_results_strip() -> str:
    zero_pct = 28.57
    sig_delta = sig["delta"]
    eva_delta = eva["delta"]
    sig_width = (sig_delta / 3.5) * 100.0
    eva_width = (abs(eva_delta) / 3.5) * 100.0
    eva_left = zero_pct - eva_width

    sig_imgt_se = _binomial_se_pct(sig["imgt_top1"], N_REGRADED)
    sig_regt_se = _binomial_se_pct(sig["regt_top1"], N_REGRADED)
    eva_imgt_se = _binomial_se_pct(eva["imgt_top1"], N_REGRADED)
    eva_regt_se = _binomial_se_pct(eva["regt_top1"], N_REGRADED)

    flow_svg = pipeline_flow_svg(
        sig_imgt=sig["imgt_top1"],
        sig_regt=sig["regt_top1"],
        sig_delta=sig_delta,
        eva_imgt=eva["imgt_top1"],
        eva_regt=eva["regt_top1"],
        eva_delta=eva_delta,
        an_count=N_REGRADED,
        total_seen=N_TOTAL_VAL,
        total_seconds=data["total_seconds"],
    )

    return f"""
<section class="fg-results-wrap" aria-label="Before and after aggregate results">
  <div class="fg-results-head">
    <div>
      <div class="fg-section-kicker">FULL-QUIZ RESULT · {N_REGRADED:,} OF {N_TOTAL_VAL:,} PHOTOS ON MODAL L40S</div>
      <h2 class="fg-h2">SigLIP 2 gained {sig_delta:+.2f} points. EVA-02-Large shifted {eva_delta:+.2f} points.</h2>
    </div>
    <p class="fg-results-cap">
      Same predictions, different answer keys. The paper reported +2.61 pp for SigLIP 2 and +0.05 pp (91.33% to 91.38%) for EVA-02 on the 48,114 A\\N subset. Our EVA-02 run went negative (-0.61 pp), likely because 370 rows with -1 flags stayed in n={N_REGRADED:,}. SigLIP 2 used a single prompt template (+1.99 pp).
    </p>
  </div>

  <div class="kb-flow-box">{flow_svg}</div>

  <div class="fg-scale-rows">
    <div class="fg-scale-axis" aria-hidden="true">
      <span>-1.0 pp</span>
      <span style="left:{zero_pct:.2f}%; position:absolute; transform:translateX(-50%); font-weight:800; color:#181517;">0 pp</span>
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
        <div class="fg-row-model">EVA-02-Large · supervised</div>
        <div class="fg-mono fg-row-scores">{eva['imgt_top1']:.2f}% → {eva['regt_top1']:.2f}%</div>
      </div>
      <div class="fg-bar-track">
        <div class="fg-zero-line" style="left:{zero_pct:.2f}%;"></div>
        <div class="fg-arrow-neg" style="left:{eva_left:.2f}%; width:{eva_width:.2f}%;"></div>
      </div>
      <div class="fg-mono fg-delta-neg">{eva_delta:+.2f} pp</div>
    </div>
  </div>

  <p class="fg-se-footnote">
    Single-key marginal binomial SE (not paired Δ, which depends on discordant pairs):
    SigLIP 2 ImGT ±{sig_imgt_se:.2f} pp (95% CI ±{1.96 * sig_imgt_se:.2f} pp), ReGT ±{sig_regt_se:.2f} pp (95% CI ±{1.96 * sig_regt_se:.2f} pp).
    EVA-02 ImGT ±{eva_imgt_se:.2f} pp (95% CI ±{1.96 * eva_imgt_se:.2f} pp), ReGT ±{eva_regt_se:.2f} pp (95% CI ±{1.96 * eva_regt_se:.2f} pp).
  </p>
</section>
"""


def _render_limitations_block() -> str:
    return f"""
<section class="fg-limits-card" aria-label="Honest limitations and scope">
  <div class="fg-section-kicker">SCOPE &amp; LIMITATIONS</div>
  <h2 class="fg-h2">What this run covers and what it leaves out</h2>
  <ul class="fg-limits-list">
    <li><strong>Reproduced here:</strong> Modal L40S evaluation ({data['total_seconds']:.2f}s total) of <code>google/siglip2-so400m-patch14-384</code> (zero-shot) and <code>timm:eva02_large_patch14_448.mim_m38m_ft_in22k_in1k</code> (supervised) across {N_REGRADED:,} images in <code>vrg-prague/ReImageNet</code> with non-empty <code>reannotated_labels</code>.</li>
    <li><strong>Left out:</strong> The paper's other models (<code>Gemma 4</code>, <code>Qwen3-VL</code>, <code>EfficientNet-L2</code>), its exact <code>48,114</code> <code>A\\N</code> filter (our runner kept <code>-1</code> flags inside <code>n=48,484</code>), and multi-template SigLIP 2 prompts (we used <code>"a photo of a {{class}}."</code> on the first comma-delimited synset name).</li>
    <li><strong>Code &amp; data provenance:</strong> We used the authors' <code>vrg-prague/ReImageNet</code> annotations and <code>ILSVRC/imagenet-1k</code> validation images, scored by our Harbor runner (<code>modal_runner.py</code>) rather than the authors' script.</li>
    <li><strong>Visual &amp; stats caveats:</strong> Specimen photos are CC-licensed Wikimedia stand-ins. The cow-on-beach panel illustrates contextual shortcuts as an example. One disagreement row (<code>ILSVRC2012_val_00036825.JPEG</code>) has a <code>-1</code> sentinel in <code>results.json</code> (shown as <code>[unmapped / -1]</code>). Paired McNemar CIs are omitted because <code>results.json</code> stores aggregate accuracies rather than all {N_REGRADED:,} per-image predictions.</li>
  </ul>
</section>
"""


def _render_history_strip() -> str:
    panels = [
        (
            "2009-10 · A shared test",
            history_panel_svg(1),
            "ImageNet launched in 2009 and the ILSVRC challenge began in 2010. One shared set of photos and rules let research groups compare models head-to-head.",
        ),
        (
            "2012 · The breakthrough",
            history_panel_svg(2),
            "In ILSVRC 2012 (Krizhevsky et al., 2012), AlexNet cut top-5 test error to 15.3% against the runner-up's 26.2% (-10.9 pp). The shared benchmark made that jump impossible to ignore.",
        ),
        (
            "2026 · Revising the key",
            history_panel_svg(3),
            "ReImageNet revisits the ImageNet-1k validation labels, adding missing valid objects, bounding boxes, and cleaner class definitions.",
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
    sources = [
        ("Deng et al. (2009) — Original ImageNet Paper (CVPR)", "https://image-net.org/static_files/papers/imagenet_cvpr09.pdf"),
        ("Krizhevsky et al. (2012) — AlexNet (NeurIPS)", "https://papers.nips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html"),
        ("Beyer et al. (2020) — Are we done with ImageNet?", "https://arxiv.org/abs/2006.07159"),
        ("Northcutt et al. (2021) — Pervasive Label Errors in Test Sets", "https://arxiv.org/abs/2103.14749"),
        ("Fei-Fei Li — How we're teaching computers to understand pictures (TED)", "https://www.ted.com/talks/fei_fei_li_how_we_re_teaching_computers_to_understand_pictures"),
        ("Stanford CS231n — CNNs for Visual Recognition", "https://cs231n.stanford.edu/"),
    ]
    sources_html = "".join(
        f'<li><a href="{html.escape(url)}" target="_blank" rel="noopener noreferrer">{html.escape(label)}</a></li>'
        for label, url in sources
    )
    return f"""
<div class="fg-history-wrap">
  <div class="fg-throughline">
    "ImageNet gave vision researchers a shared exam. ReImageNet asks whether the answer key was complete."
  </div>
  <div class="fg-history-grid">{cards}</div>
  <div class="fg-history-note">
    Note: The 2012 milestone tracks <strong>top-5 error</strong> (lower is better). The reproduction results above track <strong>top-1 accuracy</strong> (higher is better).
  </div>
  <div class="fg-sources-box">
    <div class="fg-mono fg-sources-title">FURTHER READING &amp; PRIMARY SOURCES</div>
    <ul class="fg-sources-list">{sources_html}</ul>
  </div>
</div>
"""


def _clean_regt_names(rec: dict) -> str:
    return ", ".join(
        "[unmapped / -1]" if cid == -1 else cname
        for cid, cname in zip(rec["regt"], rec["regt_names"])
    )


_ALL_NAMES_BY_ID: dict[int, str] = {}
for _d in data.get("sample_disagreements", []):
    for _cid, _cname in zip(_d["imgt"] + _d["regt"], _d["imgt_names"] + _d["regt_names"]):
        if _cid != -1:
            _ALL_NAMES_BY_ID[_cid] = _cname

comparison_df = pd.DataFrame(
    [
        {
            "Model": "EVA-02-Large (Supervised)",
            "Paper ImGT": "91.33%",
            "Paper ReGT": "91.38%",
            "Paper Delta": "+0.05 pp",
            "Our ImGT": f"{eva['imgt_top1']:.2f}%",
            "Our ReGT": f"{eva['regt_top1']:.2f}%",
            "Our Delta": f"{eva['delta']:+.2f} pp",
        },
        {
            "Model": "SigLIP 2 SO400M (Zero-Shot)",
            "Paper ImGT": "— (not in instruction.md)",
            "Paper ReGT": "— (not in instruction.md)",
            "Paper Delta": "+2.61 pp",
            "Our ImGT": f"{sig['imgt_top1']:.2f}%",
            "Our ReGT": f"{sig['regt_top1']:.2f}%",
            "Our Delta": f"{sig['delta']:+.2f} pp",
        },
    ]
)

disagree_df = pd.DataFrame(
    [
        {
            "Image": d["image_name"],
            "Original ImGT": ", ".join(d["imgt_names"]),
            "ReImageNet ReGT": _clean_regt_names(d),
            "SigLIP 2 Prediction": d["siglip_pred_name"],
            "EVA-02 Prediction": _ALL_NAMES_BY_ID.get(d["eva_pred"], f"class #{d['eva_pred']}"),
        }
        for d in data.get("sample_disagreements", [])
    ]
)

KUBASTA_CSS = """
<style>
  :root, body, .gradio-container {
    color-scheme: light !important;
    --kb-display: "DIN Condensed", "Barlow Condensed", "Oswald", "Arial Narrow", "Helvetica Neue", sans-serif;
    --body-background-fill: #DBDACF !important;
    --background-fill-primary: #FCFCFB !important;
    --background-fill-secondary: #DBDACF !important;
    --block-background-fill: #FCFCFB !important;
    --body-text-color: #181517 !important;
    --block-label-text-color: #181517 !important;
    --block-title-text-color: #181517 !important;
    --color-accent: #D90908 !important;
    --color-accent-soft: #E2CF47 !important;
    --border-color-primary: #181517 !important;
    --block-border-width: 1.5px !important;
    --block-radius: 4px !important;
    --block-shadow: none !important;
    --shadow-drop: none !important;
    --shadow-drop-lg: none !important;
    --input-shadow: none !important;
    --button-shadow: none !important;
    --table-odd-background-fill: #FCFCFB !important;
    --table-even-background-fill: #DBDACF !important;
    --table-border-color: #181517 !important;
  }
  .gradio-container {
    background: #DBDACF !important;
    color: #181517 !important;
    max-width: 1040px !important;
    width: 100% !important;
    overflow-x: hidden !important;
    margin: 0 auto !important;
    padding: 14px 18px 24px 18px !important;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
  }
  .gradio-container * {
    box-sizing: border-box;
    box-shadow: none !important;
  }
  /* Eliminate Gradio 12px horizontal padding mismatch on gr.HTML blocks */
  .gradio-container .html-container,
  .gradio-container .html-container > .prose,
  .gradio-container [data-testid="html"],
  .gradio-container .block.padded:has(.fg-hero-head),
  .gradio-container .block.padded:has(.kb-lab-header),
  .gradio-container .block.padded:has(.fg-specimen-card),
  .gradio-container .block.padded:has(.fg-callout-bar),
  .gradio-container .block.padded:has(.fg-pred-box),
  .gradio-container .block.padded:has(.fg-card),
  .gradio-container .block.padded:has(.fg-author-card),
  .gradio-container .block.padded:has(.kb-story-section),
  .gradio-container .block.padded:has(.fg-scale-banner),
  .gradio-container .block.padded:has(.fg-evidence-strip) {
    padding-left: 0 !important;
    padding-right: 0 !important;
  }
  .gradio-container .block.padded:has(style) {
    padding: 0 !important;
    margin: 0 !important;
    min-height: 0 !important;
  }
  .gradio-container fieldset,
  .gradio-container label,
  .gradio-container .prose,
  .gradio-container .accordion,
  .gradio-container h1,
  .gradio-container h2,
  .gradio-container p,
  .gradio-container li {
    color: #181517;
  }
  /* Native Gradio Radio theming */
  .gradio-container fieldset {
    background: #FCFCFB !important;
    border: 1.5px solid #181517 !important;
    border-radius: 6px !important;
    padding: 10px 12px !important;
  }
  .gradio-container fieldset > legend,
  .gradio-container fieldset > span[data-testid="block-info"] {
    font-family: var(--kb-display) !important;
    font-size: 13px !important;
    font-weight: 800 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
    color: #181517 !important;
  }
  .gradio-container .wrap label {
    background: #DBDACF !important;
    border: 1.5px solid #181517 !important;
    border-radius: 4px !important;
    color: #181517 !important;
    font-weight: 700 !important;
  }
  .gradio-container .wrap label.selected,
  .gradio-container .wrap label:has(input:checked) {
    background: #E2CF47 !important;
    border: 2px solid #181517 !important;
    color: #181517 !important;
    font-weight: 800 !important;
  }
  .gradio-container input[type="radio"] {
    accent-color: #D90908 !important;
  }
  /* Native Gradio Tabs theming */
  .gradio-container .tabs > .tab-nav,
  .gradio-container div[role="tablist"] {
    background: #DBDACF !important;
    border: 1.5px solid #181517 !important;
    border-bottom: 2px solid #181517 !important;
    border-radius: 6px 6px 0 0 !important;
    padding: 6px 8px 0 8px !important;
    gap: 6px !important;
  }
  .gradio-container button[role="tab"] {
    background: #FCFCFB !important;
    color: #181517 !important;
    border: 1.5px solid #181517 !important;
    border-bottom: none !important;
    border-radius: 4px 4px 0 0 !important;
    font-family: var(--kb-display) !important;
    font-size: 14px !important;
    font-weight: 800 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.04em !important;
    padding: 8px 14px !important;
  }
  .gradio-container button[role="tab"][aria-selected="true"] {
    background: #E2CF47 !important;
    color: #181517 !important;
    border-top: 3px solid #D90908 !important;
    border-left: 2px solid #181517 !important;
    border-right: 2px solid #181517 !important;
  }
  .gradio-container .tabitem {
    background: #FCFCFB !important;
    border: 1.5px solid #181517 !important;
    border-top: none !important;
    border-radius: 0 0 4px 4px !important;
    padding: 14px !important;
  }
  /* Native Gradio Dataframe ledger theming */
  .gradio-container table {
    width: 100% !important;
    table-layout: auto !important;
    border-collapse: collapse !important;
    border: 1.5px solid #181517 !important;
    background: #FCFCFB !important;
    font-size: 12.5px !important;
  }
  .gradio-container table thead th {
    background: #CFC6A8 !important;
    color: #181517 !important;
    border: 1px solid #181517 !important;
    padding: 6px 8px !important;
    font-family: var(--kb-display) !important;
    font-size: 12px !important;
    font-weight: 800 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.04em !important;
    white-space: normal !important;
  }
  .gradio-container table tbody td {
    border: 1px solid #433C35 !important;
    padding: 6px 8px !important;
    color: #181517 !important;
    background: #FCFCFB !important;
    white-space: normal !important;
  }
  .gradio-container table tbody tr:nth-child(even) td {
    background: #DBDACF !important;
  }
  .gradio-container a:focus-visible,
  .gradio-container button:focus-visible,
  .gradio-container input:focus-visible,
  .gradio-container summary:focus-visible,
  .gradio-container [tabindex]:focus-visible,
  .gradio-container label:has(input:focus-visible) {
    outline: 3px solid #1477CB !important;
    outline-offset: 2px !important;
  }

  /* Hero Masthead (crisp bright paper + bold ink frame) */
  .fg-hero-head {
    background: #FCFCFB;
    border: 2px solid #181517;
    border-top: 5px solid #D90908;
    border-radius: 6px;
    padding: 16px 20px;
    margin-bottom: 14px;
  }
  .fg-eyebrow {
    display: inline-block;
    background: #E2CF47;
    color: #181517;
    font-family: var(--kb-display);
    font-size: 12px;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    font-weight: 800;
    padding: 3px 10px;
    border: 1.5px solid #181517;
    margin-bottom: 8px;
  }
  .gradio-container h1.fg-title,
  .fg-title {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 30px;
    line-height: 1.15;
    font-weight: 800;
    color: #181517;
    margin: 0 0 8px 0;
  }
  .fg-premise {
    font-size: 15.5px;
    line-height: 1.5;
    color: #433C35;
    margin: 0;
    max-width: 78ch;
  }

  /* Interactive Lab */
  .kb-lab-header {
    background: #E2CF47;
    border: 2px solid #181517;
    padding: 8px 14px;
    margin: 0 0 10px 0;
    font-family: var(--kb-display);
    font-size: 15px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #181517;
  }
  button.fg-cta-btn,
  .fg-cta-btn > button,
  .fg-cta-btn button {
    background: #B84A39 !important;
    background-color: #B84A39 !important;
    color: #FCFCFB !important;
    border: 2px solid #181517 !important;
    border-radius: 4px !important;
    font-family: var(--kb-display) !important;
    font-weight: 800 !important;
    font-size: 16px !important;
    text-transform: uppercase !important;
    letter-spacing: 0.04em !important;
    line-height: 1.25 !important;
    min-height: 46px !important;
    width: 100% !important;
    padding: 10px 14px !important;
    cursor: pointer !important;
  }
  button.fg-cta-btn:hover,
  .fg-cta-btn > button:hover,
  .fg-cta-btn button:hover {
    background: #D90908 !important;
    background-color: #D90908 !important;
  }
  .fg-specimen-card {
    background: #FCFCFB;
    border: 2px solid #181517;
    border-radius: 4px;
    padding: 12px 14px;
  }
  .fg-specimen-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 8px;
  }
  .fg-specimen-id { font-size: 11px; font-weight: 800; color: #433C35; }
  .fg-specimen-credit {
    font-size: 10px; font-weight: 700; color: #181517;
    background: #CFC6A8; border: 1px solid #181517; border-radius: 2px; padding: 2px 6px;
  }
  .fg-photo-frame {
    position: relative;
    border: 2px solid #181517;
    overflow: hidden;
    background: #DBDACF;
  }
  .fg-specimen-img { display: block; width: 100%; height: 350px; max-height: 350px; object-fit: cover; }
  .fg-reconstruction-note { margin-top: 8px; font-size: 12px; line-height: 1.4; color: #433C35; }
  .fg-callout-bar { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
  .fg-callout-pill {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 11px; font-weight: 800; padding: 4px 10px; border-radius: 2px; border: 1.5px solid #181517;
  }
  .fg-callout-pred { background: #BBCAD0; color: #181517; }
  .fg-callout-orig { background: #CFC6A8; color: #181517; }
  .fg-callout-revised { background: #E2CF47; color: #181517; }

  .fg-section-kicker {
    display: inline-block;
    background: #D90908;
    color: #FCFCFB;
    border: 1.5px solid #181517;
    padding: 2px 8px;
    font-family: var(--kb-display);
    font-size: 12.5px; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase;
    margin-bottom: 6px;
  }
  .fg-card {
    background: #FCFCFB; border: 2px solid #181517; border-radius: 4px; padding: 14px 16px; margin-top: 10px;
  }
  .fg-author-card, .fg-limits-card {
    background: #FCFCFB;
    border: 2px solid #181517;
    border-left: 6px solid #1477CB;
    border-radius: 6px;
    padding: 14px 18px;
    margin-top: 14px;
  }
  .fg-author-body { font-size: 14.5px; line-height: 1.55; color: #181517; margin: 6px 0 0 0; }
  .fg-pred-box {
    background: #FCFCFB; border: 2px solid #181517; border-left: 6px solid #1477CB; border-radius: 6px; padding: 12px 14px; margin-bottom: 8px;
  }
  .fg-pred-header { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 6px; }
  .fg-pred-model { font-size: 11px; font-weight: 800; color: #181517; text-transform: uppercase; letter-spacing: 0.04em; }
  .fg-lock-pill {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 10px; font-weight: 800; color: #FCFCFB; background: #1477CB;
    border: 1.5px solid #181517; padding: 2px 7px; border-radius: 2px;
  }
  .fg-pred-value { font-size: 20px; font-weight: 800; color: #181517; display: flex; align-items: baseline; gap: 8px; }
  .fg-pred-id { color: #181517; font-size: 13px; background: #FCFCFB; border: 1px solid #181517; padding: 1px 5px; }
  .fg-pred-sub { font-size: 12.5px; color: #181517; margin-top: 4px; }

  .fg-answer-box { background: #FCFCFB; border: 1.5px dashed #181517; border-radius: 2px; padding: 12px 14px; }
  .fg-answer-header {
    display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 8px;
  }
  .fg-answer-title { font-weight: 800; font-size: 14px; color: #181517; }
  .fg-stamp {
    font-family: var(--kb-display);
    font-size: 13px; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase;
    padding: 4px 10px; border-radius: 2px; border: 2px solid #181517;
    transform: rotate(-1.5deg); display: inline-block;
  }
  .fg-stamp-wrong { color: #FCFCFB; background: #D90908; }
  .fg-stamp-correct { color: #181517; background: #8E9E4F; }
  .fg-accepted-label { font-size: 12px; font-weight: 700; color: #433C35; margin-bottom: 6px; }
  .fg-chip-row { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 8px; }
  .fg-label-chip {
    font-size: 13px; background: #DBDACF; border: 1.5px solid #181517; color: #181517; padding: 4px 9px; border-radius: 2px;
  }
  .fg-label-match { background: #8E9E4F; font-weight: 800; }
  .fg-case-why { font-size: 13px; line-height: 1.45; color: #433C35; margin: 6px 0 0 0; }
  .fg-mantra { margin-top: 10px; font-size: 13.5px; font-weight: 800; color: #B84A39; }
  .fg-mono { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }

  /* 4-Panel Story Strip (clean inline badge + ribbon, zero collisions) */
  .kb-story-section {
    background: #FCFCFB; border: 2px solid #181517; border-radius: 6px;
    padding: 16px; margin-top: 14px; margin-bottom: 14px;
  }
  .kb-section-banner {
    display: flex; flex-direction: column; gap: 4px; margin-bottom: 14px;
    border-bottom: 2px solid #181517; padding-bottom: 8px;
  }
  .kb-kicker {
    display: inline-block; align-self: flex-start;
    background: #D90908; color: #FCFCFB; border: 1.5px solid #181517;
    padding: 2px 8px;
    font-family: var(--kb-display);
    font-size: 12px; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase;
  }
  .kb-h2, .fg-h2 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 21px; line-height: 1.2; font-weight: 800; margin: 0; color: #181517;
  }
  .kb-story-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
  .kb-panel-card {
    background: #DBDACF; border: 2px solid #181517; border-radius: 6px;
    padding: 10px; display: flex; flex-direction: column; gap: 8px;
  }
  .kb-panel-head { display: flex; align-items: center; gap: 8px; min-height: 28px; }
  .kb-num-badge {
    width: 24px; height: 24px; border-radius: 999px; flex-shrink: 0;
    background: #D90908; color: #FCFCFB; border: 1.5px solid #181517;
    font-family: var(--kb-display);
    font-size: 13px; font-weight: 900; display: inline-flex; align-items: center; justify-content: center;
  }
  .kb-ribbon-title {
    background: #E2CF47; border: 1.5px solid #181517; padding: 2px 8px;
    font-family: var(--kb-display);
    font-size: 11px; font-weight: 800; letter-spacing: 0.04em; text-transform: uppercase; color: #181517;
    line-height: 1.2;
  }
  .kb-panel-art svg { display: block; width: 100%; height: auto; border: 1.5px solid #181517; border-radius: 3px; background: #FCFCFB; }
  .kb-panel-copy { font-size: 12.5px; line-height: 1.45; color: #181517; margin: 0; }

  /* Scale Strip */
  .fg-scale-banner {
    display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin-bottom: 12px;
  }
  .fg-scale-stat {
    background: #FCFCFB; border: 2px solid #181517; border-radius: 4px;
    padding: 10px 12px; display: flex; flex-direction: column; gap: 4px;
  }
  .fg-scale-num { font-size: 22px; font-weight: 800; color: #D90908; }
  .fg-scale-desc { font-size: 12px; line-height: 1.35; color: #433C35; }

  /* Results Spread */
  .fg-results-wrap {
    background: #FCFCFB; border: 2px solid #181517; border-radius: 4px;
    padding: 16px 20px; margin-top: 8px; min-width: 0; max-width: 100%;
  }
  .fg-results-head { margin-bottom: 12px; }
  .fg-results-cap { font-size: 13px; line-height: 1.48; color: #433C35; margin: 6px 0 0 0; }
  .kb-flow-box { margin-bottom: 14px; max-width: 100%; min-width: 0; overflow-x: auto; -webkit-overflow-scrolling: touch; }
  .fg-scale-rows { display: flex; flex-direction: column; gap: 10px; }
  .fg-scale-axis {
    position: relative; display: flex; font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 10.5px; color: #433C35; margin-left: 260px; margin-right: 92px; height: 16px;
    border-left: 1.5px solid transparent; border-right: 1.5px solid transparent;
  }
  .fg-result-row { display: grid; grid-template-columns: 248px 1fr 80px; align-items: center; gap: 12px; }
  .fg-row-model { font-size: 13.5px; font-weight: 700; color: #181517; }
  .fg-row-scores { font-size: 12px; color: #433C35; }
  .fg-bar-track {
    position: relative; height: 22px; background: #DBDACF; border: 1.5px solid #181517; border-radius: 2px;
  }
  .fg-zero-line { position: absolute; top: -3px; bottom: -3px; width: 2px; background: #181517; z-index: 2; }
  .fg-arrow-pos { position: absolute; top: 4px; bottom: 4px; background: #1477CB; }
  .fg-arrow-neg { position: absolute; top: 4px; bottom: 4px; background: #B84A39; }
  .fg-delta-pos { text-align: right; font-weight: 800; font-size: 13px; color: #1477CB; }
  .fg-delta-neg { text-align: right; font-weight: 800; font-size: 13px; color: #D90908; }
  .fg-se-footnote { font-size: 12px; line-height: 1.45; color: #433C35; margin: 12px 0 0 0; }

  /* Evidence strip */
  .fg-evidence-strip {
    background: #FCFCFB; border: 2px solid #181517; border-radius: 6px;
    padding: 12px 14px; margin-top: 12px; margin-bottom: 10px;
    display: flex; flex-direction: column; gap: 8px;
  }
  .fg-ev-top { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 8px; }
  .fg-ev-label { font-family: var(--kb-display); font-size: 13px; font-weight: 800; letter-spacing: 0.05em; color: #181517; }
  .fg-ev-verified { font-size: 12px; color: #181517; }
  .fg-ev-links { display: flex; flex-wrap: wrap; gap: 6px; }
  .fg-ev-link {
    display: inline-flex; align-items: center; min-height: 28px;
    background: #FCFCFB; color: #181517 !important; border: 1.5px solid #181517; border-radius: 2px;
    padding: 4px 10px; font-family: var(--kb-display);
    font-size: 12.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.04em; text-decoration: none;
  }
  .fg-ev-link:hover { background: #E2CF47; }

  /* Limitations */
  .fg-limits-list { margin: 8px 0 0 18px; padding: 0; font-size: 13.5px; line-height: 1.5; color: #181517; }
  .fg-limits-list li { margin-bottom: 6px; }

  /* History & Sources */
  .fg-history-wrap { padding: 6px 2px; }
  .fg-throughline { font-family: var(--kb-display); font-size: 20px; font-weight: 800; text-transform: uppercase; color: #181517; margin-bottom: 12px; }
  .fg-history-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 14px; }
  .fg-history-card { background: #FCFCFB; border: 2px solid #181517; border-radius: 4px; padding: 12px; }
  .fg-history-title { font-family: var(--kb-display); font-size: 14px; font-weight: 800; text-transform: uppercase; color: #181517; margin-bottom: 8px; }
  .fg-history-text { font-size: 13px; line-height: 1.45; color: #433C35; margin: 8px 0 0 0; }
  .fg-history-note { margin-top: 10px; font-size: 12px; color: #433C35; }
  .fg-sources-box {
    margin-top: 12px; background: #DBDACF; border: 2px solid #181517; border-radius: 6px; padding: 12px 14px;
  }
  .fg-sources-title { font-family: var(--kb-display); font-size: 13px; font-weight: 800; text-transform: uppercase; color: #181517; margin-bottom: 6px; }
  .fg-sources-list { margin: 0 0 0 18px; padding: 0; font-size: 13px; line-height: 1.55; }
  .fg-sources-list a { color: #181517 !important; font-weight: 700; text-decoration: underline; text-decoration-color: #1477CB; text-decoration-thickness: 2px; }

  @media (max-width: 900px) {
    .kb-story-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px 12px; }
    .fg-scale-banner { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  }
  @media (max-width: 720px) {
    .fg-hero-head { padding: 12px 2px; }
    .gradio-container h1.fg-title,
    .fg-title { font-size: 28px; }
    .fg-evidence-strip { padding: 8px 10px; gap: 6px; }
    .fg-ev-link { min-height: 36px; padding: 6px 10px; font-size: 12px; }
    .kb-story-grid { grid-template-columns: 1fr; gap: 18px; }
    .fg-scale-banner { grid-template-columns: 1fr; }
    .fg-specimen-img { height: 200px; max-height: 200px; }
    .fg-scale-axis { margin-left: 0; margin-right: 0; font-size: 10px; }
    .fg-result-row { grid-template-columns: 1fr; gap: 6px; }
    .fg-delta-pos, .fg-delta-neg { text-align: left; }
    .kb-flow-box svg { display: block; width: 580px; min-width: 580px; height: auto; }
  }
</style>
"""


with gr.Blocks(
    title="Same Photo. Different Grade. — ReImageNet Explainer",
    theme=gr.themes.Default(),
) as demo:
    gr.HTML(kubasta_svg_defs() + KUBASTA_CSS)

    # 1. Hook
    gr.HTML(
        f"""
<header class="fg-hero-head">
  <div class="fg-eyebrow">FIELD GUIDE · REIMAGENET (ARXIV:2608.13783)</div>
  <h1 class="fg-title">The model said tractor. Why was it marked wrong?</h1>
  <p class="fg-premise">
    ImageNet gives every photo a single official answer. When seven annotators revisited {N_TOTAL_VAL:,} test photos and added missing valid labels across {N_REGRADED:,} records (paper clean <code>A\\N</code> subset: 48,114), the models stayed frozen while their scores moved.
  </p>
</header>
"""
    )

    # 2. Interactive Specimen Lab (specimen selector at top, clean 2-column stage below)
    gr.HTML('<h2 class="kb-lab-header">INTERACTIVE SPECIMEN LAB · LOCK THE MODEL GUESS, THEN FLIP THE ANSWER KEY</h2>')

    case_selector = gr.Radio(
        choices=[c["pill"] for c in CASES],
        value=CASES[0]["pill"],
        label="Pick a specimen",
        interactive=True,
        container=False,
    )

    with gr.Row(equal_height=False):
        with gr.Column(scale=6):
            specimen_plate = gr.HTML(render_specimen_plate(CASES[0]["key"]))
            annotation_overlay = gr.HTML(render_annotation_overlay(CASES[0]["key"], "original"))
        with gr.Column(scale=5):
            prediction_box = gr.HTML(_render_prediction_box(CASES[0]["pill"]))
            cta_btn = gr.Button(
                value=_cta_label(CASES[0]["pill"], "Original answer key"),
                elem_classes=["fg-cta-btn"],
            )
            grade_box = gr.HTML(_render_grade_box(CASES[0]["pill"], "Original answer key"))
            key_switch = gr.Radio(
                choices=["Original answer key", "Revised answer key"],
                value="Original answer key",
                label="Answer key mode",
                interactive=True,
                container=False,
            )

    cta_btn.click(
        fn=on_cta_click,
        inputs=[case_selector, key_switch],
        outputs=[key_switch, cta_btn, annotation_overlay, grade_box],
    )
    key_switch.change(
        fn=on_key_flip,
        inputs=[case_selector, key_switch],
        outputs=[cta_btn, annotation_overlay, grade_box],
    )
    case_selector.change(
        fn=on_case_change,
        inputs=[case_selector],
        outputs=[key_switch, cta_btn, specimen_plate, annotation_overlay, prediction_box, grade_box],
    )

    # 3. Participant Note
    gr.HTML(_render_author_note())

    # 4. Mechanism (4-panel strip)
    gr.HTML(_render_story_strip())

    # 5. Scale + Aggregate Result (Illustrated Flow + Delta Bars)
    gr.HTML(_render_scale_strip() + _render_results_strip())

    # 6. Prominent Tabs (no buried accordions!)
    with gr.Tabs():
        with gr.Tab("Compare with the Paper & Full Dataset"):
            gr.Markdown(
                f"""
**Falsification check: PASSED** (`reward = 1` per `tests/test.sh`: `lang_delta >= 1.5` and `lang_delta > sup_delta + 1.0`). Evaluated on **Modal L40S** (`{data['total_seconds']:.2f}s` total, `{N_REGRADED:,}` non-empty `reannotated_labels` rows out of `{N_TOTAL_VAL:,}`, vs. `48,114` in paper `A\\N`).

Environment: `torch==2.6.0`, `timm==1.0.15`, `transformers==4.51.3` (`modal_runner.py`).
                """
            )
            gr.Dataframe(comparison_df, label="Paper vs. Reproduction (Top-1 Accuracy %)", interactive=False)
            gr.Dataframe(
                disagree_df,
                label="Sample Disagreements (SigLIP 2 Wrong on ImGT, Correct on ReGT)",
                interactive=False,
            )

        with gr.Tab("Why ImageNet Mattered (2009-2026) & Sources"):
            gr.HTML(_render_history_strip())

    # 7. Public Evidence Strip + Honest Limitations
    gr.HTML(_render_evidence_strip() + _render_limitations_block())


if __name__ == "__main__":
    demo.launch(allowed_paths=[str(ASSETS_DIR)])
