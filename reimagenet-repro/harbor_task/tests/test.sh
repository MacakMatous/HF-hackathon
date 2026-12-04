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

data = json.loads(results_path.read_text())
# Verify language-supervised delta > supervised delta + 1.5 pts
lang_delta = max(data.get("lang_deltas", [0.0]))
sup_delta = max(data.get("sup_deltas", [0.0]))

passed = (lang_delta >= 1.5) and (lang_delta > sup_delta + 1.0)
reward_path.write_text("1\n" if passed else "0\n")
print(f"lang_delta={lang_delta:.2f}, sup_delta={sup_delta:.2f} -> reward={'1' if passed else '0'}")
PY
