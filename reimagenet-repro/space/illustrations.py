"""Annotated field-guide photo plates with SVG callouts for the ReImageNet explainer."""

from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

ASSETS_DIR = Path(__file__).parent / "assets"


@lru_cache(maxsize=4)
def _load_data_uri(filename: str) -> str:
    raw = (ASSETS_DIR / filename).read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def render_case_svg(case_key: str, answer_key_mode: str) -> str:
    """Return a real-photo field-guide plate with cobalt prediction & rust-orange annotation cues."""
    is_revised = answer_key_mode == "revised"
    if case_key == "plow_tractor":
        return _plow_tractor_plate(is_revised)
    if case_key == "stopwatch_watch":
        return _stopwatch_watch_plate(is_revised)
    return _crab_species_plate(is_revised)


def _plate_wrapper(
    photo_filename: str,
    overlay_svg: str,
    specimen_id: str,
    caption: str,
    credit: str,
    is_revised: bool,
) -> str:
    corner_color = "#C2410C" if is_revised else "#1C1917"
    data_uri = _load_data_uri(photo_filename)
    return f"""
<svg viewBox="0 0 640 430" width="100%" style="max-width:640px;display:block;" role="img" aria-label="{caption}">
  <defs>
    <clipPath id="photo-clip-{specimen_id}">
      <rect x="0" y="0" width="600" height="330" rx="4"/>
    </clipPath>
    <marker id="arrow-cobalt-{specimen_id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#1D4ED8"/>
    </marker>
    <marker id="arrow-green-{specimen_id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#15803D"/>
    </marker>
    <marker id="arrow-rust-{specimen_id}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#C2410C"/>
    </marker>
  </defs>

  <!-- Outer field-guide card -->
  <rect x="2" y="2" width="636" height="426" rx="10" fill="#FFFDF9" stroke="#D6CFC2" stroke-width="1.5"/>

  <!-- Top specimen strip -->
  <text x="20" y="28" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="700" fill="#78716C">
    REPRESENTATIVE PHOTO &#183; {specimen_id}
  </text>
  <rect x="444" y="13" width="176" height="21" rx="4" fill="#F4EFE6" stroke="#D6CFC2" stroke-width="1"/>
  <text x="532" y="27" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" fill="#57534E">
    {credit}
  </text>

  <!-- Photo mat with corner mounts -->
  <g transform="translate(20, 44)">
    <image href="{data_uri}" x="0" y="0" width="600" height="330" preserveAspectRatio="xMidYMid slice" clip-path="url(#photo-clip-{specimen_id})"/>
    <rect x="0" y="0" width="600" height="330" rx="4" fill="none" stroke="#1C1917" stroke-width="1.4"/>
    {overlay_svg}
    <!-- Four photo corners -->
    <path d="M -2,18 L -2,-2 L 18,-2" fill="none" stroke="{corner_color}" stroke-width="3.2"/>
    <path d="M 582,-2 L 602,-2 L 602,18" fill="none" stroke="{corner_color}" stroke-width="3.2"/>
    <path d="M -2,312 L -2,332 L 18,332" fill="none" stroke="{corner_color}" stroke-width="3.2"/>
    <path d="M 582,332 L 602,332 L 602,312" fill="none" stroke="{corner_color}" stroke-width="3.2"/>
  </g>

  <!-- Bottom caption -->
  <text x="20" y="400" font-family="system-ui, -apple-system, sans-serif" font-size="12.5" fill="#44403C">
    {caption}
  </text>
</svg>
"""


def _plow_tractor_plate(is_revised: bool) -> str:
    tractor_note = "NOW ALSO ACCEPTED (REVISED)" if is_revised else "PREDICTION: tractor (#866)"
    tractor_bg = "#ECFDF5" if is_revised else "#EFF6FF"
    tractor_stroke = "#15803D" if is_revised else "#1D4ED8"
    tractor_marker = "arrow-green-ILSVRC2012_val_00027610" if is_revised else "arrow-cobalt-ILSVRC2012_val_00027610"
    plow_note = "ACCEPTED IN BOTH KEYS: plow" if is_revised else "ONLY ACCEPTED LABEL: plow"

    overlay = f"""
    <g>
      <rect x="16" y="16" width="236" height="30" rx="5" fill="{tractor_bg}" fill-opacity="0.94" stroke="{tractor_stroke}" stroke-width="1.6"/>
      <text x="134" y="35" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="700" fill="{tractor_stroke}">
        {tractor_note}
      </text>
      <path d="M 160,47 Q 200,72 248,108" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-linecap="round"/>
      <path d="M 160,47 Q 200,72 248,108" fill="none" stroke="{tractor_stroke}" stroke-width="2.4" marker-end="url(#{tractor_marker})"/>
    </g>
    <g>
      <rect x="336" y="16" width="248" height="30" rx="5" fill="#FFF7ED" fill-opacity="0.94" stroke="#C2410C" stroke-width="1.6" stroke-dasharray="4,2"/>
      <text x="460" y="35" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.8" font-weight="700" fill="#C2410C">
        {plow_note}
      </text>
      <path d="M 462,47 Q 460,120 442,195" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-linecap="round"/>
      <path d="M 462,47 Q 460,120 442,195" fill="none" stroke="#C2410C" stroke-width="2.4" stroke-dasharray="5,3" marker-end="url(#arrow-rust-ILSVRC2012_val_00027610)"/>
    </g>
    """
    return _plate_wrapper(
        "plow_tractor.jpg",
        overlay,
        "ILSVRC2012_val_00027610",
        "Both a tractor and a plow are in the frame. Original ImageNet listed only plow.",
        "CC BY-SA 4.0 · WIKIMEDIA",
        is_revised,
    )


def _stopwatch_watch_plate(is_revised: bool) -> str:
    pred_color = "#15803D" if is_revised else "#1D4ED8"
    pred_bg = "#ECFDF5" if is_revised else "#EFF6FF"
    pred_marker = "arrow-green-ILSVRC2012_val_00049993" if is_revised else "arrow-cobalt-ILSVRC2012_val_00049993"
    orig_label = "REPLACED IN REVISED KEY" if is_revised else "ORIGINAL KEY: stopwatch"

    overlay = f"""
    <g>
      <rect x="16" y="16" width="224" height="30" rx="5" fill="{pred_bg}" fill-opacity="0.95" stroke="{pred_color}" stroke-width="1.6"/>
      <text x="128" y="35" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="700" fill="{pred_color}">
        PREDICTION: digital watch
      </text>
      <path d="M 155,47 Q 200,90 242,140" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-linecap="round"/>
      <path d="M 155,47 Q 200,90 242,140" fill="none" stroke="{pred_color}" stroke-width="2.4" marker-end="url(#{pred_marker})"/>
    </g>
    <g>
      <rect x="352" y="16" width="232" height="30" rx="5" fill="#FFF7ED" fill-opacity="0.95" stroke="#C2410C" stroke-width="1.6" stroke-dasharray="4,2"/>
      <text x="468" y="35" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.8" font-weight="700" fill="#C2410C">
        {orig_label}
      </text>
      <path d="M 465,47 Q 465,118 450,188" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-linecap="round"/>
      <path d="M 465,47 Q 465,118 450,188" fill="none" stroke="#C2410C" stroke-width="2.4" stroke-dasharray="5,3" marker-end="url(#arrow-rust-ILSVRC2012_val_00049993)"/>
    </g>
    """
    return _plate_wrapper(
        "digital_watch.jpg",
        overlay,
        "ILSVRC2012_val_00049993",
        "A digital wristwatch with an alarm/chronograph mode—reannotated from stopwatch to digital watch.",
        "CC BY-SA 4.0 · WIKIMEDIA",
        is_revised,
    )


def _crab_species_plate(is_revised: bool) -> str:
    pred_color = "#15803D" if is_revised else "#1D4ED8"
    pred_bg = "#ECFDF5" if is_revised else "#EFF6FF"
    pred_marker = "arrow-green-ILSVRC2012_val_00049598" if is_revised else "arrow-cobalt-ILSVRC2012_val_00049598"
    orig_label = "REPLACED: not a fiddler crab" if is_revised else "ORIGINAL KEY: fiddler crab"

    overlay = f"""
    <g>
      <rect x="16" y="16" width="238" height="30" rx="5" fill="{pred_bg}" fill-opacity="0.95" stroke="{pred_color}" stroke-width="1.6"/>
      <text x="135" y="35" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="700" fill="{pred_color}">
        PREDICTION: rock crab (#119)
      </text>
      <path d="M 165,47 Q 215,90 262,142" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-linecap="round"/>
      <path d="M 165,47 Q 215,90 262,142" fill="none" stroke="{pred_color}" stroke-width="2.4" marker-end="url(#{pred_marker})"/>
    </g>
    <g>
      <rect x="346" y="16" width="238" height="30" rx="5" fill="#FFF7ED" fill-opacity="0.95" stroke="#C2410C" stroke-width="1.6" stroke-dasharray="4,2"/>
      <text x="465" y="35" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.8" font-weight="700" fill="#C2410C">
        {orig_label}
      </text>
      <path d="M 450,47 Q 420,105 375,180" fill="none" stroke="#FFFFFF" stroke-width="4.5" stroke-linecap="round"/>
      <path d="M 450,47 Q 420,105 375,180" fill="none" stroke="#C2410C" stroke-width="2.4" stroke-dasharray="5,3" marker-end="url(#arrow-rust-ILSVRC2012_val_00049598)"/>
    </g>
    """
    return _plate_wrapper(
        "rock_crab.jpg",
        overlay,
        "ILSVRC2012_val_00049598",
        "Symmetrical claws & notched carapace identify an Atlantic rock crab (Cancer irroratus), not a fiddler crab.",
        "CC BY-SA 2.0 · WIKIMEDIA",
        is_revised,
    )


def history_panel_svg(panel_idx: int) -> str:
    """Return one of the three editorial history strip SVGs."""
    if panel_idx == 1:
        return """
<svg viewBox="0 0 240 130" width="100%" role="img" aria-label="Wall of image cards turning into one standardized exam sheet">
  <rect width="240" height="130" rx="6" fill="#FBF8F3" stroke="#E7E0D4" stroke-width="1"/>
  <g transform="translate(14, 22)" stroke="#1C1917" stroke-width="1.1">
    <rect x="0" y="0" width="24" height="20" rx="2" fill="#EAE2D6"/>
    <rect x="28" y="4" width="24" height="20" rx="2" fill="#DCE8EE"/>
    <rect x="4" y="26" width="24" height="20" rx="2" fill="#FDF2E9"/>
    <rect x="32" y="30" width="24" height="20" rx="2" fill="#EBF2EC"/>
    <rect x="2" y="54" width="24" height="20" rx="2" fill="#FEF3C7"/>
    <rect x="30" y="58" width="24" height="20" rx="2" fill="#EAE2D6"/>
  </g>
  <path d="M 80,65 L 116,65" fill="none" stroke="#1C1917" stroke-width="2"/>
  <polygon points="116,60 125,65 116,70" fill="#1C1917"/>
  <g transform="translate(134, 16)">
    <rect width="88" height="98" rx="4" fill="#FFFFFF" stroke="#1C1917" stroke-width="1.5"/>
    <text x="10" y="18" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="8.5" font-weight="700" fill="#1C1917">ILSVRC EXAM</text>
    <line x1="10" y1="24" x2="78" y2="24" stroke="#D6CFC2" stroke-width="1"/>
    <rect x="10" y="32" width="10" height="10" fill="none" stroke="#1C1917" stroke-width="1.1"/>
    <path d="M 12,37 L 14,40 L 19,34" fill="none" stroke="#1D4ED8" stroke-width="1.5"/>
    <line x1="25" y1="37" x2="74" y2="37" stroke="#78716C" stroke-width="2"/>
    <rect x="10" y="50" width="10" height="10" fill="none" stroke="#1C1917" stroke-width="1.1"/>
    <line x1="25" y1="55" x2="70" y2="55" stroke="#78716C" stroke-width="2"/>
    <rect x="10" y="68" width="10" height="10" fill="none" stroke="#1C1917" stroke-width="1.1"/>
    <line x1="25" y1="73" x2="66" y2="73" stroke="#78716C" stroke-width="2"/>
    <text x="10" y="90" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="7.5" fill="#78716C">1,000 CLASSES</text>
  </g>
</svg>
"""
    if panel_idx == 2:
        return """
<svg viewBox="0 0 240 130" width="100%" role="img" aria-label="2012 ILSVRC top-5 error drop from 26.2% to 15.3%">
  <rect width="240" height="130" rx="6" fill="#FBF8F3" stroke="#E7E0D4" stroke-width="1"/>
  <line x1="24" y1="104" x2="216" y2="104" stroke="#1C1917" stroke-width="1.4"/>
  <rect x="44" y="28" width="42" height="76" rx="2" fill="#D6CFC2" stroke="#1C1917" stroke-width="1.3"/>
  <text x="65" y="22" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="700" fill="#44403C">26.2%</text>
  <text x="65" y="119" text-anchor="middle" font-family="system-ui, -apple-system, sans-serif" font-size="9.5" fill="#57534E">Runner-up</text>
  <rect x="116" y="59" width="42" height="45" rx="2" fill="#1D4ED8" stroke="#1C1917" stroke-width="1.3"/>
  <text x="137" y="53" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="700" fill="#1D4ED8">15.3%</text>
  <text x="137" y="119" text-anchor="middle" font-family="system-ui, -apple-system, sans-serif" font-size="9.5" font-weight="600" fill="#1C1917">AlexNet</text>
  <path d="M 164,28 L 172,28 L 172,59 L 164,59" fill="none" stroke="#C2410C" stroke-width="1.8"/>
  <text x="177" y="41" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" font-weight="700" fill="#C2410C">-10.9 pp</text>
  <text x="177" y="53" font-family="system-ui, -apple-system, sans-serif" font-size="8.5" fill="#78716C">top-5 error</text>
</svg>
"""
    return """
<svg viewBox="0 0 240 130" width="100%" role="img" aria-label="Exam sheet with a second valid label penciled in">
  <rect width="240" height="130" rx="6" fill="#FBF8F3" stroke="#E7E0D4" stroke-width="1"/>
  <g transform="translate(56, 12)">
    <rect width="128" height="106" rx="4" fill="#FFFFFF" stroke="#1C1917" stroke-width="1.5"/>
    <text x="12" y="18" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="8.5" font-weight="700" fill="#1C1917">ANSWER KEY · 2026</text>
    <line x1="12" y1="24" x2="116" y2="24" stroke="#D6CFC2" stroke-width="1"/>
    <text x="12" y="42" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5" fill="#1C1917">1. plow</text>
    <text x="58" y="42" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9.5" font-weight="700" fill="#C2410C">+ tractor</text>
    <path d="M 55,46 L 114,46" stroke="#C2410C" stroke-width="1.2" stroke-dasharray="3,2"/>
    <text x="12" y="64" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9" fill="#78716C" text-decoration="line-through">stopwatch</text>
    <text x="68" y="64" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9" font-weight="700" fill="#C2410C">digital watch</text>
    <text x="12" y="86" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="9" fill="#1C1917">+ bounding boxes</text>
    <path d="M 102,92 L 118,76 L 122,80 L 106,96 Z" fill="#F59E0B" stroke="#1C1917" stroke-width="1"/>
  </g>
</svg>
"""
