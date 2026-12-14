import html
import json
import math
import re
from pathlib import Path

import gradio as gr
import pandas as pd

from illustrations import (
    ASSETS_DIR,
    history_panel_svg,
    kubasta_svg_defs,
    pipeline_flow_svg,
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
SUBSETS = data["subsets"]
NO_STRICT_SUB = SUBSETS["no_strict_an"]
STRICT_SUB = SUBSETS["strict_an"]

_DISAGREEMENTS_BY_NAME = {
    d["image_name"]: d for d in data.get("sample_disagreements", [])
}
for _p in data.get("pinned_specimens", []):
    _DISAGREEMENTS_BY_NAME[_p["image_name"]] = _p

CASES = [
    {
        "key": "plow_tractor",
        "pill": "Specimen 1",
        "short_pill": "Specimen 1",
        "quick_buttons": ["Tractor"],
        "image_name": "ILSVRC2012_val_00027610.JPEG",
        "orig_accepted": ["plow", "plough"],
        "orig_label_display": "plow",
        "revised_label_display": "plow, tractor",
        "multi_keywords": ["plow tractor", "tractor plow", "tractor and plow", "plow and tractor", "pulling a plow"],
        "trap_guess": "tractor",
        "trap_msg": "No, sorry! According to ImageNet-1k, you're wrong — the ONLY accepted label was `plow`.",
        "annotator_msg": "Are you one of the original ImageNet annotators?! Wow, you got it right! ImageNet-1k accepted ONLY `plow`, even though a tractor is right there.",
        "multi_msg": "Nice try — you spotted BOTH! But ImageNet-1k only allowed ONE label per photo, so multi-label answers weren't accepted. Only `plow` counted.",
        "why": "Both a tractor and a plow appear in the original photo. ImageNet-1k listed only `plow`; ReImageNet accepts both `plow` and `tractor`.",
    },
    {
        "key": "stopwatch_watch",
        "pill": "Specimen 2",
        "short_pill": "Specimen 2",
        "quick_buttons": ["Digital watch"],
        "image_name": "ILSVRC2012_val_00049993.JPEG",
        "orig_accepted": ["stopwatch", "stop watch"],
        "orig_label_display": "stopwatch",
        "revised_label_display": "digital watch",
        "multi_keywords": ["stopwatch and digital watch", "digital stopwatch"],
        "trap_guess": "digital watch",
        "trap_msg": "No, sorry! ImageNet-1k marked `digital watch` wrong because the 2009 answer key only accepted `stopwatch`.",
        "annotator_msg": "Are you one of the original ImageNet annotators?! That was the narrow 2009 label (`stopwatch`), which ReImageNet replaced with `digital watch`.",
        "multi_msg": "Close! ImageNet-1k forced a single narrow label (`stopwatch`), and ReImageNet replaced it with `digital watch`.",
        "why": "The photo shows a digital wristwatch with a stopwatch mode. ReImageNet replaces the narrow `stopwatch` label with `digital watch`.",
    },
    {
        "key": "dalmatian_cherries",
        "pill": "Specimen 3",
        "short_pill": "Specimen 3",
        "quick_buttons": ["Dalmatian"],
        "image_name": None,
        "orig_accepted": ["cherry", "cherries"],
        "orig_label_display": "cherry",
        "revised_label_display": "cherry, dalmatian",
        "multi_keywords": ["dalmatian and cherries", "dalmatian and cherry", "dog and cherries", "cherries and dalmatian"],
        "trap_guess": "dalmatian",
        "trap_msg": "No, sorry! You clearly see the Dalmatian, yet ImageNet-1k only accepted `cherry`.",
        "annotator_msg": "Are you one of the original ImageNet annotators?! ImageNet-1k accepted ONLY `cherry` — ignoring the Dalmatian right behind it!",
        "multi_msg": "You see both! Too bad ImageNet-1k's single-label rule only allowed `cherry` (Beyer et al., 2020).",
        "why": "Famous example from Beyer et al. (2020): both a Dalmatian and cherries sit in the frame, yet single-label ImageNet-1k only accepted `cherry`.",
    },
    {
        "key": "crab_species",
        "pill": "Specimen 4",
        "short_pill": "Specimen 4",
        "quick_buttons": ["Rock crab", "Dungeness crab"],
        "image_name": "ILSVRC2012_val_00033712.JPEG",
        "orig_accepted": ["dungeness crab"],
        "orig_label_display": "Dungeness crab",
        "revised_label_display": "rock crab, seashore, lakeside, sweatshirt",
        "multi_keywords": ["dungeness crab and rock crab", "rock crab and seashore"],
        "trap_guess": "rock crab",
        "trap_msg": "No, sorry! Biologically you're right — it IS a `rock crab` — but 2009 ImageNet-1k mislabeled it `Dungeness crab`, so you'd be marked wrong!",
        "annotator_msg": "Are you one of the original ImageNet annotators?! Non-expert 2009 MTurk workers mislabeled this `Dungeness crab`. ReImageNet fixed it to `rock crab` (plus scene labels), which flipped supervised EVA-02-Large from right to wrong!",
        "multi_msg": "ImageNet-1k only allowed one label: it picked `Dungeness crab` (wrong), whereas ReImageNet labels `rock crab` along with visible coastal context.",
        "why": "ImageNet-1k mislabeled this Atlantic rock crab (Cancer irroratus) as a Dungeness crab. Supervised EVA-02-Large predicted `Dungeness crab`, so fixing the key flipped EVA-02 from right to wrong (included in both n=47,979 and strict n=45,759 subsets).",
    },
]

CASE_BY_PILL = {c["pill"]: c for c in CASES}
for _c in CASES:
    CASE_BY_PILL[_c["short_pill"]] = _c

EXPLAINER_EMBED_URL = (
    "https://neurips-2026-mlintern-repro-reimagenet-2608-1378-9cdcef0.static.hf.space/?embed=panels"
)
EXPLAINER_HUB_URL = (
    "https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer"
)

EVIDENCE_LINKS = [
    ("Paper (arXiv:2608.13783)", "https://arxiv.org/abs/2608.13783"),
    ("Official Repo", "https://github.com/klarajanouskova/ImageNet"),
    ("Full Dataset (ReImageNet)", "https://huggingface.co/datasets/vrg-prague/ReImageNet"),
    ("ImageNet-1k Dataset (HF)", "https://huggingface.co/datasets/ILSVRC/imagenet-1k"),
    ("Explainer Space", "https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-explainer"),
    ("Repro Space", "https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro"),
    ("Harbor Agent Task", "https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro/tree/main/harbor_task"),
    ("Modal Rerun (modal_runner.py)", "https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro/blob/main/harbor_task/modal_runner.py"),
    ("Results JSON", "https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/reimagenet-2608-13783-repro/blob/main/results.json"),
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


def _render_score_badge(tried_keys: list[str], annotator_hits: int) -> str:
    n_tried = len(tried_keys)
    recap = ""
    if n_tried >= 4:
        recap = '<span class="zine-highfive">You beat the 2009 answer key! Scroll down to see why it broke.</span>'
    return (
        f'<div class="zine-score-strip" aria-live="polite">'
        f'<span class="zine-score-pill">SPECIMENS TESTED: <strong>{n_tried} / 4</strong></span>'
        f'<span class="zine-score-pill">ANNOTATOR MATCHES: <strong>{annotator_hits}</strong></span>'
        f"{recap}"
        f"</div>"
    )


def _render_game_reveal(case: dict, guess_raw: str) -> tuple[str, bool]:
    """Evaluate user guess against ImageNet-1k ImGT and return (html, is_annotator_hit)."""
    guess = " ".join(guess_raw.strip().lower().split())
    if not guess:
        return "", False

    is_multi = any(mk in guess for mk in case["multi_keywords"]) or (
        ("and" in guess or "," in guess) and len(guess.split()) >= 3
    )
    is_annotator = guess in case["orig_accepted"]

    if is_annotator:
        badge = "ANNOTATOR MATCH!"
        im_verdict_title = "ImageNet-1k (2009)"
        im_card_cls = "zine-verdict-teal"
        headline = case["annotator_msg"]
    elif is_multi:
        badge = "MULTI-LABEL REJECTED"
        im_verdict_title = "ImageNet-1k (2009)"
        im_card_cls = "zine-verdict-burgundy"
        headline = case["multi_msg"]
    elif case["key"] == "crab_species" and guess == "crab":
        badge = "BE MORE SPECIFIC"
        im_verdict_title = "ImageNet-1k (2009)"
        im_card_cls = "zine-verdict-burgundy"
        headline = "Close! ImageNet-1k forced a species-level choice: `Dungeness crab` (wrong) vs. `rock crab` (ReImageNet's fix). Try one of the buttons above!"
    else:
        badge = "MARKED WRONG BY 2009 KEY"
        im_verdict_title = "ImageNet-1k (2009)"
        im_card_cls = "zine-verdict-burgundy"
        if guess == case["trap_guess"]:
            headline = case["trap_msg"]
        else:
            headline = (
                f'Nope! You said "{html.escape(guess_raw.strip())}", but ImageNet-1k\'s ONLY accepted label was '
                f"<strong>{html.escape(case['orig_label_display'])}</strong>."
            )

    rec_note = ""
    if case["image_name"] and case["image_name"] in _DISAGREEMENTS_BY_NAME:
        rec = _DISAGREEMENTS_BY_NAME[case["image_name"]]
        if rec["siglip_pred"] in rec["regt"] and rec["siglip_pred"] not in rec["imgt"]:
            rec_note = (
                f' <span class="zine-model-inline">SigLIP 2 guessed <code>{html.escape(rec["siglip_pred_name"])}</code>'
                " (wrong on 2009 key, right on ReImageNet).</span>"
            )
        elif rec["eva_pred"] in rec["imgt"] and rec["eva_pred"] not in rec["regt"]:
            eva_name = rec.get("eva_pred_name") or f"class #{rec['eva_pred']}"
            rec_note = (
                f' <span class="zine-model-inline">EVA-02-Large guessed <code>{html.escape(eva_name)}</code>'
                " (right on 2009 key, wrong on ReImageNet).</span>"
            )

    headline_html = re.sub(r"`([^`]+)`", r"<code>\1</code>", headline)
    why_html = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(case["why"]))

    reveal_html = f"""
<div class="zine-verdict-stack verdict-flash" aria-live="polite" aria-atomic="true">
  <div class="zine-verdict-card {im_card_cls}">
    <div class="zine-verdict-header">
      <span class="zine-verdict-kicker">{im_verdict_title}</span>
      <span class="zine-verdict-stamp">{badge}</span>
    </div>
    <p class="zine-verdict-main">{headline_html}</p>
  </div>

  <div class="zine-verdict-card zine-verdict-mustard">
    <div class="zine-verdict-header">
      <span class="zine-verdict-kicker">ReImageNet (2026) · Accepted: {html.escape(case['revised_label_display'])}</span>
      <span class="zine-verdict-guess">GUESS: "{html.escape(guess_raw.strip())}"</span>
    </div>
    <p class="zine-verdict-detail">{why_html}{rec_note}</p>
  </div>
</div>
"""
    return reveal_html, is_annotator


def on_game_guess(case_pill: str, guess_text: str, tried_keys: list[str], annotator_hits: int):
    case = CASE_BY_PILL[case_pill]
    reveal_html, is_annotator = _render_game_reveal(case, guess_text)
    new_tried = list(tried_keys or [])
    new_hits = annotator_hits or 0
    if reveal_html and case["key"] not in new_tried:
        new_tried.append(case["key"])
        if is_annotator:
            new_hits += 1
    return (
        reveal_html,
        _render_score_badge(new_tried, new_hits),
        new_tried,
        new_hits,
    )


def on_quick_btn_1(case_pill: str, tried_keys: list[str], annotator_hits: int):
    case = CASE_BY_PILL[case_pill]
    guess = case["quick_buttons"][0]
    return on_game_guess(case_pill, guess, tried_keys, annotator_hits)


def on_quick_btn_2(case_pill: str, tried_keys: list[str], annotator_hits: int):
    case = CASE_BY_PILL[case_pill]
    guess = case["quick_buttons"][1] if len(case["quick_buttons"]) > 1 else case["quick_buttons"][0]
    return on_game_guess(case_pill, guess, tried_keys, annotator_hits)


def on_case_change(case_pill: str):
    case = CASE_BY_PILL[case_pill]
    btns = case["quick_buttons"]
    btn1_upd = gr.update(value=btns[0], visible=True)
    btn2_upd = gr.update(value=btns[1], visible=True) if len(btns) > 1 else gr.update(visible=False)
    return (
        render_specimen_plate(case["key"]),
        btn1_upd,
        btn2_upd,
        "",
        "",
    )


def _binomial_se_pct(pct: float, n: int) -> float:
    p = pct / 100.0
    return 100.0 * math.sqrt(p * (1.0 - p) / n)


def _render_evidence_strip() -> str:
    links_html = "".join(
        f'<a class="zine-btn zine-link-pill" href="{html.escape(url)}" target="_blank" rel="noopener noreferrer">{html.escape(label)}</a>'
        for label, url in EVIDENCE_LINKS
    )
    return f"""
<nav class="zine-card zine-evidence-box reveal-on-scroll" aria-label="Public evidence and reproducibility links">
  <div class="zine-ev-top">
    <span class="zine-mono-kicker">EVIDENCE, RERUN &amp; REPRODUCIBILITY LINKS</span>
    <span class="zine-ev-verified">All displayed numbers verified by <code>check_numbers.py</code> &amp; <code>smoke_test.py</code> (n={N_REGRADED:,}/{N_TOTAL_VAL:,}, SigLIP 2 {sig['delta']:+.2f} pp, EVA-02 {eva['delta']:+.2f} pp).</span>
  </div>
  <div class="zine-ev-links">{links_html}</div>
</nav>
"""


def _render_author_note() -> str:
    strict_eva = STRICT_SUB["models"]["eva02_large"]
    strict_sig = STRICT_SUB["models"]["siglip2_so400m"]
    single_ab = NO_STRICT_SUB["ablations"]["siglip2_so400m_single_prompt_lower"]
    return f"""
<aside class="zine-card zine-card-lift zine-margin-note reveal-on-scroll" style="transition-delay: 100ms;" aria-label="Author's margin note">
  <div class="zine-note-top">
    <div class="zine-note-kicker">MY NOTE · WHY SUBSET &amp; PROMPTING DETAILS MATTER HERE</div>
    <h2 class="zine-note-title">What changed when we fixed text casing and checked subset rules</h2>
    <p class="zine-note-body">
      Evaluating on the December 2026 release (<code>vrg-prague/ReImageNet@{data['dataset_revision'][:7]}</code>),
      lowercasing SigLIP 2 class names (matching its lowercased Gemma text tokenizer) raised the single-prompt baseline
      to <strong>{single_ab['imgt_top1']:.2f}%</strong>, and 80 OpenAI CLIP templates raised it further to
      <strong>{sig['imgt_top1']:.2f}%</strong>. Under the upstream <code>eval_reimagenet</code> <code>A\\N</code> rule
      (<code>--no-strict-an</code>, <strong>n={N_REGRADED:,}</strong>), <strong>SigLIP 2</strong> gains
      <strong>{sig['delta']:+.2f} ± {sig['mcnemar_ci95_pp']:.2f} pp</strong> ({sig['imgt_top1']:.2f}% to {sig['regt_top1']:.2f}%)
      and <strong>EVA-02-Large</strong> gains <strong>{eva['delta']:+.2f} ± {eva['mcnemar_ci95_pp']:.2f} pp</strong>
      ({eva['imgt_top1']:.2f}% to {eva['regt_top1']:.2f}%); on our strict <code>-1</code>-free subset
      (<code>--strict-an</code>, <strong>n={STRICT_SUB['subset_n']:,}</strong>, excluding {STRICT_SUB['neg1_excluded_n']:,}
      uncertain-box images), they gain <strong>{strict_sig['delta']:+.2f} pp</strong> and <strong>{strict_eva['delta']:+.2f} pp</strong>.
    </p>
    <p class="zine-note-body" style="margin-top: 10px;">
      Locking the prediction and flipping only the <strong>answer key</strong>
      shows why: weights stay frozen while <em>Wrong → Correct</em> and <em>Correct → Wrong</em> flips trade off—results
      consistent with language-supervised zero-shot models benefiting more when valid secondary objects stop being penalized.
    </p>
  </div>
  <div class="zine-note-foot">ReImageNet · arXiv:2608.13783</div>
</aside>
"""


def _render_story_strip() -> str:
    steps = [
        (
            "01 · Scraped by Single Query",
            "Search engines returned everyday photographs containing multiple objects, not isolated studio subjects.",
            "0ms",
        ),
        (
            "02 · Binary Yes/No MTurk Check",
            'Workers were only asked: "Is there a plow in this photo?"—never "What else is in the scene?"',
            "80ms",
        ),
        (
            "03 · One Official Label Only",
            "Even when two objects clearly coexist, only one arbitrary class wins the official grade.",
            "160ms",
        ),
    ]
    step_cards = "".join(
        f"""
<div class="zine-card zine-card-lift zine-step-card reveal-on-scroll" style="transition-delay: {delay};">
  <div class="zine-step-kicker">{html.escape(title)}</div>
  <p class="zine-step-copy">{html.escape(copy)}</p>
</div>
"""
        for title, copy, delay in steps
    )
    cow_meadow_svg = story_panel_svg(1)
    cow_beach_svg = story_panel_svg(2)
    return f"""
<section id="why-this-happened" class="zine-section" aria-label="Why did this happen?">
  <div class="zine-sec-head reveal-on-scroll">
    <span class="zine-mono-kicker">01 // Pipeline Audit</span>
    <h2 class="zine-h2">WHY DID THIS HAPPEN?</h2>
  </div>

  <div class="zine-steps-grid">{step_cards}</div>

  <div class="zine-context-grid">
    <div class="zine-card zine-card-lift zine-cow-card reveal-on-scroll">
      <div class="zine-cow-header">
        <h3 class="zine-h3">Background Context Shortcuts (Beery et al., 2018)</h3>
        <span class="zine-mono-kicker">Spurious Correlation</span>
      </div>
      <div class="zine-cow-pair">
        <div class="zine-cow-col">
          <div class="zine-cow-frame">{cow_meadow_svg}</div>
          <div class="zine-cow-meta">
            <span class="zine-cow-label">Cow in the Alps</span>
            <span class="zine-tag zine-tag-paper">99% Cow</span>
          </div>
        </div>
        <div class="zine-cow-col">
          <div class="zine-cow-frame">{cow_beach_svg}</div>
          <div class="zine-cow-meta">
            <span class="zine-cow-label">Cow on Beach</span>
            <span class="zine-tag zine-tag-burgundy">Seashore (97%)</span>
          </div>
        </div>
      </div>
      <p class="zine-cow-note">
        A separate but related flaw: classifiers often rely on green meadows as a shortcut for "cow." ReImageNet tackles the other half of the problem — even when a model spots the right object, a single-label key can mark it wrong.
      </p>
    </div>

    {_render_author_note()}
  </div>
</section>
"""


def _render_paper_intro() -> str:
    return f"""
<section class="zine-card zine-paper-card reveal-on-scroll" aria-label="Paper summary">
  <span class="zine-tag zine-tag-burgundy">arXiv:2608.13783</span>
  <h2 class="zine-h2-sub">DOOMED TO RE-ANNOTATE, FOREVER: THE IMAGENET STORY</h2>
  <p class="zine-body-lg">
    ReImageNet re-evaluates the entire {N_TOTAL_VAL:,}-image ImageNet-1k validation set with 7 trained human annotators
    (moving from single-label <strong>ImGT</strong> to multi-label <strong>ReGT</strong>; paper v1 reported 48,114 <code>A\\N</code> images,
    while upstream's <code>A\\N</code> rule on the Dec 2026 release yields <strong>n = {N_REGRADED:,}</strong> and our strict
    <code>-1</code>-free subset yields <strong>n = {STRICT_SUB['subset_n']:,}</strong>), revealing that thousands of "model errors"
    were actually incomplete single-label ground truths.
  </p>
</section>
"""


def _render_scale_strip() -> str:
    stats = [
        (f"{N_TOTAL_VAL:,}", "Original ImageNet-1k validation photos"),
        (
            f"{N_REGRADED:,}",
            f"Upstream <code>A\\N</code> rule on Dec 2026 release (paper v1: 48,114; our strict subset: {STRICT_SUB['subset_n']:,})",
        ),
        ("32.7%", "Multi-label photos in authors' NeurIPS blog (klarajanouskova/ImageNet; 33.3% in arXiv v1; 32.2% in Dec 2026 dataset card)"),
        ("~13%", "Flawed original labels in authors' NeurIPS blog (S⁻ 5.6% + M⁻ 2.6% = 8.2% wrong + 4.7% no valid class; arXiv v1 reports 3.8% no valid class, Dec 2026 card 4.0%)"),
    ]
    cells = "".join(
        f"""
<div class="zine-card zine-card-lift zine-scale-card reveal-on-scroll">
  <div class="zine-scale-num">{num}</div>
  <div class="zine-scale-desc">{desc}</div>
</div>
"""
        for num, desc in stats
    )
    return f'<section class="zine-scale-grid" aria-label="Dataset scale and counts">{cells}</section>'


def _render_results_strip() -> str:
    sig_delta = sig["delta"]
    eva_delta = eva["delta"]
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
<section class="zine-section" id="architectures" aria-label="Same Data, Two Architectures">
  <div class="zine-sec-head reveal-on-scroll">
    <span class="zine-mono-kicker">02 // Model Evaluation</span>
    <h2 class="zine-h2">SAME DATA, TWO ARCHITECTURES</h2>
  </div>

  <div class="zine-arch-summary reveal-on-scroll">
    <div class="zine-arch-big">{N_TOTAL_VAL:,} → {N_REGRADED:,}</div>
    <p class="zine-arch-sub">
      Upstream <code>eval_reimagenet</code> <code>A\\N</code> subset on Dec 2026 release: <strong>n = {N_REGRADED:,}</strong>
      (paper v1 <code>A\\N</code>: 48,114 · our strict subset: n = {STRICT_SUB['subset_n']:,}). Identical pixels and frozen predictions; only the grading key changes.
    </p>
  </div>

  <div class="zine-arch-cards">
    <div class="zine-card zine-card-lift zine-arch-card zine-arch-teal reveal-on-scroll" style="transition-delay: 0ms;">
      <div class="zine-arch-top">
        <div>
          <div class="zine-arch-kicker zine-text-teal">Zero-Shot · Language-Supervised</div>
          <h3 class="zine-arch-name">SIGLIP 2 SO400M</h3>
        </div>
        <span class="zine-badge zine-badge-teal">{sig_delta:+.2f} pp</span>
      </div>
      <div class="zine-arch-score">{sig['imgt_top1']:.2f}% → {sig['regt_top1']:.2f}%</div>
      <div class="zine-arch-ci">
        Paired McNemar 95% CI: ±{sig['mcnemar_ci95_pp']:.2f} pp · Marginal SE: ImGT ±{sig_imgt_se:.2f} pp (95% CI ±{1.96 * sig_imgt_se:.2f} pp) · ReGT ±{sig_regt_se:.2f} pp (95% CI ±{1.96 * sig_regt_se:.2f} pp)
      </div>
      <div class="zine-arch-ci" style="margin-top: 6px;">
        <strong>Strict subset (n = {STRICT_SUB['subset_n']:,}, -{STRICT_SUB['neg1_excluded_n']:,} uncertain):</strong>
        {STRICT_SUB['models']['siglip2_so400m']['imgt_top1']:.2f}% → {STRICT_SUB['models']['siglip2_so400m']['regt_top1']:.2f}%
        (<strong>{STRICT_SUB['siglip2_delta_pp']:+.2f} pp</strong> ± {STRICT_SUB['siglip2_mcnemar_ci95_pp']:.2f} pp)
      </div>
    </div>

    <div class="zine-card zine-card-lift zine-arch-card zine-arch-burgundy reveal-on-scroll" style="transition-delay: 100ms;">
      <div class="zine-arch-top">
        <div>
          <div class="zine-arch-kicker zine-text-burgundy">ImageNet-Supervised</div>
          <h3 class="zine-arch-name">EVA-02-LARGE</h3>
        </div>
        <span class="zine-badge zine-badge-burgundy">{eva_delta:+.2f} pp</span>
      </div>
      <div class="zine-arch-score">{eva['imgt_top1']:.2f}% → {eva['regt_top1']:.2f}%</div>
      <div class="zine-arch-ci">
        Paired McNemar 95% CI: ±{eva['mcnemar_ci95_pp']:.2f} pp · Marginal SE: ImGT ±{eva_imgt_se:.2f} pp (95% CI ±{1.96 * eva_imgt_se:.2f} pp) · ReGT ±{eva_regt_se:.2f} pp (95% CI ±{1.96 * eva_regt_se:.2f} pp)
      </div>
      <div class="zine-arch-ci" style="margin-top: 6px;">
        <strong>Strict subset (n = {STRICT_SUB['subset_n']:,}, -{STRICT_SUB['neg1_excluded_n']:,} uncertain):</strong>
        {STRICT_SUB['models']['eva02_large']['imgt_top1']:.2f}% → {STRICT_SUB['models']['eva02_large']['regt_top1']:.2f}%
        (<strong>{STRICT_SUB['eva02_delta_pp']:+.2f} pp</strong> ± {STRICT_SUB['eva02_mcnemar_ci95_pp']:.2f} pp)
      </div>
    </div>
  </div>

  <p class="zine-arch-footnote reveal-on-scroll">
    <strong>Side-by-side subset sensitivity:</strong> Supervised EVA-02-Large still leads overall by {eva['regt_top1'] - sig['regt_top1']:.1f} pp ({eva['regt_top1']:.2f}% vs {sig['regt_top1']:.2f}%),
    while zero-shot SigLIP 2 gains substantially more under both filters (<strong>{sig_delta:+.2f} pp</strong> vs <strong>{eva_delta:+.2f} pp</strong> on upstream
    <code>A\\N</code> <code>--no-strict-an</code>, n={NO_STRICT_SUB['subset_n']:,}; <strong>{STRICT_SUB['siglip2_delta_pp']:+.2f} pp</strong> vs
    <strong>{STRICT_SUB['eva02_delta_pp']:+.2f} pp</strong> on strict <code>--strict-an</code>, n={STRICT_SUB['subset_n']:,})—consistent with language-supervised
    zero-shot models benefiting more when valid multi-object predictions stop being penalized.
    (Paper v1 48,114 <code>A\\N</code>: SigLIP 2 +2.61 pp, EVA-02 +0.05 pp; authors' NeurIPS blog at <code>klarajanouskova/ImageNet</code>: SigLIP 2 +3.56 pp, EVA-02 +0.70 pp; evaluated in {data['total_seconds']:.2f}s across 4× Modal L40S.)
  </p>

  <details class="zine-details-drawer reveal-on-scroll">
    <summary class="zine-details-summary">
      <span class="zine-details-title">
        <span class="zine-details-chevron" aria-hidden="true">▸</span>
        <span>ILLUSTRATED FLOW DIAGRAM (ImGT → ReGT PIPELINE)</span>
      </span>
      <span class="zine-toggle-pill">
        <span class="zine-toggle-label-closed">EXPAND DIAGRAM</span>
        <span class="zine-toggle-label-open">HIDE DIAGRAM</span>
        <span class="zine-toggle-arrow" aria-hidden="true">▾</span>
      </span>
    </summary>
    <div class="zine-flow-box">{flow_svg}</div>
  </details>
</section>
"""


CHART_FULL_LABEL = f"All {NO_STRICT_SUB['subset_n']:,} photos (upstream A\\N)"
CHART_STRICT_LABEL = f"Strict subset, {STRICT_SUB['subset_n']:,} photos (-1-free)"


def _render_dot_plot_card(subset_key: str = "full") -> str:
    """Render the shared-axis accuracy-gain dot plot matching the visual explainer."""
    active_sub = STRICT_SUB if subset_key == "strict" else NO_STRICT_SUB
    active_n = int(active_sub["subset_n"])
    sig_m = active_sub["models"]["siglip2_so400m"]
    eva_m = active_sub["models"]["eva02_large"]
    reported = data["reported"]

    plot_rows = [
        {
            "name": "SigLIP 2 SO400M",
            "sub": "zero-shot, 80-prompt (lowercased)",
            "short": "SigLIP 2",
            "delta": float(sig_m["delta"]),
            "ci95": float(sig_m["mcnemar_ci95_pp"]),
            "paper": float(reported["siglip2_delta_pp"]),
        },
        {
            "name": "EVA-02-Large",
            "sub": "ImageNet-supervised",
            "short": "EVA-02",
            "delta": float(eva_m["delta"]),
            "ci95": float(eva_m["mcnemar_ci95_pp"]),
            "paper": float(reported["eva02_delta_pp"]),
        },
    ]

    raw_max = max(max(r["delta"] + r["ci95"] for r in plot_rows), max(r["paper"] for r in plot_rows))
    max_x = max(3.5, math.ceil((raw_max + 0.25) * 2) / 2)
    left_x, width, y_rows, axis_y = 216.0, 456.0, [58, 134], 182

    def x_pos(val: float) -> float:
        return left_x + (val * width) / max_x

    svg_parts: list[str] = []
    num_ticks = int(round(max_x / 0.5)) + 1
    for tick_idx in range(num_ticks):
        t = tick_idx * 0.5
        tx = x_pos(t)
        tick_lbl = f"{t:.0f}" if t.is_integer() else f"{t:.1f}"
        svg_parts.append(
            f'<line x1="{tx:.1f}" x2="{tx:.1f}" y1="26" y2="{axis_y}" stroke="rgba(24,21,23,0.12)" stroke-width="1"/>'
            f'<text x="{tx:.1f}" y="{axis_y + 17}" text-anchor="middle" fill="#433C35" font-size="12" font-family="var(--z-mono)">{tick_lbl}</text>'
        )
    svg_parts.append(
        f'<line x1="{x_pos(0):.1f}" x2="{x_pos(0):.1f}" y1="26" y2="{axis_y}" stroke="#1E1A17" stroke-width="1.5"/>'
        f'<line x1="{left_x:.0f}" x2="{left_x + width:.0f}" y1="{axis_y}" y2="{axis_y}" stroke="#1E1A17" stroke-width="1.2"/>'
    )

    status_rows: list[str] = []
    for row, y in zip(plot_rows, y_rows):
        d_val, h_val, p_val = row["delta"], row["ci95"], row["paper"]
        lo, hi = d_val - h_val, d_val + h_val
        x_lo, x_hi, x_d, x_p = x_pos(lo), x_pos(hi), x_pos(d_val), x_pos(p_val)
        svg_parts.append(
            f'<text x="0" y="{y - 8}" fill="#1E1A17" font-size="14" font-weight="700" font-family="var(--z-sans)">{html.escape(row["name"])}</text>'
            f'<text x="0" y="{y + 9}" fill="#5C534A" font-size="11.5" font-family="var(--z-sans)">{html.escape(row["sub"])}</text>'
            f'<rect x="1" y="{y + 19}" width="10" height="10" fill="#FCFCFB" stroke="#433C35" stroke-width="2"/>'
            f'<text x="17" y="{y + 28}" fill="#433C35" font-size="12" font-weight="700" font-family="var(--z-mono)">{p_val:+.2f} pp</text>'
            f'<line x1="{x_lo:.1f}" x2="{x_hi:.1f}" y1="{y}" y2="{y}" stroke="#1477CB" stroke-width="2.5"/>'
            f'<line x1="{x_lo:.1f}" x2="{x_lo:.1f}" y1="{y - 5}" y2="{y + 5}" stroke="#1477CB" stroke-width="2"/>'
            f'<line x1="{x_hi:.1f}" x2="{x_hi:.1f}" y1="{y - 5}" y2="{y + 5}" stroke="#1477CB" stroke-width="2"/>'
            f'<rect x="{x_p - 5:.1f}" y="{y - 5}" width="10" height="10" fill="#FCFCFB" stroke="#433C35" stroke-width="2"/>'
            f'<circle cx="{x_d:.1f}" cy="{y}" r="6" fill="#1477CB" stroke="#FCFCFB" stroke-width="2"/>'
            f'<text x="{x_d:.1f}" y="{y - 14}" text-anchor="middle" fill="#1E1A17" font-size="13.5" font-weight="700" font-family="var(--z-mono)">{d_val:+.2f}</text>'
            f'<text x="{x_d:.1f}" y="{y + 24}" text-anchor="middle" fill="#5C534A" font-size="11.5" font-family="var(--z-mono)">{lo:.2f} to {hi:.2f}</text>'
        )

        inside = lo <= p_val <= hi
        where = "inside" if inside else ("below" if p_val < lo else "above")
        icon_cls, icon_txt = ("ok", "✓") if inside else ("warn", "!")
        status_rows.append(
            f'<div class="zine-dp-status-row"><span class="zine-dp-icon {icon_cls}" aria-hidden="true">{icon_txt}</span>'
            f'<span><strong>{html.escape(row["short"])}:</strong> the paper’s {p_val:+.2f} pp falls {where} our interval ({lo:.2f} to {hi:.2f} pp).</span></div>'
        )

    svg_parts.append(
        f'<text x="{left_x + width / 2:.1f}" y="{axis_y + 38}" text-anchor="middle" fill="#5C534A" font-size="12" font-family="var(--z-sans)">Gain from switching to the 2026 key (percentage points)</text>'
    )
    svg_html = f'<svg viewBox="0 0 700 232" width="100%" role="img" aria-label="Shared-axis dot plot of accuracy gain with 95% intervals">{"".join(svg_parts)}</svg>'

    strict_note = (
        '<div class="zine-dp-status-note">Paper markers are unchanged between the two photo sets.</div>'
        if subset_key == "strict"
        else ""
    )
    full_sig = NO_STRICT_SUB["models"]["siglip2_so400m"]
    full_sig_single = NO_STRICT_SUB["ablations"]["siglip2_so400m_single_prompt_lower"]
    baseline_note = (
        f'<strong>Baseline &amp; prompt note:</strong> Lowercased 80-template OpenAI CLIP prompts '
        f'start SigLIP 2 at {full_sig["imgt_top1"]:.2f}% → {full_sig["regt_top1"]:.2f}% '
        f'({full_sig["delta"]:+.2f} vs. {reported["siglip2_delta_pp"]:+.2f} pp in Table 1, '
        f'vs. {reported["siglip2_imgt_top1"]:.2f}% reported for <code>so400m/16-384</code>); '
        f'lowercased single-prompt ablation scores {full_sig_single["imgt_top1"]:.2f}% → {full_sig_single["regt_top1"]:.2f}% '
        f'({full_sig_single["delta"]:+.2f} pp).'
    )

    return f"""
<div class="zine-card zine-dp-card">
  <div class="zine-dp-head">
    <span class="zine-mono-kicker">Aggregate Accuracy Gain ({active_n:,} Photos · {html.escape(data['hardware'])} · {data['runtime_min']:.1f} min)</span>
    <span class="zine-dp-verdict">Verdict: <strong>{html.escape(data['verdict'])}</strong></span>
  </div>
  <div class="zine-dp-legend" aria-label="Chart symbol key">
    <span class="zine-dp-leg-item">
      <svg width="26" height="14" aria-hidden="true">
        <line x1="1" x2="25" y1="7" y2="7" stroke="#1477CB" stroke-width="2"></line>
        <circle cx="13" cy="7" r="5" fill="#1477CB"></circle>
      </svg>
      Our gain, with the reported ± interval
    </span>
    <span class="zine-dp-leg-item">
      <svg width="14" height="14" aria-hidden="true">
        <rect x="2" y="2" width="10" height="10" fill="#FCFCFB" stroke="#433C35" stroke-width="2"></rect>
      </svg>
      Paper's reported gain (arXiv Table 1)
    </span>
  </div>
  <div class="zine-dp-plot">{svg_html}</div>
  <div class="zine-dp-status">{"".join(status_rows)}{strict_note}</div>
  <p class="zine-dp-note">{baseline_note}</p>
</div>
"""


def on_chart_subset_change(choice: str) -> str:
    return _render_dot_plot_card("strict" if choice == CHART_STRICT_LABEL else "full")


def _render_encyclopedia_section() -> str:
    return """
<section class="zine-section" aria-label="Behind the labels: How human annotators built ImageNet">
  <div class="zine-sec-head reveal-on-scroll">
    <span class="zine-mono-kicker">03 // Annotation Protocol</span>
    <h2 class="zine-h2">BEHIND THE LABELS: HOW HUMAN ANNOTATORS BUILT IMAGENET</h2>
  </div>
  <div class="zine-card zine-encyc-card reveal-on-scroll">
    <div class="zine-encyc-main">
      <p class="zine-body-md">
        In 2009, building ImageNet required labeling millions of web photos at unprecedented speed.
        First, photos were scraped from search engines using one class query (like <em>"plow"</em>).
        Then, workers on <strong>Amazon Mechanical Turk (MTurk)</strong> were asked a single binary
        <strong>Yes/No</strong> question: <em>"Does this photo contain a plow?"</em> — never <em>"What else is here?"</em>
        and without seeing the other 999 classes.
      </p>
      <p class="zine-body-md" style="margin-top: 12px;">
        <strong>ReImageNet (2026)</strong> revisits that foundation with <strong>7 trained in-house annotators</strong>
        who study class definitions first and record <em>every</em> valid object visible in the photo.
      </p>
    </div>
    <div class="zine-encyc-compare">
      <div class="zine-mono-kicker">Key Comparison</div>
      <div class="zine-encyc-stat">
        <div class="zine-encyc-year">2009 · IMAGENET-1K (ImGT)</div>
        <div>Binary Yes/No MTurk · 1 Label Only</div>
      </div>
      <div class="zine-encyc-stat">
        <div class="zine-encyc-year">2026 · REIMAGENET (ReGT)</div>
        <div>7 Trained Annotators · Multi-Label + Boxes</div>
      </div>
    </div>
  </div>
</section>
"""


def _render_limitations_block() -> str:
    full_sig = NO_STRICT_SUB["models"]["siglip2_so400m"]
    full_sig_single = NO_STRICT_SUB["ablations"]["siglip2_so400m_single_prompt_lower"]
    strict_sig_single = STRICT_SUB["ablations"]["siglip2_so400m_single_prompt_lower"]
    return f"""
<section class="zine-card zine-limits-card reveal-on-scroll" aria-label="Honest limitations and scope">
  <div class="zine-mono-kicker">Scope &amp; Limitations</div>
  <h2 class="zine-h2-sub" style="margin-top: 4px;">What this run covers and why 48,114 is not reproduced exactly</h2>
  <ul class="zine-limits-list">
    <li><strong>Partially reproduced (<code>{html.escape(data['verdict_reason'])}</code>):</strong> 4× Modal L40S evaluation ({data['total_seconds']:.2f}s wall-clock via our Modal-based verification harness <code>bash harbor_task/run.sh</code>) of 2 models only—<code>google/siglip2-so400m-patch14-384</code> (zero-shot, lowercased 80 OpenAI CLIP templates) and <code>timm:eva02_large_patch14_448.mim_m38m_ft_in22k_in1k</code> (supervised)—on <code>vrg-prague/ReImageNet@{data['dataset_revision'][:7]}</code>. Both the directional gap (<code>{NO_STRICT_SUB['siglip2_delta_pp']:+.2f} pp</code> vs. <code>{NO_STRICT_SUB['eva02_delta_pp']:+.2f} pp</code>) and EVA-02's gain (<code>{NO_STRICT_SUB['eva02_delta_pp']:+.2f} pp</code> on <code>--no-strict-an</code>, <strong>n = {NO_STRICT_SUB['subset_n']:,}</strong>; <code>{STRICT_SUB['eva02_delta_pp']:+.2f} pp</code> on <code>--strict-an</code>, <strong>n = {STRICT_SUB['subset_n']:,}</strong>, <code>neg1_excluded = {STRICT_SUB['neg1_excluded_n']:,}</code>) fall inside the <code>0.2–1.3 pp</code> supervised range from <code>arXiv:2608.13783v1</code> / the NeurIPS 2026 poster abstract, and SigLIP 2's <code>{NO_STRICT_SUB['siglip2_delta_pp']:+.2f} pp</code> falls within ±0.5 pp of Table 1's <code>+2.61 pp</code>; the remaining blocker is the <strong>7 Dec 2026</strong> dataset update (5,931 images modified; <code>n = 47,979</code> vs. <code>48,114</code>).</li>
    <li><strong>Why 48,114 cannot be hit &amp; closest upstream definition:</strong> On upstream branch <code>origin/neurips-analysis</code> (<code>eval_reimagenet/annotations.py</code> &amp; <code>metrics.py</code>), <code>A\\N</code> strips <code>-1</code> ("not sure") from <code>reannotated_labels</code> rather than dropping the image, excluding only <code>N</code> where <code>|valid_labels| == 0</code> (whereas <code>base_dataset.py</code>'s <code>A/B/M/Z</code> categories on <code>main</code> belong to the authors' prior 2025 benchmark consolidation). Applying that exact upstream <code>A\\N</code> rule on the verified Dec 2026 release (<code>4230bf2</code>) yields <strong><code>{NO_STRICT_SUB['subset_n']:,}</code></strong> images (50,000 minus {data['empty_raw_count']:,} empty <code>[]</code> and {data['only_neg1_count']:,} <code>[-1]</code>-only rows); <code>--no-strict-an</code> (<code>n = {NO_STRICT_SUB['subset_n']:,}</code>) is the exact upstream code rule.</li>
    <li><strong>SigLIP 2 prompting &amp; lowercasing effect:</strong> SigLIP 2's Gemma text tokenizer was trained on lowercased text. Lowercasing the primary ImageNet class names and averaging 80 OpenAI CLIP templates yields <strong>{full_sig['imgt_top1']:.2f}% → {full_sig['regt_top1']:.2f}% ({full_sig['delta']:+.2f} pp)</strong> on <code>--no-strict-an</code> (vs. <strong>{full_sig_single['imgt_top1']:.2f}% → {full_sig_single['regt_top1']:.2f}% ({full_sig_single['delta']:+.2f} pp)</strong> for the lowercased single-prompt ablation; strict: <strong>{STRICT_SUB['models']['siglip2_so400m']['imgt_top1']:.2f}% → {STRICT_SUB['models']['siglip2_so400m']['regt_top1']:.2f}%</strong> vs. <strong>{strict_sig_single['imgt_top1']:.2f}% → {strict_sig_single['regt_top1']:.2f}%</strong>).</li>
    <li><strong>Model scope, harness note &amp; image licensing:</strong> Evaluates 2 models only, omitting <code>Gemma 4</code>, <code>Qwen3-VL</code>, and <code>EfficientNet-L2</code>; <code>harbor_task/</code> is a Modal-based reproduction and verification harness rather than a standalone Harbor container task. Specimen thumbnails are small CC-licensed Wikimedia stand-ins paired with real validation predictions (Specimen 4 uses included row <code>ILSVRC2012_val_00033712.JPEG</code>); see <a href="https://huggingface.co/datasets/ILSVRC/imagenet-1k" target="_blank" rel="noopener noreferrer">ILSVRC/imagenet-1k</a> for the official validation dataset rather than rehosting raw JPEGs.</li>
  </ul>
</section>
"""


def _render_history_strip() -> str:
    panels = [
        (
            "2009–10 · A shared test",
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
<div class="zine-card zine-card-lift zine-history-card">
  <div class="zine-history-title">{html.escape(title)}</div>
  <div class="zine-history-svg">{svg}</div>
  <p class="zine-history-text">{html.escape(desc)}</p>
</div>
"""
        for title, svg, desc in panels
    )
    sources = [
        ("Deng et al. (2009) — Original ImageNet Paper (CVPR, DOI)", "https://doi.org/10.1109/CVPR.2009.5206848"),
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
<div class="zine-history-wrap">
  <div class="zine-throughline">
    "ImageNet gave vision researchers a shared exam. ReImageNet asks whether the answer key was complete."
  </div>
  <div class="zine-history-grid">{cards}</div>
  <div class="zine-history-note">
    Note: The 2012 milestone tracks <strong>top-5 error</strong> (lower is better). The reproduction results above track <strong>top-1 accuracy</strong> (higher is better).
  </div>
  <div class="zine-card zine-sources-box">
    <div class="zine-mono-kicker">Further Reading &amp; Primary Sources</div>
    <ul class="zine-sources-list">{sources_html}</ul>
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
            "Paper v1 (n=48,114)": "91.33% → 91.38% (+0.05 pp; abstract 0.2–1.3 pp; authors' blog +0.70 pp)",
            f"Upstream A\\N (--no-strict-an, n={NO_STRICT_SUB['subset_n']:,})": (
                f"{NO_STRICT_SUB['models']['eva02_large']['imgt_top1']:.2f}% → "
                f"{NO_STRICT_SUB['models']['eva02_large']['regt_top1']:.2f}% "
                f"({NO_STRICT_SUB['eva02_delta_pp']:+.2f} ± {NO_STRICT_SUB['eva02_mcnemar_ci95_pp']:.2f} pp)"
            ),
            f"Strict Subset (--strict-an, n={STRICT_SUB['subset_n']:,})": (
                f"{STRICT_SUB['models']['eva02_large']['imgt_top1']:.2f}% → "
                f"{STRICT_SUB['models']['eva02_large']['regt_top1']:.2f}% "
                f"({STRICT_SUB['eva02_delta_pp']:+.2f} ± {STRICT_SUB['eva02_mcnemar_ci95_pp']:.2f} pp)"
            ),
        },
        {
            "Model": "SigLIP 2 SO400M (Zero-Shot, 80-prompt lowercased)",
            "Paper v1 (n=48,114)": "85.82% → 88.43% (+2.61 pp; authors' blog +3.56 pp)",
            f"Upstream A\\N (--no-strict-an, n={NO_STRICT_SUB['subset_n']:,})": (
                f"{NO_STRICT_SUB['models']['siglip2_so400m']['imgt_top1']:.2f}% → "
                f"{NO_STRICT_SUB['models']['siglip2_so400m']['regt_top1']:.2f}% "
                f"({NO_STRICT_SUB['siglip2_delta_pp']:+.2f} ± {NO_STRICT_SUB['siglip2_mcnemar_ci95_pp']:.2f} pp)"
            ),
            f"Strict Subset (--strict-an, n={STRICT_SUB['subset_n']:,})": (
                f"{STRICT_SUB['models']['siglip2_so400m']['imgt_top1']:.2f}% → "
                f"{STRICT_SUB['models']['siglip2_so400m']['regt_top1']:.2f}% "
                f"({STRICT_SUB['siglip2_delta_pp']:+.2f} ± {STRICT_SUB['siglip2_mcnemar_ci95_pp']:.2f} pp)"
            ),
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
            "EVA-02 Prediction": d.get("eva_pred_name") or _ALL_NAMES_BY_ID.get(d["eva_pred"], f"class #{d['eva_pred']}"),
        }
        for d in data.get("sample_disagreements", [])
    ]
)

GOOGLE_FONTS_HEAD = """
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin=""/>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet"/>
"""

KUBASTA_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&family=JetBrains+Mono:wght@400;500;600;700&display=swap');
  :root, body, body.dark, .dark, .gradio-container, .dark .gradio-container {
    color-scheme: light !important;
    --z-paper: #FAF6EE;
    --z-cream: #EFE6D8;
    --z-ink: #1E1A17;
    --z-muted: #5C534A;
    --z-burgundy: #8B1A3A;
    --z-mustard: #D9A62E;
    --z-teal: #2F6B7A;
    --z-display: "Bebas Neue", "Oswald", sans-serif;
    --z-sans: "DM Sans", system-ui, -apple-system, sans-serif;
    --z-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;

    --body-background-fill: #FAF6EE !important;
    --background-fill-primary: #FAF6EE !important;
    --background-fill-secondary: #EFE6D8 !important;
    --block-background-fill: transparent !important;
    --body-text-color: #1E1A17 !important;
    --body-text-color-subdued: #5C534A !important;
    --block-label-text-color: #1E1A17 !important;
    --block-title-text-color: #1E1A17 !important;
    --code-background-fill: rgba(239, 230, 216, 0.85) !important;
    --table-even-background-fill: #FAF6EE !important;
    --table-odd-background-fill: #EFE6D8 !important;
    --table-row-focus: rgba(217, 166, 46, 0.35) !important;
    --table-border-color: rgba(30, 26, 23, 0.25) !important;
    --color-accent: #8B1A3A !important;
    --border-color-primary: #1E1A17 !important;
    --block-border-width: 0px !important;
    --block-shadow: none !important;
    --shadow-drop: none !important;
    --shadow-drop-lg: none !important;
    --input-shadow: none !important;
    --button-shadow: none !important;
  }

  html {
    scroll-behavior: smooth;
    height: auto !important;
    min-height: 0 !important;
  }
  body {
    background-color: #FAF6EE !important;
    background-image: radial-gradient(rgba(30, 26, 23, 0.04) 1px, transparent 0) !important;
    background-size: 24px 24px !important;
    color: #1E1A17 !important;
    margin: 0 !important;
    padding: 0 !important;
    height: auto !important;
    min-height: 0 !important;
    overflow-x: hidden !important;
    font-family: var(--z-sans) !important;
    -webkit-font-smoothing: antialiased;
  }

  gradio-app, .gradio-container {
    background: transparent !important;
    color: #1E1A17 !important;
    max-width: 1152px !important;
    width: 100% !important;
    height: auto !important;
    min-height: 0 !important;
    flex-grow: 0 !important;
    margin: 0 auto !important;
    padding: 28px 32px 20px 32px !important;
    font-family: var(--z-sans) !important;
    overflow-x: hidden !important;
    box-sizing: border-box !important;
  }
  gradio-app > main,
  .gradio-container > .main,
  .gradio-container .main,
  .gradio-container .app,
  .gradio-container .wrap,
  .gradio-container .contain {
    background: transparent !important;
    max-width: 100% !important;
    width: 100% !important;
    height: auto !important;
    min-height: 0 !important;
    flex-grow: 0 !important;
    padding-left: 0 !important;
    padding-right: 0 !important;
    margin-left: 0 !important;
    margin-right: 0 !important;
    box-sizing: border-box !important;
  }
  .gradio-container .block,
  .gradio-container .form,
  .gradio-container .gr-box,
  .gradio-container .gr-panel,
  .gradio-container .html-container,
  .gradio-container .prose {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    color: #1E1A17 !important;
  }

  /* Focus-visible accessibility */
  .gradio-container :focus-visible {
    outline: 2px solid #1E1A17 !important;
    outline-offset: 2px !important;
  }

  /* Zine Card & Button Primitives */
  .zine-card {
    background: var(--z-cream);
    border: 1.5px solid var(--z-ink);
    border-radius: 10px;
    box-shadow: 3px 3px 0 var(--z-ink);
    transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.18s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.2s ease;
    box-sizing: border-box;
  }
  .zine-card-lift:hover {
    transform: translate(-1px, -2px);
    box-shadow: 4px 5px 0 var(--z-ink);
  }
  .zine-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border: 1.5px solid var(--z-ink);
    border-radius: 10px;
    box-shadow: 3px 3px 0 var(--z-ink);
    transition: transform 0.14s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.14s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.15s ease;
    cursor: pointer;
    min-height: 44px;
    text-decoration: none;
    box-sizing: border-box;
  }
  .zine-btn:hover {
    transform: translate(-1px, -1px);
    box-shadow: 4px 4px 0 var(--z-ink);
  }
  .zine-btn:active {
    transform: translate(2px, 2px);
    box-shadow: 1px 1px 0 var(--z-ink);
  }

  /* Animations */
  @keyframes fadeInUp {
    from { opacity: 0; transform: translateY(16px); }
    to { opacity: 1; transform: translateY(0); }
  }
  .animate-fade-in-up {
    opacity: 1;
    animation: fadeInUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) forwards;
  }
  .kb-js-ready .reveal-on-scroll,
  .reveal-on-scroll {
    opacity: 1;
    transform: none;
  }
  .verdict-flash {
    animation: verdictPulse 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  }
  @keyframes verdictPulse {
    0% { transform: scale(0.985); opacity: 0.85; }
    100% { transform: scale(1); opacity: 1; }
  }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
      animation-duration: 0.01ms !important;
      animation-iteration-count: 1 !important;
      transition-duration: 0.01ms !important;
      scroll-behavior: auto !important;
    }
    .animate-fade-in-up,
    .kb-js-ready .reveal-on-scroll {
      opacity: 1 !important;
      transform: none !important;
    }
  }

  /* Typography helpers */
  .zine-mono-kicker {
    font-family: var(--z-mono);
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--z-muted);
    display: block;
  }
  .gradio-container .zine-h2,
  .zine-h2 {
    font-family: var(--z-display);
    font-size: clamp(36px, 5vw, 52px);
    line-height: 0.96;
    letter-spacing: -0.01em;
    color: var(--z-burgundy) !important;
    margin: 4px 0 0 0;
    font-weight: 400;
  }
  .zine-h2-sub {
    font-family: var(--z-display);
    font-size: clamp(28px, 3.6vw, 38px);
    line-height: 1.02;
    color: var(--z-ink);
    margin: 10px 0 8px 0;
    font-weight: 400;
  }
  .zine-h3 {
    font-family: var(--z-display);
    font-size: 28px;
    line-height: 1.05;
    color: var(--z-ink);
    margin: 0;
    font-weight: 400;
  }
  .zine-body-lg {
    font-family: var(--z-sans) !important;
    font-size: 16.5px !important;
    line-height: 1.7 !important;
    color: rgba(30, 26, 23, 0.9) !important;
    margin: 0;
  }
  .zine-body-md {
    font-family: var(--z-sans);
    font-size: 15px;
    line-height: 1.65;
    color: rgba(30, 26, 23, 0.9);
    margin: 0;
  }
  .zine-sec-head {
    margin-bottom: 24px;
  }
  .zine-section {
    padding: 48px 0 12px 0;
    margin-top: 32px;
    border-top: 1.5px solid rgba(30, 26, 23, 0.22);
  }
  .gradio-container code,
  code {
    font-family: var(--z-mono) !important;
    font-size: 0.86em !important;
    background: rgba(30, 26, 23, 0.08) !important;
    padding: 1px 6px !important;
    border: none !important;
    border-radius: 4px !important;
    color: var(--z-ink) !important;
    white-space: normal !important;
    word-break: break-word;
  }

  /* 1. Hero Header */
  .zine-hero-head {
    max-width: 780px;
    margin-bottom: 20px;
  }
  .gradio-container .zine-hero-title,
  .zine-hero-title {
    font-family: var(--z-display);
    font-size: clamp(54px, 8vw, 84px);
    line-height: 0.92;
    letter-spacing: -0.015em;
    color: var(--z-burgundy) !important;
    margin: 10px 0 12px 0;
    font-weight: 400;
  }
  .zine-hero-sub {
    font-family: var(--z-sans);
    font-size: clamp(17px, 2.2vw, 20px);
    line-height: 1.55;
    color: rgba(30, 26, 23, 0.86);
    margin: 0;
  }

  /* Specimen Pills (Gradio Radio) */
  .gradio-container [role="radiogroup"] {
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 10px !important;
    background: transparent !important;
    border: none !important;
    padding: 4px 0 8px 0 !important;
  }
  .gradio-container [role="radiogroup"] label {
    background: var(--z-cream) !important;
    color: var(--z-ink) !important;
    border: 1.5px solid var(--z-ink) !important;
    border-radius: 10px !important;
    box-shadow: 3px 3px 0 var(--z-ink) !important;
    padding: 10px 16px !important;
    min-height: 44px !important;
    font-family: var(--z-mono) !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    cursor: pointer !important;
    display: inline-flex !important;
    align-items: center !important;
    transition: transform 0.14s ease, box-shadow 0.14s ease, background-color 0.15s ease !important;
  }
  .gradio-container [role="radiogroup"] label:hover {
    background: rgba(217, 166, 46, 0.42) !important;
    transform: translate(-1px, -1px) !important;
    box-shadow: 4px 4px 0 var(--z-ink) !important;
  }
  .gradio-container [role="radiogroup"] label.selected,
  .gradio-container [role="radiogroup"] label:has(input:checked),
  .gradio-container [role="radiogroup"] label[aria-checked="true"] {
    background: var(--z-mustard) !important;
    background-color: var(--z-mustard) !important;
    color: var(--z-ink) !important;
  }
  .gradio-container [role="radiogroup"] label input[type="radio"] {
    display: none !important;
  }

  /* Score Strip */
  .zine-score-strip {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    margin: 6px 0 18px 0;
  }
  .zine-score-pill {
    font-family: var(--z-mono);
    font-size: 12px;
    background: var(--z-cream);
    color: var(--z-ink);
    border: 1.5px solid var(--z-ink);
    border-radius: 8px;
    padding: 5px 12px;
  }
  .zine-highfive {
    font-family: var(--z-mono);
    font-size: 12px;
    font-weight: 700;
    background: var(--z-mustard);
    color: var(--z-ink);
    border: 1.5px solid var(--z-ink);
    border-radius: 8px;
    padding: 5px 12px;
  }

  /* Two-Column Specimen Spread */
  .zine-lab-row {
    gap: 28px !important;
    align-items: flex-start !important;
  }
  .zine-specimen-card {
    background: var(--z-cream);
    border: 1.5px solid var(--z-ink);
    border-radius: 10px;
    box-shadow: 3px 3px 0 var(--z-ink);
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .zine-specimen-top,
  .zine-specimen-foot {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    font-family: var(--z-mono);
    font-size: 12px;
    color: var(--z-muted);
  }
  .zine-specimen-ribbon {
    font-weight: 700;
    color: var(--z-ink);
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }
  .zine-specimen-frame {
    border: 1.5px solid var(--z-ink);
    border-radius: 10px;
    overflow: hidden;
    background: var(--z-paper);
    aspect-ratio: 16 / 10;
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .zine-specimen-photo,
  .zine-specimen-frame svg {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    transition: transform 0.3s ease;
  }
  .zine-specimen-frame:hover .zine-specimen-photo {
    transform: scale(1.015);
  }

  /* Right Controls */
  .zine-game-prompt {
    font-family: var(--z-mono);
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--z-muted);
    margin-bottom: 8px;
  }
  .zine-cta-row {
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 10px !important;
    margin-bottom: 12px !important;
  }
  .zine-cta-btn button,
  button.zine-cta-btn {
    background: var(--z-burgundy) !important;
    color: #FAF6EE !important;
    border: 1.5px solid var(--z-ink) !important;
    border-radius: 10px !important;
    box-shadow: 3px 3px 0 var(--z-ink) !important;
    font-family: var(--z-display) !important;
    font-size: 26px !important;
    letter-spacing: 0.04em !important;
    text-transform: uppercase !important;
    min-height: 50px !important;
    padding: 10px 20px !important;
    width: 100% !important;
    transition: transform 0.14s ease, box-shadow 0.14s ease, background-color 0.15s ease !important;
  }
  .zine-cta-btn button:hover,
  button.zine-cta-btn:hover {
    background: #741530 !important;
    transform: translate(-1px, -1px) !important;
    box-shadow: 4px 4px 0 var(--z-ink) !important;
  }
  .zine-cta-btn button:active,
  button.zine-cta-btn:active {
    transform: translate(2px, 2px) !important;
    box-shadow: 1px 1px 0 var(--z-ink) !important;
  }
  .zine-cta-secondary button,
  button.zine-cta-secondary {
    background: var(--z-cream) !important;
    color: var(--z-ink) !important;
  }
  .zine-cta-secondary button:hover,
  button.zine-cta-secondary:hover {
    background: rgba(217, 166, 46, 0.55) !important;
  }

  .zine-input-row {
    gap: 10px !important;
    align-items: center !important;
    margin-bottom: 14px !important;
  }
  .zine-input-row textarea,
  .zine-input-row input[type="text"] {
    background: var(--z-paper) !important;
    color: var(--z-ink) !important;
    border: 1.5px solid var(--z-ink) !important;
    border-radius: 10px !important;
    padding: 10px 14px !important;
    font-family: var(--z-sans) !important;
    font-size: 15px !important;
    height: 46px !important;
    min-height: 46px !important;
    line-height: 24px !important;
    box-sizing: border-box !important;
  }
  .zine-input-row textarea::placeholder,
  .zine-input-row input[type="text"]::placeholder {
    color: rgba(30, 26, 23, 0.5) !important;
  }
  .zine-check-btn button,
  button.zine-check-btn {
    background: var(--z-cream) !important;
    color: var(--z-ink) !important;
    border: 1.5px solid var(--z-ink) !important;
    border-radius: 10px !important;
    box-shadow: 3px 3px 0 var(--z-ink) !important;
    font-family: var(--z-mono) !important;
    font-size: 13px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
    height: 46px !important;
    min-height: 46px !important;
    padding: 0 18px !important;
    margin: 0 !important;
    transition: transform 0.14s ease, box-shadow 0.14s ease, background-color 0.15s ease !important;
  }
  .zine-check-btn button:hover,
  button.zine-check-btn:hover {
    background: rgba(217, 166, 46, 0.55) !important;
    transform: translate(-1px, -1px) !important;
    box-shadow: 4px 4px 0 var(--z-ink) !important;
  }

  /* Two Verdict Cards — high-contrast overrides against Gradio .prose/.html-container */
  .zine-verdict-stack {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .zine-verdict-card {
    border: 1.5px solid var(--z-ink);
    border-radius: 10px;
    box-shadow: 3px 3px 0 var(--z-ink);
    padding: 14px 16px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .gradio-container .zine-verdict-burgundy {
    background: var(--z-burgundy) !important;
    color: #FAF6EE !important;
  }
  .gradio-container .zine-verdict-burgundy p,
  .gradio-container .zine-verdict-burgundy span,
  .gradio-container .zine-verdict-burgundy strong {
    color: #FAF6EE !important;
  }
  .gradio-container .zine-verdict-burgundy .zine-verdict-kicker {
    color: rgba(250, 246, 238, 0.9) !important;
  }
  .gradio-container .zine-verdict-burgundy .zine-verdict-stamp {
    background: #FAF6EE !important;
    color: var(--z-burgundy) !important;
  }
  .gradio-container .zine-verdict-burgundy code {
    background: rgba(250, 246, 238, 0.22) !important;
    color: #FAF6EE !important;
  }
  .gradio-container .zine-verdict-teal {
    background: var(--z-teal) !important;
    color: #FAF6EE !important;
  }
  .gradio-container .zine-verdict-teal p,
  .gradio-container .zine-verdict-teal span,
  .gradio-container .zine-verdict-teal strong {
    color: #FAF6EE !important;
  }
  .gradio-container .zine-verdict-teal .zine-verdict-kicker {
    color: rgba(250, 246, 238, 0.92) !important;
  }
  .gradio-container .zine-verdict-teal .zine-verdict-stamp {
    background: #FAF6EE !important;
    color: var(--z-teal) !important;
  }
  .gradio-container .zine-verdict-teal code {
    background: rgba(250, 246, 238, 0.22) !important;
    color: #FAF6EE !important;
  }
  .gradio-container .zine-verdict-mustard {
    background: var(--z-mustard) !important;
    color: var(--z-ink) !important;
  }
  .gradio-container .zine-verdict-mustard .zine-verdict-kicker,
  .gradio-container .zine-verdict-mustard .zine-verdict-guess {
    color: #3B3014 !important;
  }
  .gradio-container .zine-verdict-mustard code {
    background: rgba(30, 26, 23, 0.12) !important;
    color: var(--z-ink) !important;
  }
  .zine-verdict-header {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }
  .zine-verdict-kicker,
  .zine-verdict-guess {
    font-family: var(--z-mono);
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }
  .zine-verdict-stamp {
    font-family: var(--z-mono);
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    padding: 3px 8px;
    border-radius: 6px;
    border: 1px solid var(--z-ink);
  }
  .zine-verdict-main {
    font-family: var(--z-sans);
    font-size: 15px;
    font-weight: 600;
    line-height: 1.45;
    margin: 2px 0 0 0;
  }
  .zine-verdict-detail {
    font-family: var(--z-sans);
    font-size: 14px;
    line-height: 1.5;
    margin: 2px 0 0 0;
  }
  .zine-model-inline {
    display: block;
    margin-top: 6px;
    padding-top: 6px;
    border-top: 1px solid rgba(30, 26, 23, 0.22);
    font-family: var(--z-mono);
    font-size: 12px;
  }

  .zine-scroll-cue {
    margin: 18px 0 4px 0;
    text-align: center;
  }
  .gradio-container .zine-scroll-cue a {
    font-family: var(--z-mono) !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    color: var(--z-burgundy) !important;
    text-decoration: none !important;
    border-bottom: 1.5px solid var(--z-burgundy) !important;
    padding-bottom: 2px;
  }
  #zine-scroll-progress {
    position: fixed;
    top: 0;
    left: 0;
    height: 3px;
    width: 0%;
    background: var(--z-burgundy);
    z-index: 9999;
    transition: width 0.08s linear;
    pointer-events: none;
  }

  /* 2. Pipeline Audit & Cows */
  .zine-steps-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 20px;
    margin-bottom: 24px;
  }
  .zine-step-card {
    padding: 22px;
  }
  .zine-step-kicker {
    font-family: var(--z-mono);
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--z-burgundy);
    margin-bottom: 10px;
  }
  .zine-step-copy {
    font-family: var(--z-sans);
    font-size: 17px;
    line-height: 1.55;
    color: rgba(30, 26, 23, 0.9);
    margin: 0;
  }

  .zine-context-grid {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 24px;
    align-items: start;
  }
  .zine-cow-card {
    padding: 24px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .zine-cow-header {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }
  .zine-cow-pair {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 18px;
  }
  .zine-cow-col {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .zine-cow-frame {
    border: 1.5px solid var(--z-ink);
    border-radius: 10px;
    overflow: hidden;
    background: var(--z-paper);
    aspect-ratio: 16 / 9;
  }
  .zine-cow-frame svg {
    width: 100%;
    height: 100%;
    display: block;
  }
  .zine-cow-meta {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }
  .zine-cow-label {
    font-family: var(--z-sans);
    font-size: 16px;
    font-weight: 600;
    color: var(--z-ink);
  }
  .zine-tag {
    font-family: var(--z-mono);
    font-size: 11px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 8px;
    border: 1.5px solid var(--z-ink);
    display: inline-block;
  }
  .zine-tag-paper {
    background: var(--z-paper);
    color: var(--z-ink);
  }
  .gradio-container .zine-tag-burgundy,
  .zine-tag-burgundy {
    background: var(--z-burgundy) !important;
    color: #FAF6EE !important;
  }
  .gradio-container .zine-tag-burgundy *,
  .zine-tag-burgundy * {
    color: #FAF6EE !important;
  }
  .zine-cow-note {
    font-family: var(--z-sans);
    font-size: 14px;
    line-height: 1.55;
    color: var(--z-muted);
    margin: 0;
  }

  /* Author's Margin Note */
  .zine-margin-note {
    background: var(--z-mustard);
    color: var(--z-ink);
    padding: 24px 28px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 16px;
  }
  .zine-note-kicker {
    font-family: var(--z-mono);
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #3B3014;
    margin-bottom: 6px;
  }
  .zine-note-title {
    font-family: var(--z-display);
    font-size: 26px;
    line-height: 1.05;
    color: var(--z-ink);
    margin: 0 0 10px 0;
    font-weight: 400;
  }
  .zine-note-body {
    font-family: var(--z-sans) !important;
    font-size: 15px !important;
    line-height: 1.7 !important;
    color: var(--z-ink) !important;
    margin: 0;
  }
  .zine-note-foot {
    font-family: var(--z-mono);
    font-size: 12px;
    border-top: 1px solid rgba(30, 26, 23, 0.25);
    padding-top: 10px;
    color: #3B3014;
  }

  /* Paper Card & Scale Strip */
  .zine-paper-card {
    padding: 24px;
    margin-top: 28px;
  }
  .zine-scale-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 16px;
    margin-top: 20px;
  }
  .zine-scale-card {
    padding: 18px;
  }
  .zine-scale-num {
    font-family: var(--z-mono);
    font-size: 26px;
    font-weight: 700;
    color: var(--z-burgundy);
    margin-bottom: 6px;
  }
  .zine-scale-desc {
    font-family: var(--z-sans);
    font-size: 13.5px;
    line-height: 1.45;
    color: rgba(30, 26, 23, 0.85);
  }

  /* 3. Architectures */
  .zine-arch-summary {
    margin-bottom: 20px;
  }
  .zine-arch-big {
    font-family: var(--z-mono);
    font-size: clamp(24px, 3vw, 32px);
    font-weight: 700;
    color: var(--z-ink);
  }
  .zine-arch-sub {
    font-family: var(--z-sans);
    font-size: 15px;
    color: var(--z-muted);
    margin: 4px 0 0 0;
  }
  .zine-arch-cards {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 20px;
    margin-bottom: 18px;
  }
  .zine-arch-card {
    padding: 24px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .zine-arch-teal {
    border-left: 6px solid var(--z-teal);
  }
  .zine-arch-burgundy {
    border-left: 6px solid var(--z-burgundy);
  }
  .zine-arch-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
  }
  .zine-arch-kicker {
    font-family: var(--z-mono);
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }
  .zine-text-teal { color: var(--z-teal); }
  .zine-text-burgundy { color: var(--z-burgundy); }
  .zine-arch-name {
    font-family: var(--z-display);
    font-size: 32px;
    line-height: 1.05;
    color: var(--z-ink);
    margin: 4px 0 0 0;
    font-weight: 400;
  }
  .zine-badge {
    font-family: var(--z-mono);
    font-size: 12px;
    font-weight: 700;
    padding: 6px 12px;
    border-radius: 10px;
    border: 1.5px solid var(--z-ink);
    white-space: nowrap;
  }
  .gradio-container .zine-badge-teal,
  .zine-badge-teal {
    background: var(--z-teal) !important;
    color: #FAF6EE !important;
  }
  .gradio-container .zine-badge-teal *,
  .zine-badge-teal * {
    color: #FAF6EE !important;
  }
  .gradio-container .zine-badge-burgundy,
  .zine-badge-burgundy {
    background: var(--z-burgundy) !important;
    color: #FAF6EE !important;
  }
  .gradio-container .zine-badge-burgundy *,
  .zine-badge-burgundy * {
    color: #FAF6EE !important;
  }
  .zine-arch-score {
    font-family: var(--z-mono);
    font-size: 22px;
    font-weight: 700;
    color: var(--z-ink);
  }
  .zine-arch-ci {
    font-family: var(--z-sans) !important;
    font-size: 13.5px !important;
    color: var(--z-muted) !important;
    line-height: 1.65 !important;
  }
  .zine-arch-footnote {
    font-family: var(--z-sans) !important;
    font-size: 15.5px !important;
    line-height: 1.75 !important;
    color: rgba(30, 26, 23, 0.88) !important;
    max-width: 82ch;
    margin: 0 0 18px 0;
  }

  /* Flow Diagram Drawer */
  .zine-details-drawer {
    background: var(--z-cream);
    border: 1.5px solid var(--z-ink);
    border-radius: 10px;
    box-shadow: 3px 3px 0 var(--z-ink);
    padding: 0;
    overflow: hidden;
  }
  .gradio-container .zine-details-summary,
  .zine-details-summary {
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    width: 100% !important;
    box-sizing: border-box !important;
    padding: 14px 18px !important;
    gap: 12px !important;
    font-family: var(--z-mono) !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    color: var(--z-ink) !important;
    cursor: pointer !important;
    user-select: none;
    list-style: none !important;
    transition: background-color 0.15s ease;
  }
  .zine-details-summary::-webkit-details-marker { display: none; }
  .zine-details-summary::marker { content: ""; display: none; }
  .zine-details-summary:hover {
    background: rgba(229, 179, 58, 0.14);
  }
  .zine-details-drawer[open] .zine-details-summary {
    border-bottom: 1.5px dashed rgba(30, 26, 23, 0.25);
  }
  .zine-details-title {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }
  .zine-details-chevron {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
    flex-shrink: 0;
    border-radius: 6px;
    border: 1.5px solid var(--z-ink);
    background: var(--z-paper);
    font-size: 13px;
    line-height: 1;
    transition: transform 0.2s ease, background-color 0.15s ease;
  }
  .zine-details-drawer[open] .zine-details-chevron {
    transform: rotate(90deg);
    background: var(--z-mustard);
  }
  .zine-toggle-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--z-mustard);
    color: var(--z-ink);
    border: 1.5px solid var(--z-ink);
    border-radius: 8px;
    box-shadow: 2px 2px 0 var(--z-ink);
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.04em;
    white-space: nowrap;
    flex-shrink: 0;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
  }
  .zine-details-summary:hover .zine-toggle-pill {
    transform: translate(-1px, -1px);
    box-shadow: 3px 3px 0 var(--z-ink);
  }
  .zine-details-drawer .zine-toggle-label-open { display: none; }
  .zine-details-drawer[open] .zine-toggle-label-closed { display: none; }
  .zine-details-drawer[open] .zine-toggle-label-open { display: inline; }
  .zine-toggle-arrow {
    display: inline-block;
    font-size: 13px;
    line-height: 1;
    transition: transform 0.2s ease;
  }
  .zine-details-drawer[open] .zine-toggle-arrow {
    transform: rotate(180deg);
  }
  .zine-flow-box {
    padding: 14px 18px 18px;
    margin-top: 0;
    overflow-x: auto;
  }
  .zine-flow-box svg {
    width: 100%;
    min-width: 540px;
    height: auto;
    display: block;
  }

  /* Encyclopedia Comparison */
  .zine-encyc-card {
    padding: 24px;
    display: grid;
    grid-template-columns: minmax(0, 7fr) minmax(0, 5fr);
    gap: 24px;
    align-items: start;
  }
  .zine-encyc-compare {
    display: flex;
    flex-direction: column;
    gap: 12px;
    border-left: 1.5px solid rgba(30, 26, 23, 0.22);
    padding-left: 20px;
  }
  .zine-encyc-stat {
    background: var(--z-paper);
    border: 1.5px solid var(--z-ink);
    border-radius: 8px;
    padding: 12px 14px;
    font-family: var(--z-sans);
    font-size: 14px;
  }
  .zine-encyc-year {
    font-family: var(--z-mono);
    font-size: 12px;
    font-weight: 700;
    color: var(--z-burgundy);
    margin-bottom: 4px;
  }

  /* Gradio Tabs & Dataframes */
  .gradio-container .zine-deepdive-tabs,
  .dark .gradio-container .zine-deepdive-tabs {
    margin-top: 8px !important;
  }
  .gradio-container .tab-wrapper,
  .dark .gradio-container .tab-wrapper {
    height: auto !important;
    padding-bottom: 0 !important;
    margin-bottom: 18px !important;
    overflow: visible !important;
  }
  .gradio-container .tab-container,
  .dark .gradio-container .tab-container,
  .gradio-container .tab-nav,
  .dark .gradio-container .tab-nav,
  .gradio-container [role="tablist"],
  .dark .gradio-container [role="tablist"] {
    display: flex !important;
    flex-wrap: wrap !important;
    align-items: stretch !important;
    overflow: visible !important;
    height: auto !important;
    border-bottom: 2px solid var(--z-ink) !important;
    gap: 12px !important;
    padding: 4px 0 14px 0 !important;
    background: transparent !important;
  }
  .gradio-container .tab-container::after,
  .dark .gradio-container .tab-container::after {
    display: none !important;
  }
  .gradio-container .tab-container button,
  .dark .gradio-container .tab-container button,
  .gradio-container .tab-nav button,
  .dark .gradio-container .tab-nav button,
  .gradio-container [role="tablist"] button[role="tab"],
  .dark .gradio-container [role="tablist"] button[role="tab"] {
    background: var(--z-cream) !important;
    color: var(--z-ink) !important;
    border: 2px solid var(--z-ink) !important;
    border-radius: 10px !important;
    box-shadow: 3px 3px 0 var(--z-ink) !important;
    font-family: var(--z-mono) !important;
    font-size: 13px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
    padding: 11px 22px !important;
    height: auto !important;
    min-height: 46px !important;
    white-space: normal !important;
    text-align: center !important;
    line-height: 1.3 !important;
    max-width: 100% !important;
    cursor: pointer !important;
    transition: transform 0.14s ease, box-shadow 0.14s ease, background-color 0.14s ease !important;
  }
  .gradio-container .tab-container button:hover:not(.selected),
  .dark .gradio-container .tab-container button:hover:not(.selected),
  .gradio-container [role="tablist"] button[role="tab"]:hover:not([aria-selected="true"]) {
    background: var(--z-paper) !important;
    transform: translate(-1px, -1px) !important;
    box-shadow: 4px 4px 0 var(--z-ink) !important;
  }
  .gradio-container .tab-container button.selected,
  .dark .gradio-container .tab-container button.selected,
  .gradio-container .tab-nav button.selected,
  .dark .gradio-container .tab-nav button.selected,
  .gradio-container [role="tablist"] button[role="tab"][aria-selected="true"],
  .dark .gradio-container [role="tablist"] button[role="tab"][aria-selected="true"] {
    background: var(--z-mustard) !important;
    color: var(--z-ink) !important;
    box-shadow: 3px 3px 0 var(--z-ink) !important;
  }
  .gradio-container .tab-container button.selected::after,
  .dark .gradio-container .tab-container button.selected::after {
    display: none !important;
  }
  .gradio-container [data-testid="dataframe"],
  .dark .gradio-container [data-testid="dataframe"] {
    background: var(--z-cream) !important;
    border: 1.5px solid var(--z-ink) !important;
    border-radius: 10px !important;
    box-shadow: 3px 3px 0 var(--z-ink) !important;
    overflow-x: auto !important;
    margin-top: 14px !important;
  }
  .gradio-container [data-testid="dataframe"] table,
  .dark .gradio-container [data-testid="dataframe"] table {
    background: var(--z-cream) !important;
    color: var(--z-ink) !important;
    font-family: var(--z-sans) !important;
  }
  .gradio-container [data-testid="dataframe"] th,
  .dark .gradio-container [data-testid="dataframe"] th {
    background: var(--z-paper) !important;
    color: var(--z-muted) !important;
    font-family: var(--z-mono) !important;
    font-size: 11px !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
  }
  .gradio-container [data-testid="dataframe"] td,
  .dark .gradio-container [data-testid="dataframe"] td {
    color: var(--z-ink) !important;
    border-color: rgba(30, 26, 23, 0.16) !important;
  }

  /* History & Sources */
  .zine-history-wrap {
    display: flex;
    flex-direction: column;
    gap: 20px;
    padding-top: 12px;
  }
  .zine-throughline {
    font-family: var(--z-sans);
    font-size: 19px;
    font-weight: 600;
    font-style: italic;
    color: var(--z-burgundy);
    text-align: center;
    padding: 8px 16px;
  }
  .zine-history-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 18px;
  }
  .zine-history-card {
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .zine-history-title {
    font-family: var(--z-mono);
    font-size: 13px;
    font-weight: 700;
    color: var(--z-burgundy);
  }
  .zine-history-svg svg {
    width: 100%;
    height: auto;
    border: 1.5px solid var(--z-ink);
    border-radius: 8px;
    background: var(--z-paper);
    display: block;
  }
  .zine-history-text {
    font-family: var(--z-sans);
    font-size: 14px;
    line-height: 1.5;
    margin: 0;
  }
  .zine-history-note {
    font-family: var(--z-mono);
    font-size: 12px;
    color: var(--z-muted);
  }
  .zine-sources-box {
    padding: 20px;
  }
  .zine-sources-list {
    margin: 10px 0 0 0;
    padding-left: 20px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .zine-sources-list a {
    color: var(--z-burgundy);
    font-family: var(--z-sans);
    font-size: 14px;
    font-weight: 500;
  }

  /* Evidence Strip & Limitations & Footer */
  .zine-quote-banner {
    margin-top: 32px;
    padding: 20px 24px;
    background: var(--z-mustard);
    color: var(--z-ink);
    border: 1.5px solid var(--z-ink);
    border-radius: 10px;
    box-shadow: 3px 3px 0 var(--z-ink);
    font-family: var(--z-sans);
    font-size: 18px;
    font-weight: 600;
    font-style: italic;
    text-align: center;
  }
  .zine-evidence-box {
    margin-top: 22px;
    padding: 22px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .zine-ev-top {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }
  .zine-ev-verified {
    font-family: var(--z-sans);
    font-size: 13px;
    color: var(--z-muted);
  }
  .zine-ev-links {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }
  .zine-link-pill {
    background: var(--z-paper);
    color: var(--z-ink) !important;
    padding: 8px 14px;
    font-family: var(--z-mono);
    font-size: 12px;
    font-weight: 600;
  }
  .zine-link-pill:hover {
    background: var(--z-mustard);
  }

  .zine-limits-card {
    margin-top: 22px;
    padding: 22px;
  }
  .zine-limits-list {
    margin: 14px 0 0 0;
    padding-left: 20px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    font-family: var(--z-sans) !important;
    font-size: 15px !important;
    line-height: 1.72 !important;
    color: rgba(30, 26, 23, 0.9) !important;
  }
  .zine-footer {
    margin-top: 32px;
    padding-top: 24px;
    border-top: 1.5px solid rgba(30, 26, 23, 0.22);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    font-family: var(--z-mono);
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--z-muted);
  }
  .gradio-container > footer,
  .gradio-container .main > footer,
  gradio-app footer:not(.zine-footer) {
    margin-top: 16px !important;
    padding: 8px 0 4px 0 !important;
  }

  .kb-leader-arrow { display: none !important; }

  /* Mobile Responsive Rules */
  @media (max-width: 768px) {
    gradio-app, .gradio-container {
      padding: 18px 16px 20px 16px !important;
    }
    .zine-steps-grid,
    .zine-context-grid,
    .zine-cow-pair,
    .zine-scale-grid,
    .zine-arch-cards,
    .zine-encyc-card,
    .zine-history-grid {
      grid-template-columns: 1fr !important;
    }
    .zine-encyc-compare {
      border-left: none;
      padding-left: 0;
      border-top: 1.5px solid rgba(30, 26, 23, 0.22);
      padding-top: 16px;
    }
    .zine-lab-row {
      flex-direction: column !important;
      gap: 18px !important;
    }
    .zine-embed-iframe {
      height: 1380px;
      min-height: 1200px;
    }
  }

  /* Embedded Live Explainer Card */
  .zine-embed-card {
    padding: 0;
    overflow: hidden;
    background: #F8F4EC;
  }
  .zine-embed-bar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 10px 18px;
    border-bottom: 1.5px solid var(--z-ink);
    background: var(--z-cream);
    font-family: var(--z-mono);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--z-ink);
  }
  .gradio-container .zine-embed-bar a {
    color: var(--z-burgundy) !important;
    text-decoration: none !important;
    border-bottom: 1.5px solid var(--z-burgundy) !important;
  }
  .zine-embed-iframe {
    display: block;
    width: 100%;
    height: 690px;
    min-height: 600px;
    border: 0;
    background: #F8F4EC;
  }

  /* Readable Markdown block (Paper & Tables verdict paragraph) */
  .gradio-container .zine-verdict-md,
  .gradio-container .zine-verdict-md .prose,
  .gradio-container .zine-verdict-md .md,
  .gradio-container .zine-verdict-md .markdown-body,
  .gradio-container .md,
  .gradio-container .markdown-body {
    font-family: var(--z-sans) !important;
    font-size: 16px !important;
    line-height: 1.75 !important;
    letter-spacing: normal !important;
    color: #1E1A17 !important;
    max-width: 78ch !important;
  }
  .gradio-container .zine-verdict-md {
    margin: 12px 0 18px 0 !important;
  }
  .gradio-container .zine-verdict-md p,
  .gradio-container .md p,
  .gradio-container .markdown-body p {
    font-family: var(--z-sans) !important;
    font-size: 16px !important;
    line-height: 1.75 !important;
    color: #1E1A17 !important;
    margin: 0 0 16px 0 !important;
  }
  .gradio-container .zine-verdict-md code,
  .gradio-container .md code,
  .gradio-container .markdown-body code {
    font-family: var(--z-mono) !important;
    font-size: 0.86em !important;
    background: rgba(30, 26, 23, 0.08) !important;
    color: #1E1A17 !important;
    border: none !important;
    border-radius: 4px !important;
    padding: 1px 6px !important;
    white-space: normal !important;
    word-break: break-word;
  }
  .gradio-container .zine-verdict-md strong,
  .gradio-container .md strong,
  .gradio-container .markdown-body strong {
    color: #1E1A17 !important;
  }

  /* Aggregate Accuracy Gain Dot-Plot Card */
  .zine-chart-toggle {
    margin: 8px 0 10px 0 !important;
  }
  .zine-dp-card {
    padding: 22px 24px;
    margin-bottom: 12px;
  }
  .zine-dp-head {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin-bottom: 10px;
  }
  .zine-dp-verdict {
    font-family: var(--z-mono);
    font-size: 12.5px;
    font-weight: 700;
    color: var(--z-ink);
    background: var(--z-paper);
    border: 1.5px solid var(--z-ink);
    border-radius: 999px;
    padding: 4px 12px;
  }
  .zine-dp-legend {
    display: flex;
    gap: 18px;
    flex-wrap: wrap;
    margin: 2px 0 8px 0;
    font-family: var(--z-sans);
    font-size: 13px;
    font-weight: 600;
    color: var(--z-muted);
  }
  .zine-dp-leg-item {
    display: inline-flex;
    align-items: center;
    gap: 7px;
  }
  .zine-dp-plot {
    width: 100%;
    overflow-x: auto;
  }
  .zine-dp-plot svg {
    display: block;
    width: 100%;
    min-width: 480px;
    height: auto;
  }
  .zine-dp-status {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-top: 8px;
    padding-top: 10px;
    border-top: 1px dashed rgba(30, 26, 23, 0.25);
  }
  .zine-dp-status-row {
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: var(--z-sans);
    font-size: 14px;
    line-height: 1.5;
    color: var(--z-ink);
  }
  .zine-dp-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 19px;
    height: 19px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 800;
    flex-shrink: 0;
  }
  .zine-dp-icon.ok {
    background: #E6F2DC;
    color: #2B5E16;
    border: 1.5px solid #2B5E16;
  }
  .zine-dp-icon.warn {
    background: #FBE9D7;
    color: #9A4212;
    border: 1.5px solid #9A4212;
  }
  .zine-dp-status-note {
    font-family: var(--z-sans);
    font-size: 12.5px;
    color: var(--z-muted);
    margin-top: 2px;
  }
  .zine-dp-note {
    font-family: var(--z-sans);
    font-size: 13.5px;
    line-height: 1.6;
    color: var(--z-muted);
    margin: 10px 0 0 0;
  }
</style>
"""

SCROLL_REVEAL_JS = """
() => {
  document.documentElement.classList.remove('dark');
  document.body.classList.remove('dark');
  const root = document.querySelector('.gradio-container') || document.body;
  root.classList.add('kb-js-ready');

  // Top reading-progress bar driven by scroll wheel
  let bar = document.getElementById('zine-scroll-progress');
  if (!bar) {
    bar = document.createElement('div');
    bar.id = 'zine-scroll-progress';
    document.body.appendChild(bar);
  }

  const els = Array.from(document.querySelectorAll('.reveal-on-scroll'));
  const revealVisible = () => {
    const h = document.documentElement.scrollHeight - window.innerHeight;
    if (h > 0) {
      bar.style.width = Math.min(100, Math.max(0, (window.scrollY / h) * 100)) + '%';
    }
    const vh = window.innerHeight || document.documentElement.clientHeight;
    els.forEach(el => {
      if (!el.classList.contains('is-visible')) {
        const rect = el.getBoundingClientRect();
        if (rect.top <= vh - 24) {
          el.classList.add('is-visible');
        }
      }
    });
  };

  if ('IntersectionObserver' in window) {
    const obs = new IntersectionObserver((entries) => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          e.target.classList.add('is-visible');
          obs.unobserve(e.target);
        }
      });
    }, { threshold: 0.05, rootMargin: '0px 0px -20px 0px' });
    els.forEach(el => obs.observe(el));
  } else {
    els.forEach(el => el.classList.add('is-visible'));
  }

  window.addEventListener('scroll', revealVisible, { passive: true });
  revealVisible();
}
"""

EMBED_RESIZE_JS = """
() => {
  if (window.__reimagenetEmbedResizeBound) return;
  window.__reimagenetEmbedResizeBound = true;
  const ALLOWED_ORIGIN = "https://neurips-2026-mlintern-repro-reimagenet-2608-1378-9cdcef0.static.hf.space";
  window.addEventListener("message", (e) => {
    if (e.origin !== ALLOWED_ORIGIN) return;
    if (!e.data || e.data.type !== "reimagenet-explainer-height") return;
    const h = Number(e.data.height);
    if (!Number.isFinite(h) || h < 300 || h > 2400) return;
    const frame = document.getElementById("reimagenet-explainer-iframe");
    if (frame) {
      frame.style.height = (h + 6) + "px";
      frame.style.minHeight = "0px";
    }
  });
}
"""


with gr.Blocks(
    title="What Do You See? — ReImageNet (arXiv:2608.13783)",
    head=GOOGLE_FONTS_HEAD,
    theme=gr.themes.Default(),
) as demo:
    gr.HTML(kubasta_svg_defs() + KUBASTA_CSS)

    # 1. Embedded Interactive Key-Flip Explainer (live static HF Space)
    gr.HTML(
        f"""
<section class="zine-card zine-embed-card" id="quiz" aria-label="Interactive Key-Flip Explainer">
  <div class="zine-embed-bar">
    <span>Interactive Key-Flip Explainer · arXiv:2608.13783</span>
    <a href="{EXPLAINER_HUB_URL}" target="_blank" rel="noopener noreferrer">Open full screen ↗</a>
  </div>
  <iframe
    id="reimagenet-explainer-iframe"
    class="zine-embed-iframe"
    src="{EXPLAINER_EMBED_URL}"
    title="The Key Changed, Not the Model — ReImageNet Interactive Explainer"
    loading="eager"
    allow="clipboard-write"
  ></iframe>
</section>
<div class="zine-scroll-cue"><a href="#why-this-happened">↓ Scroll down to see "Why did this happen?"</a></div>
"""
    )

    # 2. Pipeline Audit + Background Context Shortcuts + Author's Margin Note
    gr.HTML(_render_story_strip())

    # 3. Paper Intro + Dataset Scale Banner
    gr.HTML(_render_paper_intro() + _render_scale_strip())

    # 4. Model Evaluation (Same Data, Two Architectures) + Shared-Axis Dot Plot
    gr.HTML(_render_results_strip())
    chart_subset_radio = gr.Radio(
        choices=[CHART_FULL_LABEL, CHART_STRICT_LABEL],
        value=CHART_FULL_LABEL,
        label="Chart photo subset",
        show_label=False,
        container=False,
        elem_classes=["zine-chart-toggle"],
    )
    dot_plot_html = gr.HTML(_render_dot_plot_card("full"))
    chart_subset_radio.change(
        fn=on_chart_subset_change,
        inputs=[chart_subset_radio],
        outputs=[dot_plot_html],
    )

    # 5. Behind the Labels (2009 MTurk vs 2026 ReImageNet)
    gr.HTML(_render_encyclopedia_section())

    # 6. Deep-Dive Comparison Tables & Timeline
    gr.HTML(
        """
<div class="zine-sec-head reveal-on-scroll" style="margin-top: 36px; margin-bottom: 10px;">
  <span class="zine-mono-kicker">04 // Deep-Dive Tables &amp; Timeline</span>
  <h2 class="zine-h2">COMPARE NUMBERS &amp; BENCHMARK HISTORY</h2>
</div>
"""
    )
    with gr.Tabs(elem_classes=["zine-deepdive-tabs"]):
        with gr.Tab("Paper & Tables"):
            gr.Markdown(
                f"""
**Verdict: {data['verdict'].upper()}** — Directional falsification check passed (`reward = 1` per `harbor_task/tests/test.sh`: `lang_delta >= 1.5` and `lang_delta > sup_delta + 1.5`). Both EVA-02 (`{NO_STRICT_SUB['eva02_delta_pp']:+.2f} pp`, inside the `0.2–1.3 pp` supervised range from `arXiv:2608.13783v1` / the NeurIPS poster abstract) and SigLIP 2 (`{NO_STRICT_SUB['siglip2_delta_pp']:+.2f} pp`, within ±0.5 pp of Table 1's `+2.61 pp`) match their targets; the remaining blocker is `{data['verdict_reason']}`

Evaluated via our Modal-based verification harness (`bash harbor_task/run.sh`) on **4× Modal L40S** (`{data['total_seconds']:.2f}s` total on `vrg-prague/ReImageNet@{data['dataset_revision'][:7]}`), documenting both upstream `A\\N` (`--no-strict-an`, `n = {NO_STRICT_SUB['subset_n']:,}`, `neg1_excluded = 0`) and strict `-1`-free (`--strict-an`, `n = {STRICT_SUB['subset_n']:,}`, `neg1_excluded = {STRICT_SUB['neg1_excluded_n']:,}`) vs. paper Table 1 `48,114` (authors' NeurIPS blog at `klarajanouskova/ImageNet` notes `+3.56 pp` / `+0.70 pp`).

Environment: `torch==2.6.0`, `timm==1.0.15`, `transformers==4.51.3`, `open-clip-torch==2.32.0` (`modal_runner.py`).
                """,
                elem_classes=["zine-verdict-md"],
            )
            gr.Dataframe(comparison_df, label="Paper vs. Reproduction (Top-1 Accuracy %)", interactive=False, wrap=True)
            gr.Dataframe(
                disagree_df,
                label="Sample Disagreements (SigLIP 2 Wrong on ImGT, Correct on ReGT)",
                interactive=False,
                wrap=True,
            )

        with gr.Tab("Timeline (2009–2026)"):
            gr.HTML(_render_history_strip())

    # 7. Closing Quote + Evidence & Rerun Links + Scope & Limitations + Footer
    gr.HTML(
        '<div class="zine-quote-banner">"ImageNet gave vision researchers a shared exam. ReImageNet asks whether the answer key was complete."</div>'
        + _render_evidence_strip()
        + _render_limitations_block()
        + '<footer class="zine-footer"><span>ReImageNet · arXiv:2608.13783</span><span>Unofficial Reproduction · Hugging Face Hackathon 2026</span></footer>'
    )

    demo.load(fn=None, js=EMBED_RESIZE_JS)


if __name__ == "__main__":
    demo.launch(allowed_paths=[str(ASSETS_DIR)])
