#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-$ROOT_DIR/../.venv/bin/python}"
if [ ! -x "$PYTHON_BIN" ]; then
  PYTHON_BIN="python3"
fi
MODAL_BIN="${MODAL_BIN:-$(dirname "$PYTHON_BIN")/modal}"

if ! command -v "$MODAL_BIN" >/dev/null 2>&1; then
  MODAL_BIN="modal"
fi

SUBSET_FLAG="${1:---no-strict-an}"
echo "==> Running ReImageNet full Modal reproduction (4x L40S shards, ${SUBSET_FLAG})..."
"$MODAL_BIN" run "$ROOT_DIR/harbor_task/modal_runner.py" --no-smoke --num-shards 4 --batch-size 64 "$SUBSET_FLAG"

echo "==> Syncing results.json to Space..."
cp "$ROOT_DIR/harbor_task/results.json" "$ROOT_DIR/space/results.json"

echo "==> Verifying Harbor reward & Space numbers..."
bash "$ROOT_DIR/harbor_task/tests/test.sh" "$ROOT_DIR/harbor_task/results.json" "$ROOT_DIR/harbor_task/reward.txt"
"$PYTHON_BIN" "$ROOT_DIR/space/check_numbers.py"
"$PYTHON_BIN" "$ROOT_DIR/space/smoke_test.py"
