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
      <feComponentTransfer in="mono" result="subtle">
        <feFuncA type="linear" slope="0.06"/>
      </feComponentTransfer>
    </filter>
  </defs>
</svg>
"""


def story_panel_svg(panel_idx: int) -> str:
    """Return one of the 4 Kubašta-style 'Cow on a Beach' story panels."""
    if panel_idx == 1:
        # Panel 1: Cow in a Meadow (organic silhouette, hatching, separated fills/lines)
        return """
<svg viewBox="0 0 240 148" width="100%" role="img" aria-label="A cow standing on green grass; AI predicts cow">
  <rect width="240" height="148" fill="#FCFCFB"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="6" y="6" width="228" height="72" rx="3" fill="#BBCAD0"/>
    <path d="M 6,78 Q 120,69 234,78 L 234,142 L 6,142 Z" fill="#8E9E4F"/>
    <path d="M 6,104 Q 120,97 234,106 L 234,142 L 6,142 Z" fill="#AD9C67"/>
    <!-- Organic cow body & head in fills layer -->
    <path d="M 66,64 Q 68,54 78,52 L 86,52 Q 92,56 96,58 L 136,56 Q 148,57 148,70 L 146,88 Q 144,94 138,94 L 94,94 Q 84,94 82,82 L 74,74 Q 66,73 66,64 Z" fill="#FCFCFB"/>
    <ellipse cx="106" cy="70" rx="8" ry="5.5" fill="#433C35"/>
    <ellipse cx="129" cy="78" rx="6.5" ry="4.5" fill="#433C35"/>
    <ellipse cx="117" cy="86" rx="5" ry="3" fill="#433C35"/>
    <!-- Clipboard & speech tag -->
    <rect x="44" y="88" width="11" height="13" fill="#FCFCFB"/>
    <polygon points="150,14 226,14 226,38 164,38 156,46 156,38 150,38" fill="#E2CF47"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    <!-- Horizon & pasture hatching -->
    <path d="M 6,78 Q 44,74 82,76 M 150,76 Q 192,74 234,78"/>
    <path d="M 18,122 L 16,114 M 22,122 L 24,115 M 60,130 L 58,123 M 64,130 L 67,124 M 186,124 L 184,116 M 191,124 L 194,117 M 208,116 L 207,109"/>
    <!-- User-replaceable cow slot (ink outlines + belly hatching only) -->
    <g id="user-illustration-slot-cow-meadow">
      <path d="M 66,64 Q 68,54 78,52 L 86,52 Q 92,56 96,58 L 136,56 Q 148,57 148,70 L 146,88 Q 144,94 138,94 L 94,94 Q 84,94 82,82 L 74,74 Q 66,73 66,64 Z"/>
      <!-- Horns, ear, eye, nostril -->
      <path d="M 73,53 Q 69,46 72,44 M 82,52 Q 86,45 84,43"/>
      <path d="M 85,56 Q 90,56 89,61"/>
      <circle cx="74" cy="60" r="1.4" fill="#181517"/>
      <circle cx="69" cy="68" r="1" fill="#181517"/>
      <!-- Legs + hooves + tail -->
      <path d="M 92,94 L 90,114 M 99,94 L 101,114 M 128,94 L 126,114 M 139,94 L 141,114"/>
      <path d="M 88,114 L 92,114 M 99,114 L 103,114 M 124,114 L 128,114 M 139,114 L 143,114" stroke-width="2.2"/>
      <path d="M 148,64 Q 158,70 155,84 L 153,88"/>
      <!-- Belly hatching -->
      <path d="M 96,91 L 99,87 M 104,91 L 107,87 M 112,91 L 115,87" stroke="#433C35" stroke-width="1"/>
    </g>
    <!-- Stick-figure researcher -->
    <circle cx="33" cy="84" r="5.5"/>
    <path d="M 33,90 L 33,112 M 33,98 L 46,94 M 33,98 L 22,106 M 33,112 L 26,130 M 33,112 L 41,130"/>
    <rect x="44" y="88" width="11" height="13"/>
    <polygon points="150,14 226,14 226,38 164,38 156,46 156,38 150,38"/>
  </g>
  <g font-family="ui-monospace, Menlo, monospace">
    <text x="188" y="30" text-anchor="middle" font-size="9.5" font-weight="800" fill="#181517">COW · HIGH</text>
  </g>
  <rect width="240" height="148" filter="url(#kubasta-paper-grain)" pointer-events="none"/>
</svg>
"""
    if panel_idx == 2:
        # Panel 2: Cow on a Beach (Cobalt sea + wave crests, sand stipples, organic cow in fills/lines)
        return """
<svg viewBox="0 0 240 148" width="100%" role="img" aria-label="Same cow standing on a sandy beach; AI predicts beach and water instead of cow">
  <rect width="240" height="148" fill="#FCFCFB"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="6" y="6" width="228" height="44" rx="3" fill="#BBCAD0"/>
    <rect x="6" y="50" width="228" height="28" fill="#1477CB"/>
    <path d="M 6,62 Q 36,57 66,62 T 126,62 T 186,62 T 234,62 L 234,68 L 6,68 Z" fill="#BBCAD0"/>
    <path d="M 6,78 Q 120,72 234,78 L 234,142 L 6,142 Z" fill="#E2CF47"/>
    <!-- Cow silhouette in fills -->
    <path d="M 38,65 Q 40,55 50,53 L 58,53 Q 64,57 68,59 L 106,57 Q 116,58 116,71 L 114,88 Q 112,94 106,94 L 66,94 Q 56,94 54,83 L 46,75 Q 38,74 38,65 Z" fill="#FCFCFB"/>
    <ellipse cx="77" cy="71" rx="7.5" ry="5" fill="#433C35"/>
    <ellipse cx="98" cy="79" rx="6" ry="4.5" fill="#433C35"/>
    <!-- Circular zoom callout fill -->
    <circle cx="178" cy="68" r="44" fill="#FCFCFB"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    <!-- Horizon & shoreline continuing cleanly past cow -->
    <path d="M 6,50 L 130,50"/>
    <path d="M 14,59 Q 24,56 34,59 M 104,56 Q 118,53 130,56" stroke="#FCFCFB" stroke-width="1.3"/>
    <path d="M 6,78 L 40,78 M 116,78 L 132,78"/>
    <!-- Sand stipples & beach hatching -->
    <path d="M 48,128 L 52,128 M 62,132 L 66,132 M 136,126 L 140,126 M 156,133 L 160,133 M 192,129 L 196,129" stroke="#685E49" stroke-width="1.5"/>
    <!-- User-replaceable cow-on-beach slot (ink lines only) -->
    <g id="user-illustration-slot-cow-beach">
      <path d="M 38,65 Q 40,55 50,53 L 58,53 Q 64,57 68,59 L 106,57 Q 116,58 116,71 L 114,88 Q 112,94 106,94 L 66,94 Q 56,94 54,83 L 46,75 Q 38,74 38,65 Z"/>
      <path d="M 45,54 Q 41,47 44,45 M 54,53 Q 58,46 56,44"/>
      <circle cx="46" cy="61" r="1.4" fill="#181517"/>
      <path d="M 62,94 L 60,114 M 70,94 L 72,114 M 96,94 L 94,114 M 106,94 L 108,114"/>
      <path d="M 58,114 L 62,114 M 70,114 L 74,114 M 92,114 L 96,114 M 106,114 L 110,114" stroke-width="2.2"/>
      <path d="M 116,65 Q 124,72 121,85"/>
    </g>
    <!-- Stick figure -->
    <circle cx="20" cy="100" r="5"/>
    <path d="M 20,105 L 20,124 M 20,111 L 31,100 M 20,111 L 11,118 M 20,124 L 14,137 M 20,124 L 26,137"/>
    <!-- Circular inset callout + leader arrow -->
    <circle cx="178" cy="68" r="44" stroke-width="2"/>
    <path d="M 122,82 L 135,74" stroke-dasharray="3,2"/>
    <path d="M 164,34 Q 171,31 178,34 T 192,34" stroke="#1477CB" stroke-width="1.4"/>
  </g>
  <g font-family="ui-monospace, Menlo, monospace">
    <text x="178" y="51" text-anchor="middle" font-size="8.5" font-weight="800" fill="#1477CB">AI READS:</text>
    <text x="178" y="65" text-anchor="middle" font-size="9" font-weight="700" fill="#181517">BEACH · 97%</text>
    <text x="178" y="78" text-anchor="middle" font-size="9" font-weight="700" fill="#181517">WATER · 97%</text>
    <text x="178" y="95" text-anchor="middle" font-size="8.5" font-weight="800" fill="#D90908">NO COW</text>
  </g>
  <rect width="240" height="148" filter="url(#kubasta-paper-grain)" pointer-events="none"/>
</svg>
"""
    if panel_idx == 3:
        # Panel 3: One Photo, One Label (Seated Dalmatian + Cherries + ink-drawn tally card)
        return """
<svg viewBox="0 0 240 148" width="100%" role="img" aria-label="Photo containing both a Dalmatian and cherries, but only one label counts">
  <rect width="240" height="148" fill="#FCFCFB"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="10" y="12" width="130" height="124" rx="3" fill="#CFC6A8"/>
    <!-- Seated Dalmatian silhouette in fills -->
    <path d="M 40,122 L 44,82 Q 44,68 54,60 L 54,44 Q 56,34 68,34 Q 80,34 82,44 L 84,60 Q 94,68 96,84 L 100,122 Z" fill="#FCFCFB"/>
    <rect x="53" y="57" width="30" height="5" rx="2" fill="#D90908"/>
    <circle cx="56" cy="76" r="3.5" fill="#181517"/>
    <circle cx="76" cy="72" r="4" fill="#181517"/>
    <circle cx="66" cy="92" r="3" fill="#181517"/>
    <circle cx="82" cy="98" r="3.5" fill="#181517"/>
    <circle cx="54" cy="106" r="2.8" fill="#181517"/>
    <!-- Cherries + leaf in foreground -->
    <path d="M 112,72 Q 124,66 130,74 Q 122,80 112,72 Z" fill="#8E9E4F"/>
    <circle cx="96" cy="110" r="11" fill="#D90908"/>
    <circle cx="118" cy="114" r="11" fill="#B84A39"/>
    <!-- Answer key tally slip -->
    <rect x="148" y="20" width="82" height="104" rx="3" fill="#E2CF47"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    <rect x="10" y="12" width="130" height="124" rx="3"/>
    <g id="user-illustration-slot-dalmatian-cherry">
      <path d="M 40,122 L 44,82 Q 44,68 54,60 L 54,44 Q 56,34 68,34 Q 80,34 82,44 L 84,60 Q 94,68 96,84 L 100,122"/>
      <!-- Floppy ears, collar, muzzle, eyes, nose, front legs -->
      <path d="M 54,42 Q 42,50 45,64 Q 50,66 54,58 M 82,42 Q 94,50 91,64 Q 86,66 82,58"/>
      <rect x="53" y="57" width="30" height="5" rx="2"/>
      <circle cx="62" cy="45" r="1.4" fill="#181517"/>
      <circle cx="74" cy="45" r="1.4" fill="#181517"/>
      <ellipse cx="68" cy="52" rx="3.2" ry="2.2" fill="#181517"/>
      <path d="M 60,122 L 60,96 M 76,122 L 76,96"/>
      <!-- Ground hatching -->
      <path d="M 24,122 L 128,122 M 28,127 L 36,127 M 44,128 L 54,128" stroke="#433C35" stroke-width="1.2"/>
      <!-- Cherries + stems + leaf -->
      <circle cx="96" cy="110" r="11"/>
      <circle cx="118" cy="114" r="11"/>
      <path d="M 96,99 Q 106,76 112,72 Q 116,86 118,103"/>
      <path d="M 112,72 Q 124,66 130,74 Q 122,80 112,72 Z"/>
    </g>
    <!-- Rule tally slip with ink checkmark and red X -->
    <rect x="148" y="20" width="82" height="104" rx="3"/>
    <line x1="156" y1="58" x2="222" y2="58" stroke-width="1.2"/>
    <path d="M 157,76 L 160,80 L 166,72" stroke="#181517" stroke-width="2"/>
    <path d="M 157,94 L 164,101 M 164,94 L 157,101" stroke="#D90908" stroke-width="2"/>
  </g>
  <g font-family="ui-monospace, Menlo, monospace">
    <text x="189" y="38" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">OLD RULE:</text>
    <text x="189" y="50" text-anchor="middle" font-size="8.5" font-weight="700" fill="#181517">1 LABEL ONLY</text>
    <text x="196" y="79" text-anchor="middle" font-size="9" font-weight="800" fill="#181517">CHERRY</text>
    <text x="197" y="100" text-anchor="middle" font-size="8.5" font-weight="800" fill="#D90908">DALMATIAN</text>
  </g>
  <rect width="240" height="148" filter="url(#kubasta-paper-grain)" pointer-events="none"/>
</svg>
"""
    # Panel 4: ReImageNet re-grades 50,000 validation photos (48,484 with ReGT labels in our run)
    return """
<svg viewBox="0 0 240 148" width="100%" role="img" aria-label="Seven annotators re-checking 50,000 ImageNet validation photos, yielding 48,484 non-empty ReGT images">
  <rect width="240" height="148" fill="#FCFCFB"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="10" y="16" width="118" height="114" rx="3" fill="#DBDACF"/>
    <rect x="18" y="24" width="102" height="98" rx="3" fill="#FCFCFB"/>
    <rect x="26" y="46" width="86" height="16" rx="2" fill="#8E9E4F"/>
    <rect x="26" y="70" width="86" height="16" rx="2" fill="#E2CF47"/>
    <!-- Magnifying glass lens -->
    <circle cx="114" cy="34" r="11" fill="#BBCAD0"/>
    <!-- Stat bubbles -->
    <circle cx="184" cy="52" r="35" fill="#BBCAD0"/>
    <circle cx="184" cy="112" r="23" fill="#B84A39"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    <g id="user-illustration-slot-regrade">
      <rect x="10" y="16" width="118" height="114" rx="3"/>
      <rect x="18" y="24" width="102" height="98" rx="3"/>
      <!-- Magnifying glass -->
      <circle cx="114" cy="34" r="11"/>
      <path d="M 122,42 L 131,51" stroke-width="2.6"/>
      <!-- Stick-figure annotator -->
      <circle cx="139" cy="96" r="5"/>
      <path d="M 139,101 L 139,120 M 139,108 L 122,95 M 139,108 L 149,116 M 139,120 L 133,134 M 139,120 L 146,134"/>
      <path d="M 128,134 L 152,134" stroke="#433C35" stroke-width="1.2"/>
    </g>
    <circle cx="184" cy="52" r="35" stroke-width="2"/>
    <circle cx="184" cy="112" r="23" stroke-width="2"/>
  </g>
  <g font-family="ui-monospace, Menlo, monospace">
    <text x="69" y="39" text-anchor="middle" font-size="7.5" font-weight="800" fill="#181517">50,000 → 48,484</text>
    <text x="69" y="57" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">+ DALMATIAN</text>
    <text x="69" y="81" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">+ TRACTOR</text>
    <text x="69" y="105" text-anchor="middle" font-size="7.5" font-weight="700" fill="#433C35">7 ANNOTATORS + AI</text>
    <text x="184" y="48" text-anchor="middle" font-size="13" font-weight="800" fill="#181517">32.7%</text>
    <text x="184" y="62" text-anchor="middle" font-size="8" font-weight="700" fill="#181517">MULTI-LABEL</text>
    <text x="184" y="110" text-anchor="middle" font-size="10.5" font-weight="800" fill="#FCFCFB">~13%</text>
    <text x="184" y="121" text-anchor="middle" font-size="7.2" font-weight="700" fill="#FCFCFB">FLAWED</text>
  </g>
  <rect width="240" height="148" filter="url(#kubasta-paper-grain)" pointer-events="none"/>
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
  <rect width="860" height="250" rx="4" fill="#CFC6A8" stroke="#181517" stroke-width="2"/>
  <g id="fills" class="kubasta-fill" transform="translate(3, 2.5)">
    <!-- Left Hopper Silo + Funnel Chute -->
    <path d="M 20,34 L 208,34 L 208,186 L 178,214 L 50,214 L 20,186 Z" fill="#E2CF47"/>
    <!-- Swallowtail Ribbon Header -->
    <polygon points="26,18 202,18 195,30 202,42 26,42 33,30" fill="#D90908"/>
    <!-- Flow Bands -->
    <path d="M 208,86 L 316,86 L 364,66 L 690,66 L 690,104 L 364,104 L 316,112 L 208,112 Z" fill="#FCFCFB"/>
    <path d="M 208,132 L 316,132 L 364,152 L 690,152 L 690,190 L 364,190 L 316,158 L 208,158 Z" fill="#FCFCFB"/>
    <!-- Model Stations -->
    <rect x="364" y="46" width="184" height="74" rx="4" fill="#BBCAD0"/>
    <rect x="364" y="136" width="184" height="74" rx="4" fill="#DBDACF"/>
    <!-- Outcome Badges -->
    <circle cx="746" cy="85" r="42" fill="#1477CB"/>
    <circle cx="746" cy="171" r="42" fill="#D90908"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <!-- Hopper Silo + Chute -->
    <path d="M 20,34 L 208,34 L 208,186 L 178,214 L 50,214 L 20,186 Z"/>
    <polygon points="26,18 202,18 195,30 202,42 26,42 33,30"/>
    <line x1="36" y1="128" x2="192" y2="128" stroke-width="1.4" stroke-dasharray="4,3"/>
    <!-- Flow Bands outlines -->
    <path d="M 208,86 L 316,86 L 364,66 L 690,66 L 690,104 L 364,104 L 316,112 L 208,112 Z"/>
    <path d="M 208,132 L 316,132 L 364,152 L 690,152 L 690,190 L 364,190 L 316,158 L 208,158 Z"/>
    <!-- Flow arrows inside bands -->
    <path d="M 288,99 L 312,99 M 306,94 L 314,99 L 306,104"/>
    <path d="M 288,145 L 312,145 M 306,140 L 314,145 L 306,150"/>
    <path d="M 562,92 L 674,92 M 666,87 L 676,92 L 666,97"/>
    <path d="M 562,178 L 674,178 M 666,173 L 676,178 L 666,183"/>
    <!-- Model Stations + cylindrical edge hatching -->
    <rect x="364" y="46" width="184" height="74" rx="4"/>
    <path d="M 371,52 L 371,114 M 376,54 L 376,112" stroke="#433C35" stroke-width="1"/>
    <rect x="364" y="136" width="184" height="74" rx="4"/>
    <path d="M 371,142 L 371,204 M 376,144 L 376,202" stroke="#433C35" stroke-width="1"/>
    <!-- Outcome Circles -->
    <circle cx="746" cy="85" r="42" stroke-width="2"/>
    <circle cx="746" cy="171" r="42" stroke-width="2"/>
    <!-- Stick figure worker grounded with hand touching badge rim -->
    <circle cx="818" cy="134" r="6"/>
    <path d="M 818,140 L 818,168 M 818,148 L 781,110 M 818,148 L 833,158 M 818,168 L 809,192 M 818,168 L 829,192"/>
    <path d="M 796,192 L 842,192" stroke="#433C35" stroke-width="1.3"/>
  </g>
  <g id="labels" font-family="ui-monospace, Menlo, monospace">
    <text x="114" y="34" text-anchor="middle" font-size="10.5" font-weight="800" fill="#FCFCFB">MODAL L40S · RUN</text>
    <text x="114" y="76" text-anchor="middle" font-size="22" font-weight="800" fill="#181517">{an_count:,}</text>
    <text x="114" y="95" text-anchor="middle" font-size="10" font-weight="700" fill="#181517">RE-GRADED PHOTOS</text>
    <text x="114" y="112" text-anchor="middle" font-size="9.5" fill="#433C35">(out of {total_seen:,} val images)</text>
    <text x="114" y="150" text-anchor="middle" font-size="10.5" font-weight="800" fill="#181517">TEST.SH = PASS</text>
    <text x="114" y="168" text-anchor="middle" font-size="10" fill="#433C35">Runtime: {total_seconds:.0f}s</text>
    <text x="114" y="196" text-anchor="middle" font-size="9" font-weight="700" fill="#181517">SAME IMAGES · TWO KEYS</text>

    <text x="248" y="102" text-anchor="middle" font-size="8" font-weight="800" fill="#181517">48,484</text>
    <text x="248" y="148" text-anchor="middle" font-size="8" font-weight="800" fill="#181517">48,484</text>

    <text x="459" y="69" text-anchor="middle" font-size="10.5" font-weight="800" fill="#181517">SIGLIP 2 (ZERO-SHOT)</text>
    <text x="459" y="89" text-anchor="middle" font-size="11" font-weight="800" fill="#181517">{sig_imgt:.2f}% → {sig_regt:.2f}%</text>
    <text x="459" y="107" text-anchor="middle" font-size="8.5" fill="#433C35">Paper delta: +2.61 pp</text>

    <text x="459" y="159" text-anchor="middle" font-size="10.5" font-weight="800" fill="#181517">EVA-02-LARGE (SUPERVISED)</text>
    <text x="459" y="179" text-anchor="middle" font-size="11" font-weight="800" fill="#B84A39">{eva_imgt:.2f}% → {eva_regt:.2f}%</text>
    <text x="459" y="197" text-anchor="middle" font-size="8.5" fill="#433C35">Paper delta: +0.05 pp</text>

    <text x="618" y="80" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">RE-CREDITED</text>
    <text x="618" y="166" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">SLIGHT DIP</text>

    <text x="746" y="82" text-anchor="middle" font-size="15" font-weight="800" fill="#FCFCFB">{sig_delta:+.2f}</text>
    <text x="746" y="99" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FCFCFB">PTS</text>

    <text x="746" y="168" text-anchor="middle" font-size="15" font-weight="800" fill="#FCFCFB">{eva_delta:+.2f}</text>
    <text x="746" y="185" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FCFCFB">PTS</text>
  </g>
  <rect width="860" height="250" filter="url(#kubasta-paper-grain)" pointer-events="none"/>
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
  <rect width="240" height="130" rx="4" fill="#DBDACF" stroke="#181517" stroke-width="1.8"/>
  <g class="kubasta-fill" transform="translate(2.5, 2)">
    <g transform="translate(14, 20)">
      <rect x="0" y="0" width="24" height="20" rx="2" fill="#E2CF47"/>
      <rect x="28" y="4" width="24" height="20" rx="2" fill="#BBCAD0"/>
      <rect x="4" y="26" width="24" height="20" rx="2" fill="#B84A39"/>
      <rect x="32" y="30" width="24" height="20" rx="2" fill="#8E9E4F"/>
      <rect x="2" y="54" width="24" height="20" rx="2" fill="#AD9C67"/>
      <rect x="30" y="58" width="24" height="20" rx="2" fill="#FCFCFB"/>
    </g>
    <rect x="134" y="16" width="88" height="98" rx="3" fill="#FCFCFB"/>
  </g>
  <g class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.5">
    <g transform="translate(14, 20)">
      <rect x="0" y="0" width="24" height="20" rx="2"/>
      <path d="M 4,14 L 10,8 L 16,13 L 20,10" stroke-width="1"/>
      <rect x="28" y="4" width="24" height="20" rx="2"/>
      <circle cx="40" cy="14" r="4" stroke-width="1"/>
      <rect x="4" y="26" width="24" height="20" rx="2"/>
      <path d="M 9,39 L 15,31 L 22,39" stroke-width="1"/>
      <rect x="32" y="30" width="24" height="20" rx="2"/>
      <rect x="2" y="54" width="24" height="20" rx="2"/>
      <rect x="30" y="58" width="24" height="20" rx="2"/>
    </g>
    <!-- Stick figure curator -->
    <circle cx="96" cy="78" r="4.5"/>
    <path d="M 96,83 L 96,102 M 96,89 L 82,84 M 96,89 L 110,84 M 96,102 L 90,116 M 96,102 L 102,116"/>
    <path d="M 80,62 L 116,62" stroke-width="2"/>
    <polygon points="116,57 125,62 116,67" fill="#181517"/>
    <g transform="translate(134, 16)">
      <rect width="88" height="98" rx="3"/>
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
  <rect width="240" height="130" filter="url(#kubasta-paper-grain)" pointer-events="none"/>
</svg>
"""
    if panel_idx == 2:
        return """
<svg viewBox="0 0 240 130" width="100%" role="img" aria-label="2012 ILSVRC top-5 error drop from 26.2% to 15.3%">
  <rect width="240" height="130" rx="4" fill="#DBDACF" stroke="#181517" stroke-width="1.8"/>
  <g class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="34" y="28" width="42" height="76" rx="2" fill="#AD9C67"/>
    <rect x="104" y="59" width="42" height="45" rx="2" fill="#1477CB"/>
    <rect x="166" y="26" width="60" height="34" rx="2" fill="#FCFCFB"/>
  </g>
  <g class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.6">
    <line x1="20" y1="104" x2="220" y2="104"/>
    <rect x="34" y="28" width="42" height="76" rx="2"/>
    <path d="M 38,44 L 48,34 M 38,56 L 60,34 M 38,68 L 72,34 M 38,80 L 72,46 M 38,92 L 72,58 M 44,100 L 72,72" stroke="#433C35" stroke-width="0.9"/>
    <text x="55" y="22" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="11" font-weight="800" fill="#181517" stroke="none">26.2%</text>
    <text x="55" y="119" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9" font-weight="700" fill="#181517" stroke="none">RUNNER-UP</text>
    <rect x="104" y="59" width="42" height="45" rx="2"/>
    <path d="M 108,74 L 120,62 M 108,86 L 132,62 M 108,98 L 142,64 M 120,100 L 142,78" stroke="#181517" stroke-width="0.9"/>
    <text x="125" y="53" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="11" font-weight="800" fill="#1477CB" stroke="none">15.3%</text>
    <text x="125" y="119" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9" font-weight="800" fill="#181517" stroke="none">ALEXNET</text>
    <path d="M 152,28 L 160,28 L 160,59 L 152,59" stroke="#D90908" stroke-width="2"/>
    <rect x="166" y="26" width="60" height="34" rx="2"/>
    <text x="196" y="41" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="10" font-weight="800" fill="#D90908" stroke="none">-10.9 pp</text>
    <text x="196" y="53" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="8" fill="#433C35" stroke="none">top-5 error</text>
  </g>
  <rect width="240" height="130" filter="url(#kubasta-paper-grain)" pointer-events="none"/>
</svg>
"""
    return """
<svg viewBox="0 0 240 130" width="100%" role="img" aria-label="Exam sheet with a second valid label penciled in">
  <rect width="240" height="130" rx="4" fill="#DBDACF" stroke="#181517" stroke-width="1.8"/>
  <g class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="52" y="12" width="136" height="106" rx="3" fill="#FCFCFB"/>
    <!-- Drawn pencil body + ferrule -->
    <polygon points="154,104 176,82 182,88 160,110" fill="#E2CF47"/>
    <polygon points="176,82 182,76 188,82 182,88" fill="#B84A39"/>
    <polygon points="154,104 160,110 150,114" fill="#CFC6A8"/>
  </g>
  <g class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.6">
    <rect x="52" y="12" width="136" height="106" rx="3"/>
    <text x="64" y="30" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="800" fill="#181517" stroke="none">ANSWER KEY · 2026</text>
    <line x1="64" y1="36" x2="176" y2="36" stroke="#433C35" stroke-width="1"/>
    <text x="64" y="54" font-family="ui-monospace, Menlo, monospace" font-size="9" fill="#181517" stroke="none">1. plow</text>
    <text x="112" y="54" font-family="ui-monospace, Menlo, monospace" font-size="9" font-weight="800" fill="#D90908" stroke="none">+ tractor</text>
    <path d="M 109,58 L 168,58" stroke="#D90908" stroke-width="1.2" stroke-dasharray="3,2"/>
    <text x="64" y="76" font-family="ui-monospace, Menlo, monospace" font-size="8.5" fill="#685E49" stroke="none">stopwatch</text>
    <line x1="63" y1="73" x2="112" y2="73" stroke="#D90908" stroke-width="1.4"/>
    <text x="118" y="76" font-family="ui-monospace, Menlo, monospace" font-size="8.5" font-weight="800" fill="#D90908" stroke="none">digital watch</text>
    <text x="64" y="98" font-family="ui-monospace, Menlo, monospace" font-size="8.5" fill="#181517" stroke="none">+ bounding boxes</text>
    <!-- Pencil outline + graphite tip -->
    <polygon points="154,104 176,82 182,88 160,110"/>
    <polygon points="176,82 182,76 188,82 182,88"/>
    <polygon points="154,104 160,110 150,114"/>
    <polygon points="152,110 154,112 150,114" fill="#181517"/>
  </g>
  <rect width="240" height="130" filter="url(#kubasta-paper-grain)" pointer-events="none"/>
</svg>
"""
