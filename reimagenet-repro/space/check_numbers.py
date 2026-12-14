"""Verify every quantitative claim in the Space against results.json and declared subsets."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SPACE_DIR = Path(__file__).parent
RESULTS_PATH = SPACE_DIR / "results.json"
HARBOR_RESULTS_PATHS = [
    SPACE_DIR.parent / "harbor_task" / "results.json",
    SPACE_DIR / "harbor_task" / "results.json",
]

# Exact expected (subset_n, neg1_excluded_n) keyed by (dataset_revision[:7], subset_mode)
DECLARED_SUBSET_COUNTS: dict[tuple[str, str], tuple[int, int]] = {
    ("4230bf2", "no_strict_an"): (47979, 0),
    ("4230bf2", "strict_an"): (45759, 2220),
    ("c361036", "no_strict_an"): (47979, 0),
    ("c361036", "strict_an"): (45759, 2220),
    ("441949d", "no_strict_an"): (47979, 0),
    ("441949d", "strict_an"): (45759, 2220),
    ("f0bcc5f", "no_strict_an"): (47984, 0),
    ("f0bcc5f", "strict_an"): (47396, 588),
    ("ab5fd3b", "no_strict_an"): (47984, 0),
    ("ab5fd3b", "strict_an"): (47396, 588),
    ("dec62a8", "no_strict_an"): (47660, 0),
    ("dec62a8", "strict_an"): (46164, 1496),
}


def main() -> int:
    if str(SPACE_DIR) not in sys.path:
        sys.path.insert(0, str(SPACE_DIR))

    data = json.loads(RESULTS_PATH.read_text())
    results_text = RESULTS_PATH.read_text()
    for harbor_res_path in HARBOR_RESULTS_PATHS:
        if harbor_res_path.exists():
            assert results_text == harbor_res_path.read_text(), (
                f"space/results.json has drifted from {harbor_res_path}"
            )

    eva = data["models"]["eva02_large"]
    sig = data["models"]["siglip2_so400m"]

    # 1. Recompute deltas from top-1 percentages for active subset and both documented subsets
    sig_delta = round(sig["regt_top1"] - sig["imgt_top1"], 2)
    eva_delta = round(eva["regt_top1"] - eva["imgt_top1"], 2)
    assert sig_delta == sig["delta"], f"SigLIP delta mismatch: {sig_delta} vs {sig['delta']}"
    assert eva_delta == eva["delta"], f"EVA delta mismatch: {eva_delta} vs {eva['delta']}"

    # 2. Verify declared subset counts and 50,000-image partition conservation (no loose threshold)
    n_total = int(data["total_seen"])
    assert n_total == 50000, f"Expected total_seen=50000, got {n_total}"

    rev_prefix = str(data.get("dataset_revision", ""))[:7]
    subset_mode = data.get("subset_mode")
    strict_an = data.get("strict_an")
    assert (subset_mode == "strict_an" and strict_an is True) or (
        subset_mode == "no_strict_an" and strict_an is False
    ), f"Inconsistent subset_mode={subset_mode!r} vs strict_an={strict_an!r}"

    expected_pair = DECLARED_SUBSET_COUNTS.get((rev_prefix, subset_mode))
    assert expected_pair is not None, (
        f"Unregistered (dataset_revision[:7], subset_mode)=({rev_prefix!r}, {subset_mode!r})"
    )

    n_regraded = int(data["an_count"])
    subset_n = int(data["subset_n"])
    neg1_excluded_n = int(data["neg1_excluded_n"])
    any_ge0_count = int(data["any_ge0_count"])
    empty_raw_count = int(data["empty_raw_count"])
    only_neg1_count = int(data["only_neg1_count"])

    assert empty_raw_count + only_neg1_count + any_ge0_count == n_total, (
        f"50k partition broken: {empty_raw_count} + {only_neg1_count} + {any_ge0_count} != {n_total}"
    )
    assert (subset_n, neg1_excluded_n) == expected_pair, (
        f"Declared subset ({rev_prefix}, {subset_mode}) expected {expected_pair}, got ({subset_n}, {neg1_excluded_n})"
    )
    assert n_regraded == subset_n, f"an_count={n_regraded} != subset_n={subset_n}"
    assert subset_n + neg1_excluded_n == any_ge0_count, (
        f"subset_n ({subset_n}) + neg1_excluded_n ({neg1_excluded_n}) != any_ge0_count ({any_ge0_count})"
    )

    subsets = data.get("subsets") or {}
    for req_mode in ("no_strict_an", "strict_an"):
        assert req_mode in subsets, f"Missing '{req_mode}' in results.json['subsets']"
        s_entry = subsets[req_mode]
        req_expected = DECLARED_SUBSET_COUNTS[(rev_prefix, req_mode)]
        assert (int(s_entry["subset_n"]), int(s_entry["neg1_excluded_n"])) == req_expected, (
            f"subsets[{req_mode!r}] counts {(s_entry['subset_n'], s_entry['neg1_excluded_n'])} != {req_expected}"
        )
        for m_key in ("eva02_large", "siglip2_so400m"):
            m = s_entry["models"][m_key]
            assert round(m["regt_top1"] - m["imgt_top1"], 2) == m["delta"]
            assert m["mcnemar_ci95_pp"] > 0
        ab = (s_entry.get("ablations") or {}).get("siglip2_so400m_single_prompt_lower")
        assert isinstance(ab, dict), f"Missing single-prompt lowercased ablation in subsets[{req_mode!r}]"
        assert round(ab["regt_top1"] - ab["imgt_top1"], 2) == ab["delta"]
        assert ab["mcnemar_ci95_pp"] > 0

    no_strict = subsets["no_strict_an"]
    strict = subsets["strict_an"]

    # 2b. Verify required results.json metadata, reported(+source), tolerance->verdict, and per_image_predictions.jsonl
    assert data.get("claim_id") == "reimagenet_imgt_to_regt_shift"
    assert data.get("entrypoint") == "bash harbor_task/run.sh"
    assert data.get("hardware") and float(data.get("runtime_min", 0)) > 0
    assert data.get("git_commit") and data.get("git_commit") != "unknown"
    reported = data.get("reported") or {}
    assert reported.get("source"), "Missing reported.source in results.json"
    assert reported.get("supervised_delta_range_pp") == [0.2, 1.3], (
        f"Expected reported.supervised_delta_range_pp == [0.2, 1.3], got {reported.get('supervised_delta_range_pp')!r}"
    )
    tolerance = data.get("tolerance") or {}
    assert isinstance(tolerance, dict), "Expected structured tolerance dict in results.json"
    assert tolerance.get("supervised_delta_range_pp") == [0.2, 1.3], (
        f"Expected tolerance.supervised_delta_range_pp == [0.2, 1.3], got {tolerance.get('supervised_delta_range_pp')!r}"
    )
    assert data.get("verdict") == "partially reproduced", (
        f"Expected verdict='partially reproduced', got {data.get('verdict')!r}"
    )
    assert "5,931" in str(data.get("verdict_reason", "")), "Expected 7 Dec / 5,931 reason in verdict_reason"

    pred_candidates = [
        SPACE_DIR.parent / "harbor_task" / "per_image_predictions.jsonl",
        SPACE_DIR / "harbor_task" / "per_image_predictions.jsonl",
    ]
    pred_jsonl = next((p for p in pred_candidates if p.exists()), None)
    if pred_jsonl is not None:
        n_rows = 0
        n_in_no_strict = 0
        n_in_strict = 0
        with pred_jsonl.open() as f:
            for line in f:
                row = json.loads(line)
                n_rows += 1
                assert "in_no_strict_an" in row and "in_strict_an" in row, (
                    "Missing subset flags in per_image_predictions.jsonl"
                )
                assert row["in_no_strict_an"] is True
                assert row["in_strict_an"] is (not row["has_neg1"])
                n_in_no_strict += int(row["in_no_strict_an"])
                n_in_strict += int(row["in_strict_an"])
        assert n_rows == no_strict["subset_n"], f"Expected {no_strict['subset_n']} rows in jsonl, got {n_rows}"
        assert n_in_no_strict == no_strict["subset_n"]
        assert n_in_strict == strict["subset_n"], (
            f"Expected {strict['subset_n']} in_strict_an rows in jsonl, got {n_in_strict}"
        )
    else:
        print(
            "[NOTE] per_image_predictions.jsonl not present in standalone Space copy; skipping row-level audit.",
            file=sys.stderr,
        )

    # 3. Verify all interactive validation specimens exist and belong to both subsets (non-empty ReGT, no -1)
    by_name = {d["image_name"]: d for d in data["sample_disagreements"]}
    for p in data.get("pinned_specimens", []):
        by_name[p["image_name"]] = p

    expected_cases = [
        ("ILSVRC2012_val_00027610.JPEG", "siglip_pred", 866, False, True),
        ("ILSVRC2012_val_00049993.JPEG", "siglip_pred", 531, False, True),
        ("ILSVRC2012_val_00033712.JPEG", "eva_pred", 118, True, False),
    ]
    for img_name, pred_field, expected_id, orig_ok, rev_ok in expected_cases:
        assert img_name in by_name, f"Missing {img_name} in results.json"
        rec = by_name[img_name]
        assert rec["regt"] and all(int(c) >= 0 for c in rec["regt"]), f"{img_name} is not an included valid ReGT row"
        assert rec[pred_field] == expected_id, f"{img_name} {pred_field}={rec[pred_field]} != {expected_id}"
        assert (expected_id in rec["imgt"]) == orig_ok, f"{img_name} imgt check failed"
        assert (expected_id in rec["regt"]) == rev_ok, f"{img_name} regt check failed"

    # 4. Verify rendered HTML from app.py contains exact numbers for BOTH subsets and zero overclaiming/base64
    if "--json-only" in sys.argv[1:]:
        print(
            f"OK (json-only): verified mode={subset_mode} (rev={rev_prefix}) n={n_regraded}/{n_total} "
            f"[no_strict={no_strict['subset_n']}, strict={strict['subset_n']}], "
            f"SigLIP2 {sig['imgt_top1']}->{sig['regt_top1']} ({sig_delta:+.2f} ± {sig['mcnemar_ci95_pp']:.2f} pp), "
            f"EVA02 {eva['imgt_top1']}->{eva['regt_top1']} ({eva_delta:+.2f} ± {eva['mcnemar_ci95_pp']:.2f} pp)"
        )
        return 0

    import app

    rendered = "\n".join(
        [
            app._render_evidence_strip(),
            app._render_author_note(),
            app._render_story_strip(),
            app._render_paper_intro(),
            app._render_scale_strip(),
            app._render_results_strip(),
            app._render_limitations_block(),
            app._render_history_strip(),
            app.render_specimen_plate("plow_tractor"),
            app.render_specimen_plate("crab_species"),
        ]
    )

    sig_imgt_se = app._binomial_se_pct(sig["imgt_top1"], n_regraded)
    sig_regt_se = app._binomial_se_pct(sig["regt_top1"], n_regraded)
    eva_imgt_se = app._binomial_se_pct(eva["imgt_top1"], n_regraded)
    eva_regt_se = app._binomial_se_pct(eva["regt_top1"], n_regraded)

    required_tokens = [
        f"{n_regraded:,}",
        f"{no_strict['subset_n']:,}",
        f"{strict['subset_n']:,}",
        f"{strict['neg1_excluded_n']:,}",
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
        f"{strict['eva02_delta_pp']:+.2f} pp",
        f"{strict['siglip2_delta_pp']:+.2f} pp",
        f"±{sig['mcnemar_ci95_pp']:.2f} pp",
        f"±{eva['mcnemar_ci95_pp']:.2f} pp",
        f"±{sig_imgt_se:.2f} pp",
        f"±{1.96 * sig_imgt_se:.2f} pp",
        f"±{sig_regt_se:.2f} pp",
        f"±{1.96 * sig_regt_se:.2f} pp",
        f"±{eva_imgt_se:.2f} pp",
        f"±{1.96 * eva_imgt_se:.2f} pp",
        f"±{eva_regt_se:.2f} pp",
        f"±{1.96 * eva_regt_se:.2f} pp",
        f"{data['total_seconds']:.2f}s",
        "ILSVRC2012_val_00033712",
    ]
    for token in required_tokens:
        assert token in rendered, f"Expected '{token}' in rendered HTML"

    # 5. Verify DataFrames, sentinel cleanup, and softened causal phrasing
    assert len(app.comparison_df) == 2
    assert len(app.disagree_df) == len(data["sample_disagreements"])
    assert not app.disagree_df["ReImageNet ReGT"].str.contains("toilet tissue", case=False).any(), (
        "Corrupted -1 sentinel ('toilet tissue') leaked into disagree_df"
    )
    assert "data:image/" not in rendered, "Found unexpected base64 image blob in rendered HTML"
    assert "It learned grass = cow" not in rendered, "Found overclaimed phrase in rendered HTML"
    assert "memoriz" not in rendered.lower(), "Found disallowed 'memorization' causal explanation in rendered HTML"
    assert "single-label habits" not in rendered.lower(), "Found disallowed 'single-label habits' claim in rendered HTML"
    assert "ILSVRC2012_val_00049598" not in app.render_specimen_plate("crab_species"), (
        "Excluded specimen 00049598 still rendered in Specimen 4 plate"
    )

    print(
        f"OK: verified mode={subset_mode} (rev={rev_prefix}) n={n_regraded}/{n_total} "
        f"[no_strict={no_strict['subset_n']}, strict={strict['subset_n']}], "
        f"SigLIP2 {sig['imgt_top1']}->{sig['regt_top1']} ({sig_delta:+.2f} ± {sig['mcnemar_ci95_pp']:.2f} pp), "
        f"EVA02 {eva['imgt_top1']}->{eva['regt_top1']} ({eva_delta:+.2f} ± {eva['mcnemar_ci95_pp']:.2f} pp)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
