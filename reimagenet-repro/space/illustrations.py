"""Kubašta-styled SVG illustrations & specimen plates for the ReImageNet explainer.

Follows .agents/skills/kubasta-style/SKILL.md:
- Strict palette from palette.json (flat fills only, no gradients, no drop shadows).
- Separate fill (<g class="kubasta-fill" transform="translate(2.5, 2)">) and ink
  (<g class="kubasta-ink" filter="url(#kubasta-ink-wobble)">) layers for authentic
  mid-century print misregistration.
- Stick-figure researchers/workers and <g id="user-illustration-slot-*"> markers
  so the author can swap in hand-drawn SVGs anytime.
"""

from __future__ import annotations

import html
from pathlib import Path

ASSETS_DIR = Path(__file__).parent / "assets"


def _asset_url(filename: str) -> str:
    """Return Gradio static-path URL for an optimized WebP asset."""
    return f"/gradio_api/file=assets/{filename}"


def kubasta_svg_defs() -> str:
    """Shared hidden SVG filter definitions for ink wobble and paper grain."""
    return """
<svg style="position:absolute;width:0;height:0;overflow:hidden;" aria-hidden="true">
  <defs>
    <filter id="kubasta-ink-wobble" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="turbulence" baseFrequency="0.025" numOctaves="2" seed="7" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="1.4" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
    <filter id="kubasta-paper-grain" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="3" seed="11" result="grain"/>
      <feColorMatrix type="saturate" values="0" in="grain" result="mono"/>
    </filter>
  </defs>
</svg>
"""


def story_panel_svg(panel_idx: int) -> str:
    """Return one of the 4 Kubašta-style 'Cow on a Beach' story panels."""
    if panel_idx == 1:
        # Panel 1: Cow in a Meadow -> AI nails it
        return """
<svg viewBox="0 0 240 148" width="100%" role="img" aria-label="A cow standing on green grass; AI correctly predicts cow">
  <rect width="240" height="148" rx="8" fill="#FCFCFB" stroke="#181517" stroke-width="2"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="6" y="6" width="228" height="72" rx="4" fill="#BBCAD0"/>
    <path d="M 6,74 Q 120,62 234,74 L 234,140 L 6,140 Z" fill="#8E9E4F"/>
    <path d="M 6,96 Q 120,88 234,98 L 234,140 L 6,140 Z" fill="#AD9C67"/>
    <!-- Cow flat body -->
    <rect x="76" y="54" width="66" height="36" rx="8" fill="#FCFCFB"/>
    <rect x="60" y="48" width="22" height="20" rx="5" fill="#FCFCFB"/>
    <!-- Cow spots -->
    <ellipse cx="96" cy="68" rx="10" ry="7" fill="#433C35"/>
    <ellipse cx="122" cy="76" rx="8" ry="6" fill="#433C35"/>
    <!-- Speech badge -->
    <rect x="148" y="14" width="76" height="28" rx="14" fill="#E2CF47"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <path d="M 6,74 Q 120,62 234,74"/>
    <!-- Grass hatching -->
    <path d="M 24,116 L 22,108 M 28,116 L 30,109 M 196,120 L 194,112 M 202,120 L 205,113"/>
    <!-- User-replaceable cow slot -->
    <g id="user-illustration-slot-cow-meadow">
      <rect x="76" y="54" width="66" height="36" rx="8"/>
      <rect x="60" y="48" width="22" height="20" rx="5"/>
      <path d="M 64,48 L 60,41 M 78,48 L 82,42"/>
      <circle cx="67" cy="56" r="1.5" fill="#181517"/>
      <path d="M 84,90 L 84,110 M 96,90 L 96,110 M 122,90 L 122,110 M 134,90 L 134,110"/>
      <path d="M 142,60 Q 152,68 148,82"/>
    </g>
    <!-- Stick-figure researcher -->
    <circle cx="34" cy="80" r="6"/>
    <path d="M 34,86 L 34,110 M 34,94 L 48,90 M 34,94 L 22,102 M 34,110 L 27,128 M 34,110 L 42,128"/>
    <rect x="46" y="84" width="10" height="13" fill="#FCFCFB"/>
    <!-- Callout bubble -->
    <rect x="148" y="14" width="76" height="28" rx="14"/>
    <text x="186" y="32" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9" font-weight="800" fill="#181517" stroke="none">COW · HIGH</text>
  </g>
</svg>
"""
    if panel_idx == 2:
        # Panel 2: Cow on a Beach -> AI misses the cow
        return """
<svg viewBox="0 0 240 148" width="100%" role="img" aria-label="Same cow standing on a sandy beach; AI predicts beach and water instead of cow">
  <rect width="240" height="148" rx="8" fill="#FCFCFB" stroke="#181517" stroke-width="2"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="6" y="6" width="228" height="44" rx="4" fill="#BBCAD0"/>
    <rect x="6" y="48" width="228" height="28" fill="#1477CB"/>
    <path d="M 6,76 Q 120,68 234,76 L 234,140 L 6,140 Z" fill="#E2CF47"/>
    <!-- Cow flat body -->
    <rect x="46" y="56" width="64" height="34" rx="8" fill="#FCFCFB"/>
    <rect x="30" y="50" width="22" height="19" rx="5" fill="#FCFCFB"/>
    <ellipse cx="66" cy="69" rx="9" ry="7" fill="#433C35"/>
    <ellipse cx="92" cy="77" rx="8" ry="5" fill="#433C35"/>
    <!-- Circular zoom bubble -->
    <circle cx="178" cy="64" r="44" fill="#FCFCFB"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <path d="M 6,48 L 234,48"/>
    <path d="M 16,60 Q 34,54 52,60 M 76,62 Q 94,56 112,62"/>
    <path d="M 6,76 Q 120,68 234,76"/>
    <!-- User-replaceable cow-on-beach slot -->
    <g id="user-illustration-slot-cow-beach">
      <rect x="46" y="56" width="64" height="34" rx="8"/>
      <rect x="30" y="50" width="22" height="19" rx="5"/>
      <path d="M 34,50 L 30,43 M 48,50 L 52,44"/>
      <circle cx="37" cy="58" r="1.5" fill="#181517"/>
      <path d="M 54,90 L 54,110 M 66,90 L 66,110 M 90,90 L 90,110 M 102,90 L 102,110"/>
      <path d="M 110,62 Q 119,70 115,82"/>
    </g>
    <!-- Stick figure scratching head -->
    <circle cx="24" cy="96" r="5.5"/>
    <path d="M 24,102 L 24,122 M 24,108 L 32,94 M 24,108 L 15,116 M 24,122 L 18,136 M 24,122 L 30,136"/>
    <!-- Circular inset callout -->
    <circle cx="178" cy="64" r="44" stroke-width="2.2"/>
    <path d="M 122,74 L 134,68" stroke-dasharray="3,2"/>
    <text x="178" y="47" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="800" fill="#1477CB" stroke="none">AI READS:</text>
    <text x="178" y="61" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9" font-weight="700" fill="#181517" stroke="none">BEACH · 97%</text>
    <text x="178" y="74" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9" font-weight="700" fill="#181517" stroke="none">WATER · 97%</text>
    <text x="178" y="90" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="800" fill="#D90908" stroke="none">NO COW!</text>
  </g>
</svg>
"""
    if panel_idx == 3:
        # Panel 3: One Photo, One Label (Dalmatian + Cherries)
        return """
<svg viewBox="0 0 240 148" width="100%" role="img" aria-label="Photo containing both a Dalmatian and cherries, but only one label counts">
  <rect width="240" height="148" rx="8" fill="#FCFCFB" stroke="#181517" stroke-width="2"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="12" y="12" width="128" height="122" rx="4" fill="#CFC6A8"/>
    <!-- Dalmatian silhouette -->
    <path d="M 38,118 L 42,60 Q 44,44 62,44 L 82,44 Q 96,44 98,62 L 102,118 Z" fill="#FCFCFB"/>
    <circle cx="56" cy="64" r="3.5" fill="#181517"/>
    <circle cx="74" cy="58" r="4" fill="#181517"/>
    <circle cx="84" cy="76" r="3" fill="#181517"/>
    <circle cx="58" cy="84" r="4" fill="#181517"/>
    <!-- Cherries in foreground -->
    <circle cx="96" cy="108" r="11" fill="#D90908"/>
    <circle cx="118" cy="112" r="11" fill="#B84A39"/>
    <!-- Answer key card -->
    <rect x="150" y="22" width="78" height="100" rx="4" fill="#E2CF47"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <rect x="12" y="12" width="128" height="122" rx="4"/>
    <g id="user-illustration-slot-dalmatian-cherry">
      <path d="M 38,118 L 42,60 Q 44,44 62,44 L 82,44 Q 96,44 98,62 L 102,118"/>
      <path d="M 46,48 L 36,64 L 44,70 M 94,48 L 104,64 L 96,70"/>
      <circle cx="62" cy="54" r="1.5" fill="#181517"/>
      <circle cx="78" cy="54" r="1.5" fill="#181517"/>
      <ellipse cx="70" cy="62" rx="3.5" ry="2.5" fill="#181517"/>
      <circle cx="96" cy="108" r="11"/>
      <circle cx="118" cy="112" r="11"/>
      <path d="M 96,97 Q 106,76 112,72 Q 116,86 118,101"/>
    </g>
    <!-- Rule card -->
    <rect x="150" y="22" width="78" height="100" rx="4"/>
    <text x="189" y="41" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="800" fill="#181517" stroke="none">OLD RULE:</text>
    <text x="189" y="54" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="700" fill="#181517" stroke="none">1 LABEL ONLY</text>
    <line x1="160" y1="62" x2="218" y2="62" stroke-width="1.2"/>
    <text x="189" y="79" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9.5" font-weight="800" fill="#181517" stroke="none">✓ CHERRY</text>
    <text x="189" y="98" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="800" fill="#D90908" stroke="none">✗ DALMATIAN</text>
  </g>
</svg>
"""
    # Panel 4: ReImageNet re-grades 50,000 validation photos (48,484 with ReGT labels in our run)
    return """
<svg viewBox="0 0 240 148" width="100%" role="img" aria-label="Seven annotators re-checking 50,000 ImageNet validation photos, yielding 48,484 non-empty ReGT images">
  <rect width="240" height="148" rx="8" fill="#FCFCFB" stroke="#181517" stroke-width="2"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="12" y="18" width="116" height="112" rx="4" fill="#DBDACF"/>
    <rect x="20" y="26" width="100" height="96" rx="4" fill="#FCFCFB"/>
    <!-- Highlight bands on card -->
    <rect x="28" y="48" width="84" height="16" rx="2" fill="#8E9E4F"/>
    <rect x="28" y="72" width="84" height="16" rx="2" fill="#E2CF47"/>
    <!-- Circular stat badge -->
    <circle cx="182" cy="54" r="36" fill="#BBCAD0"/>
    <circle cx="182" cy="112" r="22" fill="#B84A39"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <rect x="12" y="18" width="116" height="112" rx="4"/>
    <rect x="20" y="26" width="100" height="96" rx="4"/>
    <text x="70" y="41" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="7.5" font-weight="800" fill="#181517" stroke="none">50,000 → 48,484</text>
    <text x="70" y="59" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="800" fill="#181517" stroke="none">+ DALMATIAN</text>
    <text x="70" y="83" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="800" fill="#181517" stroke="none">+ TRACTOR</text>
    <text x="70" y="106" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="7.5" font-weight="700" fill="#433C35" stroke="none">7 ANNOTATORS + AI</text>
    <!-- Stick figure annotator -->
    <circle cx="138" cy="96" r="5"/>
    <path d="M 138,101 L 138,120 M 138,108 L 122,96 M 138,108 L 148,116 M 138,120 L 132,134 M 138,120 L 145,134"/>
    <!-- Stat bubbles -->
    <circle cx="182" cy="54" r="36" stroke-width="2"/>
    <text x="182" y="50" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="13" font-weight="800" fill="#181517" stroke="none">32.7%</text>
    <text x="182" y="64" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="8" font-weight="700" fill="#181517" stroke="none">MULTI-LABEL</text>
    <circle cx="182" cy="112" r="22" stroke-width="2"/>
    <text x="182" y="110" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="10.5" font-weight="800" fill="#FCFCFB" stroke="none">~13%</text>
    <text x="182" y="121" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="7" font-weight="700" fill="#FCFCFB" stroke="none">WRONG/N</text>
  </g>
</svg>
"""


def pipeline_flow_svg(
    sig_imgt: float,
    sig_regt: float,
    sig_delta: float,
    eva_imgt: float,
    eva_regt: float,
    eva_delta: float,
    an_count: int,
    total_seen: int,
    total_seconds: float,
) -> str:
    """Kubašta-inspired flow-band diagram (02-recycling-flow / 04-oil-refinery-pipeline)
    showing the same 48,484 photos flowing from ImageNet to ReImageNet on Modal L40S.
    """
    return f"""
<svg viewBox="0 0 860 250" width="100%" role="img" aria-label="Flow diagram of {an_count:,} images out of {total_seen:,} tested on Modal L40S: SigLIP 2 changed {sig_delta:+.2f} percentage points ({sig_imgt:.2f}% to {sig_regt:.2f}%) and EVA-02-Large changed {eva_delta:+.2f} percentage points ({eva_imgt:.2f}% to {eva_regt:.2f}%)">
  <rect width="860" height="250" rx="8" fill="#CFC6A8" stroke="#181517" stroke-width="2"/>
  <g id="fills" class="kubasta-fill" transform="translate(3, 2.5)">
    <!-- Left Hopper: Modal L40S Run -->
    <rect x="20" y="34" width="188" height="180" rx="8" fill="#E2CF47"/>
    <!-- Flow Bands -->
    <path d="M 208,92 L 320,92 L 380,68 L 690,68 L 690,104 L 380,104 L 320,116 L 208,116 Z" fill="#FCFCFB"/>
    <path d="M 208,132 L 320,132 L 380,154 L 690,154 L 690,190 L 380,190 L 320,156 L 208,156 Z" fill="#FCFCFB"/>
    <!-- Model Filter Boxes -->
    <rect x="372" y="54" width="166" height="62" rx="6" fill="#BBCAD0"/>
    <rect x="372" y="140" width="166" height="62" rx="6" fill="#DBDACF"/>
    <!-- Outcome Badges -->
    <circle cx="748" cy="84" r="42" fill="#0A467A"/>
    <circle cx="748" cy="174" r="42" fill="#9E3424"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <!-- Hopper box -->
    <rect x="20" y="34" width="188" height="180" rx="8"/>
    <rect x="32" y="22" width="164" height="24" rx="4" fill="#D90908"/>
    <line x1="36" y1="128" x2="192" y2="128" stroke-width="1.4" stroke-dasharray="4,3"/>
    <!-- Flow Bands outlines -->
    <path d="M 208,92 L 320,92 L 380,68 L 690,68 L 690,104 L 380,104 L 320,116 L 208,116 Z"/>
    <path d="M 208,132 L 320,132 L 380,154 L 690,154 L 690,190 L 380,190 L 320,156 L 208,156 Z"/>
    <!-- Flow arrows inside bands -->
    <path d="M 244,104 L 296,104 M 290,99 L 298,104 L 290,109"/>
    <path d="M 244,144 L 296,144 M 290,139 L 298,144 L 290,149"/>
    <path d="M 558,86 L 672,86 M 664,81 L 674,86 L 664,91"/>
    <path d="M 558,172 L 672,172 M 664,167 L 674,172 L 664,177"/>
    <!-- Model boxes -->
    <rect x="372" y="54" width="166" height="62" rx="6"/>
    <rect x="372" y="140" width="166" height="62" rx="6"/>
    <!-- Outcome Circles -->
    <circle cx="748" cy="84" r="42" stroke-width="2.2"/>
    <circle cx="748" cy="174" r="42" stroke-width="2.2"/>
    <!-- Stick figure worker -->
    <circle cx="818" cy="128" r="6"/>
    <path d="M 818,134 L 818,162 M 818,142 L 792,112 M 818,142 L 832,152 M 818,162 L 810,184 M 818,162 L 828,184"/>
  </g>
  <g id="labels" font-family="ui-monospace, Menlo, monospace">
    <text x="114" y="38" text-anchor="middle" font-size="10.5" font-weight="800" fill="#FCFCFB">MODAL L40S · RUN</text>
    <text x="114" y="76" text-anchor="middle" font-size="22" font-weight="800" fill="#181517">{an_count:,}</text>
    <text x="114" y="95" text-anchor="middle" font-size="10" font-weight="700" fill="#181517">RE-GRADED PHOTOS</text>
    <text x="114" y="112" text-anchor="middle" font-size="9.5" fill="#433C35">(out of {total_seen:,} val images)</text>
    <text x="114" y="150" text-anchor="middle" font-size="10.5" font-weight="800" fill="#181517">TEST.SH = PASS</text>
    <text x="114" y="168" text-anchor="middle" font-size="10" fill="#433C35">Runtime: {total_seconds:.0f}s</text>
    <text x="114" y="196" text-anchor="middle" font-size="9" font-weight="700" fill="#181517">SAME IMAGES · TWO KEYS</text>

    <text x="455" y="74" text-anchor="middle" font-size="11" font-weight="800" fill="#181517">SIGLIP 2 (GENERAL AI)</text>
    <text x="455" y="92" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0A467A">{sig_imgt:.2f}% → {sig_regt:.2f}%</text>
    <text x="455" y="107" text-anchor="middle" font-size="8.5" fill="#433C35">Zero-shot image+text</text>

    <text x="455" y="160" text-anchor="middle" font-size="11" font-weight="800" fill="#181517">EVA-02 (QUIZ-TRAINED)</text>
    <text x="455" y="178" text-anchor="middle" font-size="10.5" font-weight="700" fill="#9E3424">{eva_imgt:.2f}% → {eva_regt:.2f}%</text>
    <text x="455" y="193" text-anchor="middle" font-size="8.5" fill="#433C35">IN-1k supervised</text>

    <text x="614" y="80" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">RE-CREDITED</text>
    <text x="614" y="166" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">SLIGHT DIP</text>

    <text x="748" y="81" text-anchor="middle" font-size="15" font-weight="800" fill="#FCFCFB">{sig_delta:+.2f}</text>
    <text x="748" y="98" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FCFCFB">PTS</text>

    <text x="748" y="171" text-anchor="middle" font-size="15" font-weight="800" fill="#FCFCFB">{eva_delta:+.2f}</text>
    <text x="748" y="188" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FCFCFB">PTS</text>
  </g>
</svg>
"""


def render_specimen_plate(case_key: str) -> str:
    """Return a static specimen photo plate (never re-rendered on answer-key flip)."""
    specs = {
        "plow_tractor": (
            "plow_tractor.webp",
            "ILSVRC2012_val_00027610",
            "CC BY-SA 4.0 · WIKIMEDIA",
            "Both a tractor and a plow appear in the frame.",
        ),
        "stopwatch_watch": (
            "digital_watch.webp",
            "ILSVRC2012_val_00049993",
            "CC BY-SA 4.0 · WIKIMEDIA",
            "A digital wristwatch with an alarm/chronograph mode.",
        ),
        "crab_species": (
            "rock_crab.webp",
            "ILSVRC2012_val_00049598",
            "CC BY-SA 2.0 · WIKIMEDIA",
            "Symmetrical claws and notched carapace: an Atlantic rock crab (Cancer irroratus).",
        ),
        "crab_eva_reverse": (
            "rock_crab.webp",
            "ILSVRC2012_val_00049598",
            "CC BY-SA 2.0 · WIKIMEDIA",
            "Atlantic rock crab (Cancer irroratus) with symmetrical claws, graded here for EVA-02-Large.",
        ),
    }
    filename, specimen_id, credit, caption = specs[case_key]
    img_url = _asset_url(filename)
    return f"""
<div class="fg-specimen-card">
  <div class="fg-specimen-top">
    <span class="fg-mono fg-specimen-id">STAND-IN FOR · {specimen_id}</span>
    <span class="fg-mono fg-specimen-credit">{credit}</span>
  </div>
  <div class="fg-photo-frame">
    <img src="{img_url}" alt="{html.escape(caption, quote=True)}" class="fg-specimen-img" loading="eager" />
  </div>
  <div class="fg-reconstruction-note">
    <strong>Representative photo</strong> (CC-licensed stand-in for ImageNet item #{specimen_id.split('_')[-1]}, not the original ILSVRC2012 file) — {html.escape(caption)}
  </div>
</div>
"""


def render_annotation_overlay(case_key: str, answer_key_mode: str) -> str:
    """Return the key-dependent annotation callout bar that updates on answer-key flip."""
    is_revised = answer_key_mode == "revised"
    if case_key == "plow_tractor":
        pred_txt = "On original JPEG, model predicted: tractor (#866)"
        key_txt = "Revised key: plow + tractor" if is_revised else "Original key: only plow"
    elif case_key == "stopwatch_watch":
        pred_txt = "On original JPEG, model predicted: digital watch (#531)"
        key_txt = "Revised key: digital watch" if is_revised else "Original key: stopwatch"
    elif case_key == "crab_species":
        pred_txt = "On original JPEG, model predicted: rock crab (#119)"
        key_txt = "Revised key: rock crab" if is_revised else "Original key: fiddler crab"
    else:
        pred_txt = "On original JPEG, EVA-02 predicted: fiddler crab (#120)"
        key_txt = "Revised key: rock crab (#119)" if is_revised else "Original key: fiddler crab (#120)"

    key_cls = "fg-callout-revised" if is_revised else "fg-callout-orig"
    return f"""
<div class="fg-callout-bar" aria-live="polite" aria-atomic="true">
  <span class="fg-callout-pill fg-callout-pred">{pred_txt}</span>
  <span class="fg-callout-pill {key_cls}">{key_txt}</span>
</div>
"""


def history_panel_svg(panel_idx: int) -> str:
    """Return one of the three Kubašta-styled cornerstone history SVGs."""
    if panel_idx == 1:
        return """
<svg viewBox="0 0 240 130" width="100%" role="img" aria-label="Wall of image cards turning into one standardized exam sheet">
  <rect width="240" height="130" rx="6" fill="#DBDACF" stroke="#181517" stroke-width="1.8"/>
  <g class="kubasta-fill" transform="translate(2.5, 2)">
    <g transform="translate(14, 22)">
      <rect x="0" y="0" width="24" height="20" rx="2" fill="#E2CF47"/>
      <rect x="28" y="4" width="24" height="20" rx="2" fill="#BBCAD0"/>
      <rect x="4" y="26" width="24" height="20" rx="2" fill="#B84A39"/>
      <rect x="32" y="30" width="24" height="20" rx="2" fill="#8E9E4F"/>
      <rect x="2" y="54" width="24" height="20" rx="2" fill="#AD9C67"/>
      <rect x="30" y="58" width="24" height="20" rx="2" fill="#FCFCFB"/>
    </g>
    <rect x="134" y="16" width="88" height="98" rx="4" fill="#FCFCFB"/>
  </g>
  <g class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.5">
    <g transform="translate(14, 22)">
      <rect x="0" y="0" width="24" height="20" rx="2"/>
      <rect x="28" y="4" width="24" height="20" rx="2"/>
      <rect x="4" y="26" width="24" height="20" rx="2"/>
      <rect x="32" y="30" width="24" height="20" rx="2"/>
      <rect x="2" y="54" width="24" height="20" rx="2"/>
      <rect x="30" y="58" width="24" height="20" rx="2"/>
    </g>
    <path d="M 80,65 L 116,65" stroke-width="2"/>
    <polygon points="116,60 125,65 116,70" fill="#181517"/>
    <g transform="translate(134, 16)">
      <rect width="88" height="98" rx="4"/>
      <text x="10" y="18" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="800" fill="#181517" stroke="none">ILSVRC EXAM</text>
      <line x1="10" y1="24" x2="78" y2="24" stroke="#433C35" stroke-width="1"/>
      <rect x="10" y="32" width="10" height="10"/>
      <path d="M 12,37 L 14,40 L 19,34" stroke="#1477CB" stroke-width="1.8"/>
      <line x1="25" y1="37" x2="74" y2="37" stroke="#685E49" stroke-width="2"/>
      <rect x="10" y="50" width="10" height="10"/>
      <line x1="25" y1="55" x2="70" y2="55" stroke="#685E49" stroke-width="2"/>
      <rect x="10" y="68" width="10" height="10"/>
      <line x1="25" y1="73" x2="66" y2="73" stroke="#685E49" stroke-width="2"/>
      <text x="10" y="90" font-family="ui-monospace, Menlo, monospace" font-size="7.5" fill="#433C35" stroke="none">1,000 CLASSES</text>
    </g>
  </g>
</svg>
"""
    if panel_idx == 2:
        return """
<svg viewBox="0 0 240 130" width="100%" role="img" aria-label="2012 ILSVRC top-5 error drop from 26.2% to 15.3%">
  <rect width="240" height="130" rx="6" fill="#DBDACF" stroke="#181517" stroke-width="1.8"/>
  <g class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="44" y="28" width="42" height="76" rx="2" fill="#AD9C67"/>
    <rect x="116" y="59" width="42" height="45" rx="2" fill="#1477CB"/>
  </g>
  <g class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.6">
    <line x1="24" y1="104" x2="216" y2="104"/>
    <rect x="44" y="28" width="42" height="76" rx="2"/>
    <text x="65" y="22" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="11" font-weight="800" fill="#433C35" stroke="none">26.2%</text>
    <text x="65" y="119" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9" font-weight="700" fill="#181517" stroke="none">RUNNER-UP</text>
    <rect x="116" y="59" width="42" height="45" rx="2"/>
    <text x="137" y="53" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="11" font-weight="800" fill="#0A467A" stroke="none">15.3%</text>
    <text x="137" y="119" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9" font-weight="800" fill="#181517" stroke="none">ALEXNET</text>
    <path d="M 164,28 L 172,28 L 172,59 L 164,59" stroke="#9E3424" stroke-width="2"/>
    <text x="177" y="41" font-family="ui-monospace, Menlo, monospace" font-size="10" font-weight="800" fill="#9E3424" stroke="none">-10.9 pp</text>
    <text x="177" y="53" font-family="ui-monospace, Menlo, monospace" font-size="8" fill="#433C35" stroke="none">top-5 error</text>
  </g>
</svg>
"""
    return """
<svg viewBox="0 0 240 130" width="100%" role="img" aria-label="Exam sheet with a second valid label penciled in">
  <rect width="240" height="130" rx="6" fill="#DBDACF" stroke="#181517" stroke-width="1.8"/>
  <g class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="56" y="12" width="128" height="106" rx="4" fill="#FCFCFB"/>
    <path d="M 158,104 L 174,88 L 178,92 L 162,108 Z" fill="#E2CF47"/>
  </g>
  <g class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.6">
    <rect x="56" y="12" width="128" height="106" rx="4"/>
    <text x="68" y="30" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="800" fill="#181517" stroke="none">ANSWER KEY · 2026</text>
    <line x1="68" y1="36" x2="172" y2="36" stroke="#433C35" stroke-width="1"/>
    <text x="68" y="54" font-family="ui-monospace, Menlo, monospace" font-size="9" fill="#181517" stroke="none">1. plow</text>
    <text x="114" y="54" font-family="ui-monospace, Menlo, monospace" font-size="9" font-weight="800" fill="#D90908" stroke="none">+ tractor</text>
    <path d="M 111,58 L 170,58" stroke="#D90908" stroke-width="1.2" stroke-dasharray="3,2"/>
    <text x="68" y="76" font-family="ui-monospace, Menlo, monospace" font-size="8.5" fill="#685E49" stroke="none" text-decoration="line-through">stopwatch</text>
    <text x="122" y="76" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="800" fill="#D90908" stroke="none">digital watch</text>
    <text x="68" y="98" font-family="ui-monospace, Menlo, monospace" font-size="8.5" fill="#181517" stroke="none">+ bounding boxes</text>
    <path d="M 158,104 L 174,88 L 178,92 L 162,108 Z"/>
  </g>
</svg>
"""
