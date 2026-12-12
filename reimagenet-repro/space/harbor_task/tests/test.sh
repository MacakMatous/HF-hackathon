#!/usr/bin/env bash
set -euo pipefail

RESULTS_JSON="${1:-results.json}"
REWARD_OUT="${2:-reward.txt}"

python3 - "$RESULTS_JSON" "$REWARD_OUT" <<'PY'
import json, sys
from pathlib import Path

results_path = Path(sys.argv[1])
reward_path = Path(sys.argv[2])

if not results_path.exists():
    print(f"Missing {results_path}", file=sys.stderr)
    reward_path.write_text("0\n")
    sys.exit(1)

try:
    data = json.loads(results_path.read_text())
except json.JSONDecodeError as exc:
    print(f"Invalid JSON in {results_path}: {exc}", file=sys.stderr)
    reward_path.write_text("0\n")
    sys.exit(1)

# Exact expected (subset_n, neg1_excluded_n) by vrg-prague/ReImageNet revision prefix and declared subset_mode.
# - 441949d / c361036 / 4230bf2: Dec 2026 NeurIPS poster release (any_ge0 = 47,979; neg1_with_ge0 = 2,220)
# - f0bcc5f / ab5fd3b / 83169c3 / fdba1e9: Aug 2026 NeurIPS camera-ready (any_ge0 = 47,984; neg1_with_ge0 = 588)
# - dec62a8: May 2026 initial release (any_ge0 = 47,660; neg1_with_ge0 = 1,496)
DECLARED_SUBSET_COUNTS = {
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

is_full_run = data.get("smoke") is False
total_seen = int(data.get("total_seen", 0))
an_count = int(data.get("an_count", 0))
subset_mode = data.get("subset_mode")
strict_an = data.get("strict_an")
subset_n = int(data.get("subset_n", -1))
neg1_excluded_n = int(data.get("neg1_excluded_n", -1))
any_ge0_count = int(data.get("any_ge0_count", -1))
empty_raw_count = int(data.get("empty_raw_count", -1))
only_neg1_count = int(data.get("only_neg1_count", -1))
rev_prefix = str(data.get("dataset_revision", ""))[:7]

expected_pair = DECLARED_SUBSET_COUNTS.get((rev_prefix, subset_mode))
subsets_dict = data.get("subsets") or {}

mode_consistent = (
    (subset_mode == "strict_an" and strict_an is True)
    or (subset_mode == "no_strict_an" and strict_an is False)
)
partition_conserved = (
    empty_raw_count >= 0
    and only_neg1_count >= 0
    and any_ge0_count >= 0
    and (empty_raw_count + only_neg1_count + any_ge0_count == total_seen)
)
subset_matches_declared = (
    expected_pair is not None
    and (subset_n, neg1_excluded_n) == expected_pair
    and an_count == subset_n
    and (subset_n + neg1_excluded_n == any_ge0_count)
)
both_subsets_documented = (
    "no_strict_an" in subsets_dict
    and "strict_an" in subsets_dict
    and int(subsets_dict["no_strict_an"].get("subset_n", -1)) == any_ge0_count
    and int(subsets_dict["no_strict_an"].get("neg1_excluded_n", -1)) == 0
    and (
        int(subsets_dict["strict_an"].get("subset_n", -1))
        + int(subsets_dict["strict_an"].get("neg1_excluded_n", -1))
        == any_ge0_count
    )
)

lang_deltas = data.get("lang_deltas") or []
sup_deltas = data.get("sup_deltas") or []
lang_delta = max(lang_deltas) if lang_deltas else 0.0
sup_delta = max(sup_deltas) if sup_deltas else 0.0

reported = data.get("reported") or {}
tolerance = data.get("tolerance") or {}
verdict = data.get("verdict")
verdict_reason = str(data.get("verdict_reason", ""))

reported_valid = (
    isinstance(reported, dict)
    and bool(reported.get("source"))
    and "siglip2_delta_pp" in reported
    and "eva02_delta_pp" in reported
    and int(reported.get("an_count", 0)) == 48114
)

# Compute expected verdict directly from tolerance spec
tol_valid = isinstance(tolerance, dict) and "supervised_delta_range_pp" in tolerance
if tol_valid:
    sup_lo, sup_hi = tolerance["supervised_delta_range_pp"]
    min_lang = float(tolerance.get("directional_min_lang_delta_pp", 1.5))
    min_gap = float(tolerance.get("directional_min_gap_pp", 1.5))
    sig_tol = float(tolerance.get("siglip2_delta_abs_tol_pp", 0.5))
    sig_ok = abs(lang_delta - float(reported.get("siglip2_delta_pp", 2.61))) <= sig_tol
    eva_ok = float(sup_lo) <= sup_delta <= float(sup_hi)
    count_ok = subset_n == int(reported.get("an_count", 48114))
    dir_ok = (lang_delta >= min_lang) and (lang_delta > sup_delta + min_gap)
    expected_verdict = (
        "reproduced" if (sig_ok and eva_ok and count_ok)
        else ("partially reproduced" if dir_ok else "not reproduced")
    )
    verdict_consistent = (verdict == expected_verdict) and bool(verdict_reason)
else:
    dir_ok = (lang_delta >= 1.5) and (lang_delta > sup_delta + 1.5)
    verdict_consistent = False

metadata_valid = (
    data.get("entrypoint") == "bash harbor_task/run.sh"
    and bool(data.get("hardware"))
    and float(data.get("runtime_min", 0)) > 0
    and bool(data.get("git_commit"))
)

passed = (
    is_full_run
    and total_seen == 50000
    and mode_consistent
    and partition_conserved
    and subset_matches_declared
    and both_subsets_documented
    and reported_valid
    and tol_valid
    and verdict_consistent
    and metadata_valid
    and bool(lang_deltas)
    and bool(sup_deltas)
    and dir_ok
)
reward_path.write_text("1\n" if passed else "0\n")
print(
    f"smoke={data.get('smoke')}, rev={rev_prefix}, mode={subset_mode}, total_seen={total_seen}, "
    f"subset_n={subset_n} (expected={expected_pair}), neg1_excluded_n={neg1_excluded_n}, "
    f"lang_delta={lang_delta:.2f}, sup_delta={sup_delta:.2f}, verdict={verdict!r} -> reward={'1' if passed else '0'}"
)
sys.exit(0 if passed else 1)
PY
