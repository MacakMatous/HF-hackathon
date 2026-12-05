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

is_full_run = data.get("smoke") is False
total_seen = int(data.get("total_seen", 0))
an_count = int(data.get("an_count", 0))
lang_deltas = data.get("lang_deltas") or []
sup_deltas = data.get("sup_deltas") or []
lang_delta = max(lang_deltas) if lang_deltas else 0.0
sup_delta = max(sup_deltas) if sup_deltas else 0.0

# Verify full 50k run and language-supervised delta >= 1.5 pp & > supervised delta + 1.5 pp
passed = (
    is_full_run
    and total_seen == 50000
    and an_count >= 48000
    and bool(lang_deltas)
    and bool(sup_deltas)
    and (lang_delta >= 1.5)
    and (lang_delta > sup_delta + 1.5)
)
reward_path.write_text("1\n" if passed else "0\n")
print(
    f"smoke={data.get('smoke')}, total_seen={total_seen}, an_count={an_count}, "
    f"lang_delta={lang_delta:.2f}, sup_delta={sup_delta:.2f} -> reward={'1' if passed else '0'}"
)
sys.exit(0 if passed else 1)
PY
