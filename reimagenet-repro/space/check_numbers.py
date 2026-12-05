"""Verify every quantitative claim in the Space against results.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SPACE_DIR = Path(__file__).parent
RESULTS_PATH = SPACE_DIR / "results.json"
HARBOR_RESULTS_PATH = SPACE_DIR.parent / "harbor_task" / "results.json"


def main() -> int:
    if str(SPACE_DIR) not in sys.path:
        sys.path.insert(0, str(SPACE_DIR))

    data = json.loads(RESULTS_PATH.read_text())
    if HARBOR_RESULTS_PATH.exists():
        assert RESULTS_PATH.read_text() == HARBOR_RESULTS_PATH.read_text(), (
            "space/results.json has drifted from harbor_task/results.json"
        )

    eva = data["models"]["eva02_large"]
    sig = data["models"]["siglip2_so400m"]

    # 1. Recompute deltas from top-1 percentages
    sig_delta = round(sig["regt_top1"] - sig["imgt_top1"], 2)
    eva_delta = round(eva["regt_top1"] - eva["imgt_top1"], 2)
    assert sig_delta == sig["delta"], f"SigLIP delta mismatch: {sig_delta} vs {sig['delta']}"
    assert eva_delta == eva["delta"], f"EVA delta mismatch: {eva_delta} vs {eva['delta']}"

    # 2. Verify counts
    n_regraded = int(data["an_count"])
    n_total = int(data["total_seen"])
    assert n_regraded > 48000, f"Expected full run an_count > 48000, got {n_regraded}"
    assert n_total == 50000, f"Expected total_seen=50000, got {n_total}"

    # 3. Verify all 4 interactive specimen IDs & predictions exist in sample_disagreements
    by_name = {d["image_name"]: d for d in data["sample_disagreements"]}
    expected_cases = [
        ("ILSVRC2012_val_00027610.JPEG", "siglip_pred", 866, False, True),
        ("ILSVRC2012_val_00049993.JPEG", "siglip_pred", 531, False, True),
        ("ILSVRC2012_val_00049598.JPEG", "siglip_pred", 119, False, True),
        ("ILSVRC2012_val_00049598.JPEG", "eva_pred", 120, True, False),
    ]
    for img_name, pred_field, expected_id, orig_ok, rev_ok in expected_cases:
        assert img_name in by_name, f"Missing {img_name} in results.json"
        rec = by_name[img_name]
        assert rec[pred_field] == expected_id, f"{img_name} {pred_field}={rec[pred_field]} != {expected_id}"
        assert (expected_id in rec["imgt"]) == orig_ok, f"{img_name} imgt check failed"
        assert (expected_id in rec["regt"]) == rev_ok, f"{img_name} regt check failed"

    # 4. Verify rendered HTML from app.py contains exact numbers and zero base64 blobs
    import app

    rendered = "\n".join(
        [
            app._render_evidence_strip(),
            app._render_author_note(),
            app._render_story_strip(),
            app._render_scale_strip(),
            app._render_results_strip(),
            app._render_limitations_block(),
            app._render_history_strip(),
            app.render_specimen_plate("plow_tractor"),
        ]
    )

    sig_imgt_se = app._binomial_se_pct(sig["imgt_top1"], n_regraded)
    sig_regt_se = app._binomial_se_pct(sig["regt_top1"], n_regraded)
    eva_imgt_se = app._binomial_se_pct(eva["imgt_top1"], n_regraded)
    eva_regt_se = app._binomial_se_pct(eva["regt_top1"], n_regraded)

    for token in [
        f"{n_regraded:,}",
        "48,114",
        f"{n_total:,}",
        f"{sig['imgt_top1']:.2f}%",
        f"{sig['regt_top1']:.2f}%",
        f"{sig_delta:+.2f}",
        "+2.61 pp",
        f"{eva['imgt_top1']:.2f}%",
        f"{eva['regt_top1']:.2f}%",
        f"{eva_delta:+.2f}",
        "+0.05 pp",
        f"±{sig_imgt_se:.2f} pp",
        f"±{1.96 * sig_imgt_se:.2f} pp",
        f"±{sig_regt_se:.2f} pp",
        f"±{1.96 * sig_regt_se:.2f} pp",
        f"±{eva_imgt_se:.2f} pp",
        f"±{1.96 * eva_imgt_se:.2f} pp",
        f"±{eva_regt_se:.2f} pp",
        f"±{1.96 * eva_regt_se:.2f} pp",
        f"{data['total_seconds']:.2f}s",
    ]:
        assert token in rendered, f"Expected '{token}' in rendered HTML"

    # 5. Verify DataFrames & sentinel cleanup
    assert len(app.comparison_df) == 2
    assert len(app.disagree_df) == len(data["sample_disagreements"])
    assert not app.disagree_df["ReImageNet ReGT"].str.contains("toilet tissue", case=False).any(), (
        "Corrupted -1 sentinel ('toilet tissue') leaked into disagree_df"
    )
    assert "data:image/" not in rendered, "Found unexpected base64 image blob in rendered HTML"
    assert "It learned grass = cow" not in rendered, "Found overclaimed phrase in rendered HTML"

    print(
        f"OK: verified n={n_regraded}/{n_total}, SigLIP2 {sig['imgt_top1']}->{sig['regt_top1']} ({sig_delta:+.2f} pp, "
        f"SE={sig_imgt_se:.2f}/{sig_regt_se:.2f}), EVA02 {eva['imgt_top1']}->{eva['regt_top1']} "
        f"({eva_delta:+.2f} pp, SE={eva_imgt_se:.2f}/{eva_regt_se:.2f})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
