"""Lightweight smoke test for Gradio callbacks, WebP assets, and DOM/accessibility invariants."""

from __future__ import annotations

import sys
from pathlib import Path

SPACE_DIR = Path(__file__).parent
ASSETS_DIR = SPACE_DIR / "assets"


def main() -> int:
    if str(SPACE_DIR) not in sys.path:
        sys.path.insert(0, str(SPACE_DIR))

    import app

    # 1. Verify WebP assets exist and are non-empty
    for webp_name in ["plow_tractor.webp", "digital_watch.webp", "rock_crab.webp"]:
        p = ASSETS_DIR / webp_name
        assert p.exists() and p.stat().st_size > 1000, f"Missing or empty WebP asset: {p}"

    # 2. Exercise all 4 cases through case change (must reset to Original), CTA click, and key flip
    for case in app.CASES:
        pill = case["pill"]
        reset_key, cta_upd, plate, overlay, pred_box, grade_box = app.on_case_change(pill)
        assert reset_key == "Original answer key", f"on_case_change did not reset key_switch for {pill}"
        assert ".webp" in plate, f"Expected WebP src in plate for {pill}"
        assert 'alt="' in plate, f"Missing alt text in plate for {pill}"
        assert "LOCKED" in pred_box, f"Missing LOCKED badge for {pill}"
        assert 'aria-live="polite"' in pred_box and 'aria-live="polite"' in grade_box

        # Flip to Revised via CTA button
        next_key, cta_upd2, overlay2, grade2 = app.on_cta_click(pill, "Original answer key")
        assert next_key == "Revised answer key"
        assert "Reset to Original" in cta_upd2["value"]
        if case["key"] == "crab_eva_reverse":
            assert "MARKED WRONG" in grade2, "Expected EVA-02 to flip to MARKED WRONG on revised key"
        else:
            assert "MARKED CORRECT" in grade2, f"Expected {pill} to flip to MARKED CORRECT on revised key"

        # Flip back via Radio
        cta_upd3, overlay3, grade3 = app.on_key_flip(pill, "Original answer key")
        assert case["cta"] in cta_upd3["value"]

    # 3. Verify DataFrames, Gradio app object, and accessibility CSS
    assert len(app.comparison_df) == 2
    assert len(app.disagree_df) == len(app.data.get("sample_disagreements", []))
    assert app.demo is not None
    assert ".fg-scale-axis { display: none; }" not in app.KUBASTA_CSS, "Scale axis should remain visible on mobile"
    assert ":focus-visible" in app.KUBASTA_CSS, "Missing keyboard focus-visible styles"

    print(f"OK: smoke_test passed across {len(app.CASES)} specimens, 3 WebP assets, and accessibility checks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
