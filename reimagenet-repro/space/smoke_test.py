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

    # 2. Exercise all 4 specimens through case change, quick button, and text input
    tried = []
    hits = 0
    for case in app.CASES:
        pill = case["pill"]
        plate, btn1_upd, btn2_upd, cleared_txt, empty_reveal = app.on_case_change(pill)
        assert cleared_txt == "" and empty_reveal == "", f"Reveal should stay hidden before interaction for {pill}"
        if case["key"] == "dalmatian_cherries":
            assert "<svg" in plate, "Expected Dalmatian & Cherries SVG plate"
        else:
            assert ".webp" in plate, f"Expected WebP src in plate for {pill}"
            assert 'alt="' in plate, f"Missing alt text in plate for {pill}"

        reveal_html, score_html, tried, hits = app.on_quick_btn_1(pill, tried, hits)
        assert "MARKED WRONG BY 2009 KEY" in reveal_html, f"Expected trap rejection for {pill}"
        assert "`" not in reveal_html, f"Literal backtick leaked into reveal HTML for {pill}"

    assert f"SPECIMENS TESTED: <strong>4 / 4</strong>" in score_html
    assert "You beat the 2009 answer key!" in score_html

    # 2b. Verify case-insensitive 'plow' Easter egg & 'plow tractor' multi-label rejection
    plow_upper, _, _, _ = app.on_game_guess("Specimen 1", "  PLOW ", [], 0)
    assert "ANNOTATOR MATCH!" in plow_upper
    multi_guess, _, _, _ = app.on_game_guess("Specimen 1", "plow tractor", [], 0)
    assert "MULTI-LABEL REJECTED" in multi_guess

    # 3. Verify DataFrames, Gradio app object, and accessibility CSS
    assert len(app.comparison_df) == 2
    assert len(app.disagree_df) == len(app.data.get("sample_disagreements", []))
    assert app.demo is not None
    assert ".fg-scale-axis { display: none; }" not in app.KUBASTA_CSS, "Scale axis should remain visible on mobile"
    assert ":focus-visible" in app.KUBASTA_CSS, "Missing keyboard focus-visible styles"
    assert ".dark .gradio-container [data-testid=\"dataframe\"]" in app.KUBASTA_CSS, "Missing dark-mode table overrides"
    assert "--code-background-fill" in app.KUBASTA_CSS, "Missing dark-mode code background override"
    assert ".kb-leader-arrow { display: none !important; }" in app.KUBASTA_CSS, "Leader arrow must hide on mobile"

    print(f"OK: smoke_test passed across {len(app.CASES)} specimens, 3 WebP assets, and accessibility checks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
