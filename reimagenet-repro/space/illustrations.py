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
    """Return Gradio static-path URL for an optimized WebP asset with cache-busting."""
    asset_path = ASSETS_DIR / filename
    version = int(asset_path.stat().st_mtime) if asset_path.exists() else 0
    return f"/gradio_api/file={asset_path.resolve()}?v={version}"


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
    """Return one of the 4 story panels (clean vector cow plates for 1-2, vector SVGs for 3-4)."""
    if panel_idx == 1:
        return """
<svg viewBox="0 0 320 180" width="100%" role="img" aria-label="Clean vector illustration of a brown and white cow standing in a green alpine meadow">
  <rect width="320" height="180" fill="#FAF6EE"/>
  <!-- Sky & distant alpine peaks -->
  <path d="M0 105 L65 48 L125 92 L195 38 L265 88 L320 55 L320 120 L0 120 Z" fill="#EFE6D8"/>
  <path d="M0 105 L65 48 L125 92 L195 38 L265 88 L320 55" fill="none" stroke="#1E1A17" stroke-width="1.5" stroke-linejoin="round"/>
  <!-- Green alpine meadow -->
  <path d="M0 112 Q90 98 180 110 T320 104 L320 180 L0 180 Z" fill="#6D8B58"/>
  <path d="M0 112 Q90 98 180 110 T320 104" fill="none" stroke="#1E1A17" stroke-width="1.5"/>
  <!-- Wooden fence posts -->
  <g stroke="#1E1A17" stroke-width="1.5" fill="#EFE6D8">
    <rect x="22" y="102" width="6" height="32" rx="1"/>
    <rect x="78" y="100" width="6" height="32" rx="1"/>
    <line x1="12" y1="111" x2="96" y2="109"/>
    <line x1="12" y1="122" x2="96" y2="120"/>
  </g>
  <!-- Clean geometric cow -->
  <g transform="translate(118, 66)">
    <!-- Legs -->
    <rect x="18" y="54" width="8" height="28" rx="2" fill="#FAF6EE" stroke="#1E1A17" stroke-width="1.6"/>
    <rect x="34" y="54" width="8" height="28" rx="2" fill="#EFE6D8" stroke="#1E1A17" stroke-width="1.6"/>
    <rect x="74" y="54" width="8" height="28" rx="2" fill="#FAF6EE" stroke="#1E1A17" stroke-width="1.6"/>
    <rect x="88" y="54" width="8" height="28" rx="2" fill="#EFE6D8" stroke="#1E1A17" stroke-width="1.6"/>
    <!-- Tail -->
    <path d="M100 22 Q115 28 112 52" fill="none" stroke="#1E1A17" stroke-width="1.8" stroke-linecap="round"/>
    <ellipse cx="112" cy="54" rx="3.5" ry="5" fill="#1E1A17"/>
    <!-- Body -->
    <rect x="12" y="16" width="90" height="44" rx="14" fill="#FAF6EE" stroke="#1E1A17" stroke-width="1.8"/>
    <!-- Brown spots -->
    <path d="M36 17 Q54 17 58 32 Q46 42 32 34 Z" fill="#8B4A2B"/>
    <path d="M72 30 Q88 26 94 42 Q80 54 68 44 Z" fill="#8B4A2B"/>
    <!-- Head & muzzle -->
    <rect x="-12" y="10" width="34" height="28" rx="9" fill="#FAF6EE" stroke="#1E1A17" stroke-width="1.8"/>
    <rect x="-14" y="25" width="24" height="14" rx="6" fill="#EFE6D8" stroke="#1E1A17" stroke-width="1.5"/>
    <!-- Ears & horns -->
    <path d="M10 10 Q16 2 22 9" fill="none" stroke="#1E1A17" stroke-width="1.8" stroke-linecap="round"/>
    <ellipse cx="22" cy="17" rx="6" ry="3.5" fill="#8B4A2B" stroke="#1E1A17" stroke-width="1.4"/>
    <circle cx="2" cy="19" r="2" fill="#1E1A17"/>
    <!-- Bell -->
    <path d="M14 38 L22 38 L24 46 L12 46 Z" fill="#D9A62E" stroke="#1E1A17" stroke-width="1.4"/>
  </g>
</svg>
"""
    if panel_idx == 2:
        return """
<svg viewBox="0 0 320 180" width="100%" role="img" aria-label="Clean vector illustration of a brown and white cow standing on a sandy beach by the ocean">
  <rect width="320" height="180" fill="#FAF6EE"/>
  <!-- Sun -->
  <circle cx="268" cy="38" r="18" fill="#D9A62E" stroke="#1E1A17" stroke-width="1.5"/>
  <!-- Ocean band -->
  <rect x="0" y="88" width="320" height="34" fill="#2F6B7A"/>
  <line x1="0" y1="88" x2="320" y2="88" stroke="#1E1A17" stroke-width="1.5"/>
  <path d="M18 102 Q36 97 54 102 T90 102 M210 106 Q228 101 246 106 T282 106" fill="none" stroke="#FAF6EE" stroke-width="1.5" stroke-linecap="round"/>
  <!-- Sandy beach -->
  <path d="M0 118 Q100 108 210 118 T320 114 L320 180 L0 180 Z" fill="#EFE6D8"/>
  <path d="M0 118 Q100 108 210 118 T320 114" fill="none" stroke="#1E1A17" stroke-width="1.5"/>
  <!-- Small sailboat in background -->
  <path d="M46 88 L68 88 L64 95 L50 95 Z" fill="#8B1A3A" stroke="#1E1A17" stroke-width="1.3"/>
  <path d="M56 88 L56 64 L68 84 Z" fill="#FAF6EE" stroke="#1E1A17" stroke-width="1.3" stroke-linejoin="round"/>
  <!-- Clean geometric cow on sand -->
  <g transform="translate(118, 68)">
    <rect x="18" y="54" width="8" height="28" rx="2" fill="#FAF6EE" stroke="#1E1A17" stroke-width="1.6"/>
    <rect x="34" y="54" width="8" height="28" rx="2" fill="#EFE6D8" stroke="#1E1A17" stroke-width="1.6"/>
    <rect x="74" y="54" width="8" height="28" rx="2" fill="#FAF6EE" stroke="#1E1A17" stroke-width="1.6"/>
    <rect x="88" y="54" width="8" height="28" rx="2" fill="#EFE6D8" stroke="#1E1A17" stroke-width="1.6"/>
    <path d="M100 22 Q115 28 112 52" fill="none" stroke="#1E1A17" stroke-width="1.8" stroke-linecap="round"/>
    <ellipse cx="112" cy="54" rx="3.5" ry="5" fill="#1E1A17"/>
    <rect x="12" y="16" width="90" height="44" rx="14" fill="#FAF6EE" stroke="#1E1A17" stroke-width="1.8"/>
    <path d="M36 17 Q54 17 58 32 Q46 42 32 34 Z" fill="#8B4A2B"/>
    <path d="M72 30 Q88 26 94 42 Q80 54 68 44 Z" fill="#8B4A2B"/>
    <rect x="-12" y="10" width="34" height="28" rx="9" fill="#FAF6EE" stroke="#1E1A17" stroke-width="1.8"/>
    <rect x="-14" y="25" width="24" height="14" rx="6" fill="#EFE6D8" stroke="#1E1A17" stroke-width="1.5"/>
    <path d="M10 10 Q16 2 22 9" fill="none" stroke="#1E1A17" stroke-width="1.8" stroke-linecap="round"/>
    <ellipse cx="22" cy="17" rx="6" ry="3.5" fill="#8B4A2B" stroke="#1E1A17" stroke-width="1.4"/>
    <circle cx="2" cy="19" r="2" fill="#1E1A17"/>
    <!-- Question mark speech badge -->
    <circle cx="-20" cy="-2" r="10" fill="#8B1A3A" stroke="#1E1A17" stroke-width="1.4"/>
    <text x="-20" y="2" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="12" font-weight="800" fill="#FAF6EE">?</text>
  </g>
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
    <text x="197" y="100" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">DALMATIAN</text>
    <line x1="171" y1="97" x2="223" y2="97" stroke="#D90908" stroke-width="1.5"/>
  </g>
  <rect width="240" height="148" pointer-events="none" fill="none"/>
</svg>
"""
    # Panel 4: ReImageNet re-grades 50,000 validation photos (47,979 A\N images on Dec 2026 release)
    return """
<svg viewBox="0 0 240 148" width="100%" role="img" aria-label="Seven annotators re-checking 50,000 ImageNet validation photos, yielding 47,979 valid ReGT images">
  <rect width="240" height="148" fill="#FCFCFB"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="10" y="16" width="118" height="114" rx="3" fill="#DBDACF"/>
    <rect x="18" y="24" width="102" height="98" rx="3" fill="#FCFCFB"/>
    <rect x="26" y="46" width="86" height="16" rx="2" fill="#8E9E4F"/>
    <rect x="26" y="70" width="86" height="16" rx="2" fill="#E2CF47"/>
    <!-- Magnifying glass lens -->
    <circle cx="122" cy="28" r="10" fill="#BBCAD0"/>
    <!-- Stat bubbles -->
    <circle cx="184" cy="52" r="35" fill="#BBCAD0"/>
    <circle cx="184" cy="112" r="23" fill="#B84A39"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    <g id="user-illustration-slot-regrade">
      <rect x="10" y="16" width="118" height="114" rx="3"/>
      <rect x="18" y="24" width="102" height="98" rx="3"/>
      <!-- Magnifying glass -->
      <circle cx="122" cy="28" r="10"/>
      <path d="M 129,35 L 138,44" stroke-width="2.6"/>
      <!-- Stick-figure annotator -->
      <circle cx="139" cy="96" r="5"/>
      <path d="M 139,101 L 139,120 M 139,108 L 122,95 M 139,108 L 149,116 M 139,120 L 133,134 M 139,120 L 146,134"/>
      <path d="M 128,134 L 152,134" stroke="#433C35" stroke-width="1.2"/>
    </g>
    <circle cx="184" cy="52" r="35" stroke-width="2"/>
    <circle cx="184" cy="112" r="23" stroke-width="2"/>
  </g>
  <g font-family="ui-monospace, Menlo, monospace">
    <text x="69" y="39" text-anchor="middle" font-size="7.5" font-weight="800" fill="#181517">50,000 → 47,979</text>
    <text x="69" y="57" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">+ DALMATIAN</text>
    <text x="69" y="81" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">+ TRACTOR</text>
    <text x="69" y="105" text-anchor="middle" font-size="7.5" font-weight="700" fill="#433C35">7 ANNOTATORS + AI</text>
    <text x="184" y="48" text-anchor="middle" font-size="13" font-weight="800" fill="#181517">32.7%</text>
    <text x="184" y="62" text-anchor="middle" font-size="8" font-weight="700" fill="#181517">MULTI-LABEL</text>
    <text x="184" y="110" text-anchor="middle" font-size="10.5" font-weight="800" fill="#FCFCFB">~13%</text>
    <text x="184" y="121" text-anchor="middle" font-size="7.2" font-weight="700" fill="#FCFCFB">FLAWED</text>
  </g>
  <rect width="240" height="148" pointer-events="none" fill="none"/>
</svg>
"""


def dalmatian_cherries_svg() -> str:
    """Spoiler-free Kubašta-styled illustration of a Dalmatian with cherries in the foreground."""
    return """
<svg viewBox="0 0 360 230" width="100%" role="img" aria-label="Illustration of a Dalmatian dog sitting behind two bright red cherries in the foreground">
  <rect width="360" height="230" rx="12" fill="#EFECE2"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <!-- Soft meadow/floor wash -->
    <ellipse cx="180" cy="196" rx="145" ry="22" fill="#CFC6A8"/>
    <!-- Seated Dalmatian silhouette -->
    <path d="M 118,192 L 126,120 Q 126,96 144,82 L 144,54 Q 148,36 168,36 Q 188,36 192,54 L 194,82 Q 212,96 216,124 L 222,192 Z" fill="#FCFCFB"/>
    <rect x="142" y="76" width="52" height="9" rx="3" fill="#D90908"/>
    <circle cx="146" cy="110" r="6" fill="#181517"/>
    <circle cx="182" cy="102" r="7" fill="#181517"/>
    <circle cx="164" cy="136" r="5" fill="#181517"/>
    <circle cx="192" cy="146" r="6" fill="#181517"/>
    <circle cx="142" cy="162" r="4.5" fill="#181517"/>
    <circle cx="176" cy="174" r="5" fill="#181517"/>
    <!-- Foreground cherries + leaf -->
    <path d="M 244,116 Q 268,104 280,120 Q 264,132 244,116 Z" fill="#8E9E4F"/>
    <circle cx="216" cy="178" r="20" fill="#D90908"/>
    <circle cx="256" cy="184" r="20" fill="#B84A39"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <path d="M 118,192 L 126,120 Q 126,96 144,82 L 144,54 Q 148,36 168,36 Q 188,36 192,54 L 194,82 Q 212,96 216,124 L 222,192"/>
    <path d="M 144,50 Q 124,64 130,88 Q 138,92 144,78 M 192,50 Q 212,64 206,88 Q 198,92 192,78"/>
    <rect x="142" y="76" width="52" height="9" rx="3"/>
    <circle cx="158" cy="56" r="2.2" fill="#181517"/>
    <circle cx="178" cy="56" r="2.2" fill="#181517"/>
    <ellipse cx="168" cy="67" rx="5" ry="3.5" fill="#181517"/>
    <path d="M 154,192 L 154,146 M 182,192 L 182,146"/>
    <path d="M 70,192 L 296,192" stroke="#433C35" stroke-width="1.3"/>
    <!-- Cherries + stems + leaf -->
    <circle cx="216" cy="178" r="20"/>
    <circle cx="256" cy="184" r="20"/>
    <path d="M 216,158 Q 234,122 244,116 Q 252,138 256,164"/>
    <path d="M 244,116 Q 268,104 280,120 Q 264,132 244,116 Z"/>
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
    showing the same {an_count:,} photos flowing from ImageNet to ReImageNet on Modal L40S.
    """
    return f"""
<svg viewBox="0 0 860 250" width="100%" role="img" aria-label="Flow diagram of {an_count:,} images out of {total_seen:,} tested on Modal L40S: SigLIP 2 changed {sig_delta:+.2f} percentage points ({sig_imgt:.2f}% to {sig_regt:.2f}%) and EVA-02-Large changed {eva_delta:+.2f} percentage points ({eva_imgt:.2f}% to {eva_regt:.2f}%)">
  <rect width="860" height="250" rx="4" fill="#FCFCFB" stroke="#181517" stroke-width="2"/>
  <g id="fills" class="kubasta-fill" transform="translate(3, 2.5)">
    <!-- Left Hopper Silo + Funnel Chute -->
    <path d="M 20,34 L 208,34 L 208,186 L 178,214 L 50,214 L 20,186 Z" fill="#E2CF47"/>
    <!-- Swallowtail Ribbon Header -->
    <polygon points="26,18 202,18 195,30 202,42 26,42 33,30" fill="#D90908"/>
    <!-- Flow Bands -->
    <path d="M 208,86 L 308,86 L 342,66 L 690,66 L 690,104 L 342,104 L 308,112 L 208,112 Z" fill="#DBDACF"/>
    <path d="M 208,132 L 308,132 L 342,152 L 690,152 L 690,190 L 342,190 L 308,158 L 208,158 Z" fill="#DBDACF"/>
    <!-- Model Stations -->
    <rect x="340" y="46" width="228" height="74" rx="4" fill="#BBCAD0"/>
    <rect x="340" y="136" width="228" height="74" rx="4" fill="#DBDACF"/>
    <!-- Outcome Badges -->
    <circle cx="746" cy="85" r="42" fill="#1477CB"/>
    <circle cx="746" cy="171" r="42" fill="#D90908"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <!-- Hopper Silo + Chute -->
    <path d="M 20,34 L 208,34 L 208,186 L 178,214 L 50,214 L 20,186 Z"/>
    <polygon points="26,18 202,18 195,30 202,42 26,42 33,30"/>
    <line x1="36" y1="128" x2="192" y2="128" stroke-width="1.4" stroke-dasharray="4,3"/>
    <!-- Flow Bands outlines (stop at station box edges x=340 and resume at x=568 so lines never cross text) -->
    <path d="M 208,86 L 308,86 L 340,70 M 340,104 L 308,112 L 208,112"/>
    <path d="M 568,66 L 690,66 L 690,104 L 568,104"/>
    <path d="M 208,132 L 308,132 L 340,148 M 340,184 L 308,158 L 208,158"/>
    <path d="M 568,152 L 690,152 L 690,190 L 568,190"/>
    <!-- Flow arrows inside bands -->
    <path d="M 284,99 L 308,99 M 302,94 L 310,99 L 302,104"/>
    <path d="M 284,145 L 308,145 M 302,140 L 310,145 L 302,150"/>
    <path d="M 576,92 L 674,92 M 666,87 L 676,92 L 666,97"/>
    <path d="M 576,178 L 674,178 M 666,173 L 676,178 L 666,183"/>
    <!-- Model Stations + cylindrical edge hatching -->
    <rect x="340" y="46" width="228" height="74" rx="4"/>
    <path d="M 346,52 L 346,114 M 350,54 L 350,112" stroke="#433C35" stroke-width="1"/>
    <rect x="340" y="136" width="228" height="74" rx="4"/>
    <path d="M 346,142 L 346,204 M 350,144 L 350,202" stroke="#433C35" stroke-width="1"/>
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
    <text x="114" y="95" text-anchor="middle" font-size="10" font-weight="700" fill="#181517">SAME IMAGES</text>
    <text x="114" y="112" text-anchor="middle" font-size="9.2" fill="#433C35">(of {total_seen:,} · paper A\\N: 48,114)</text>
    <text x="114" y="150" text-anchor="middle" font-size="10.5" font-weight="800" fill="#181517">ImGT → ReGT</text>
    <text x="114" y="168" text-anchor="middle" font-size="10" fill="#433C35">Runtime: {total_seconds:.0f}s</text>
    <text x="114" y="196" text-anchor="middle" font-size="9" font-weight="700" fill="#181517">TWO ARCHITECTURES</text>

    <text x="248" y="102" text-anchor="middle" font-size="8" font-weight="800" fill="#181517">{an_count:,}</text>
    <text x="248" y="148" text-anchor="middle" font-size="8" font-weight="800" fill="#181517">{an_count:,}</text>

    <text x="456" y="65" text-anchor="middle" font-size="9" font-weight="800" fill="#181517">ARCH 1 · SIGLIP 2 (ZERO-SHOT)</text>
    <text x="456" y="84" text-anchor="middle" font-size="11" font-weight="800" fill="#181517">{sig_imgt:.2f}% → {sig_regt:.2f}%</text>
    <text x="456" y="102" text-anchor="middle" font-size="7.8" fill="#433C35">Language-supervised · Paper: +2.61 pp</text>

    <text x="456" y="155" text-anchor="middle" font-size="8.6" font-weight="800" fill="#181517">ARCH 2 · EVA-02-LARGE (SUPERVISED)</text>
    <text x="456" y="174" text-anchor="middle" font-size="11" font-weight="800" fill="#B84A39">{eva_imgt:.2f}% → {eva_regt:.2f}%</text>
    <text x="456" y="192" text-anchor="middle" font-size="7.8" fill="#433C35">ImageNet-trained · Paper: +0.05 pp</text>

    <text x="625" y="80" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">RE-CREDITED</text>
    <text x="625" y="166" text-anchor="middle" font-size="8.5" font-weight="800" fill="#181517">{"MODEST GAIN" if eva_delta >= 0 else "SLIGHT DIP"}</text>

    <text x="746" y="82" text-anchor="middle" font-size="15" font-weight="800" fill="#FCFCFB">{sig_delta:+.2f}</text>
    <text x="746" y="99" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FCFCFB">PTS</text>

    <text x="746" y="168" text-anchor="middle" font-size="15" font-weight="800" fill="#FCFCFB">{eva_delta:+.2f}</text>
    <text x="746" y="185" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FCFCFB">PTS</text>
  </g>
  <rect width="860" height="250" pointer-events="none" fill="none"/>
</svg>
"""


def render_specimen_plate(case_key: str, show_caption: bool = False) -> str:
    """Return a clean, spoiler-free zine specimen card with ID header and 16:10 frame."""
    if case_key == "dalmatian_cherries":
        return f"""
<div class="zine-specimen-card">
  <div class="zine-specimen-top">
    <span class="zine-specimen-ribbon">SPECIMEN #3</span>
    <span class="zine-specimen-id">Beyer et al. (2020) · ReaL Audit</span>
  </div>
  <div class="zine-specimen-frame">
    {dalmatian_cherries_svg()}
  </div>
  <div class="zine-specimen-foot">
    <span>7-annotator consensus</span>
    <span>Vector Illustration · ImageNet-1k Val</span>
  </div>
</div>
"""
    specs = {
        "plow_tractor": (
            "plow_tractor.webp",
            "SPECIMEN #1",
            "ID: ILSVRC2012_val_00027610",
            "CC BY-SA 4.0 · Wikimedia",
            "Farm scene from the ImageNet validation set",
        ),
        "stopwatch_watch": (
            "digital_watch.webp",
            "SPECIMEN #2",
            "ID: ILSVRC2012_val_00049993",
            "CC BY-SA 4.0 · Wikimedia",
            "Timepiece from the ImageNet validation set",
        ),
        "crab_species": (
            "rock_crab.webp",
            "SPECIMEN #4",
            "ID: ILSVRC2012_val_00033712",
            "CC BY-SA 2.0 · Wikimedia",
            "Crustacean from the ImageNet validation set",
        ),
        "crab_eva_reverse": (
            "rock_crab.webp",
            "SPECIMEN #4",
            "ID: ILSVRC2012_val_00033712",
            "CC BY-SA 2.0 · Wikimedia",
            "Crustacean from the ImageNet validation set",
        ),
    }
    filename, ribbon_label, val_label, credit, alt_text = specs[case_key]
    img_url = _asset_url(filename)
    return f"""
<div class="zine-specimen-card">
  <div class="zine-specimen-top">
    <span class="zine-specimen-ribbon">{ribbon_label}</span>
    <span class="zine-specimen-id">{val_label}</span>
  </div>
  <div class="zine-specimen-frame">
    <img src="{img_url}" alt="{html.escape(alt_text, quote=True)}" class="zine-specimen-photo" loading="eager" />
  </div>
  <div class="zine-specimen-foot">
    <span>7-annotator consensus</span>
    <span>{credit}</span>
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
        pred_txt = "On original JPEG, EVA-02 predicted: Dungeness crab (#118)"
        key_txt = "Revised key: rock crab + coast (#119, #978)" if is_revised else "Original key: Dungeness crab (#118)"
    else:
        pred_txt = "On original JPEG, EVA-02 predicted: Dungeness crab (#118)"
        key_txt = "Revised key: rock crab + coast (#119, #978)" if is_revised else "Original key: Dungeness crab (#118)"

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
  <rect width="240" height="130" rx="4" fill="#FCFCFB" stroke="#181517" stroke-width="1.8"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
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
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.5">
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
    <circle cx="96" cy="78" r="4.5"/>
    <path d="M 96,83 L 96,102 M 96,89 L 82,84 M 96,89 L 110,84 M 96,102 L 90,116 M 96,102 L 102,116"/>
    <path d="M 80,62 L 116,62" stroke-width="2"/>
    <polygon points="116,57 125,62 116,67" fill="#181517"/>
    <g transform="translate(134, 16)">
      <rect width="88" height="98" rx="3"/>
      <line x1="10" y1="24" x2="78" y2="24" stroke="#433C35" stroke-width="1"/>
      <rect x="10" y="32" width="10" height="10"/>
      <path d="M 12,37 L 14,40 L 19,34" stroke="#1477CB" stroke-width="1.8"/>
      <line x1="25" y1="37" x2="74" y2="37" stroke="#685E49" stroke-width="2"/>
      <rect x="10" y="50" width="10" height="10"/>
      <line x1="25" y1="55" x2="70" y2="55" stroke="#685E49" stroke-width="2"/>
      <rect x="10" y="68" width="10" height="10"/>
      <line x1="25" y1="73" x2="66" y2="73" stroke="#685E49" stroke-width="2"/>
    </g>
  </g>
  <g id="labels" font-family="ui-monospace, Menlo, monospace">
    <text x="144" y="34" font-size="8.5" font-weight="800" fill="#181517">ILSVRC EXAM</text>
    <text x="144" y="106" font-size="7.5" fill="#433C35">1,000 CLASSES</text>
  </g>
  <rect width="240" height="130" pointer-events="none" fill="none"/>
</svg>
"""
    if panel_idx == 2:
        return """
<svg viewBox="0 0 240 130" width="100%" role="img" aria-label="2012 ILSVRC top-5 error drop from 26.2% to 15.3%">
  <rect width="240" height="130" rx="4" fill="#FCFCFB" stroke="#181517" stroke-width="1.8"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="34" y="28" width="42" height="76" rx="2" fill="#AD9C67"/>
    <rect x="104" y="59" width="42" height="45" rx="2" fill="#1477CB"/>
    <rect x="166" y="26" width="60" height="34" rx="2" fill="#FCFCFB"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.6">
    <line x1="20" y1="104" x2="220" y2="104"/>
    <rect x="34" y="28" width="42" height="76" rx="2"/>
    <path d="M 38,44 L 48,34 M 38,56 L 60,34 M 38,68 L 72,34 M 38,80 L 72,46 M 38,92 L 72,58 M 44,100 L 72,72" stroke="#433C35" stroke-width="0.9"/>
    <rect x="104" y="59" width="42" height="45" rx="2"/>
    <path d="M 108,74 L 120,62 M 108,86 L 132,62 M 108,98 L 142,64 M 120,100 L 142,78" stroke="#181517" stroke-width="0.9"/>
    <path d="M 152,28 L 160,28 L 160,59 L 152,59" stroke="#D90908" stroke-width="2"/>
    <rect x="166" y="26" width="60" height="34" rx="2"/>
  </g>
  <g id="labels" font-family="ui-monospace, Menlo, monospace">
    <text x="55" y="22" text-anchor="middle" font-size="11" font-weight="800" fill="#181517">26.2%</text>
    <text x="55" y="119" text-anchor="middle" font-size="9" font-weight="700" fill="#181517">RUNNER-UP</text>
    <text x="125" y="53" text-anchor="middle" font-size="11" font-weight="800" fill="#1477CB">15.3%</text>
    <text x="125" y="119" text-anchor="middle" font-size="9" font-weight="800" fill="#181517">ALEXNET</text>
    <text x="196" y="41" text-anchor="middle" font-size="10" font-weight="800" fill="#D90908">-10.9 pp</text>
    <text x="196" y="53" text-anchor="middle" font-size="8" fill="#433C35">top-5 error</text>
  </g>
  <rect width="240" height="130" pointer-events="none" fill="none"/>
</svg>
"""
    return """
<svg viewBox="0 0 240 130" width="100%" role="img" aria-label="Exam sheet with a second valid label penciled in">
  <rect width="240" height="130" rx="4" fill="#FCFCFB" stroke="#181517" stroke-width="1.8"/>
  <g id="fills" class="kubasta-fill" transform="translate(2.5, 2)">
    <rect x="34" y="12" width="154" height="106" rx="3" fill="#FCFCFB"/>
    <polygon points="168,104 190,82 196,88 174,110" fill="#E2CF47"/>
    <polygon points="190,82 196,76 202,82 196,88" fill="#B84A39"/>
    <polygon points="168,104 174,110 164,114" fill="#CFC6A8"/>
  </g>
  <g id="lines" class="kubasta-ink" filter="url(#kubasta-ink-wobble)" fill="none" stroke="#181517" stroke-width="1.6">
    <rect x="34" y="12" width="154" height="106" rx="3"/>
    <line x1="46" y1="36" x2="176" y2="36" stroke="#433C35" stroke-width="1"/>
    <path d="M 91,58 L 150,58" stroke="#D90908" stroke-width="1.2" stroke-dasharray="3,2"/>
    <line x1="45" y1="73" x2="94" y2="73" stroke="#D90908" stroke-width="1.4"/>
    <polygon points="168,104 190,82 196,88 174,110"/>
    <polygon points="190,82 196,76 202,82 196,88"/>
    <polygon points="168,104 174,110 164,114"/>
    <polygon points="166,110 168,112 164,114" fill="#181517"/>
  </g>
  <g id="labels" font-family="ui-monospace, Menlo, monospace">
    <text x="46" y="30" font-size="8.5" font-weight="800" fill="#181517">ANSWER KEY · 2026</text>
    <text x="46" y="54" font-size="9" fill="#181517">1. plow</text>
    <text x="94" y="54" font-size="9" font-weight="800" fill="#D90908">+ tractor</text>
    <text x="46" y="76" font-size="8.5" fill="#685E49">stopwatch</text>
    <text x="100" y="76" font-size="8.5" font-weight="800" fill="#D90908">digital watch</text>
    <text x="46" y="98" font-size="8.5" fill="#181517">+ bounding boxes</text>
  </g>
  <rect width="240" height="130" pointer-events="none" fill="none"/>
</svg>
"""
