#!/usr/bin/env bash
set -euo pipefail

HARBOR_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$HARBOR_DIR/.." && pwd)"
LOG_DIR="$HARBOR_DIR/logs"
mkdir -p "$LOG_DIR"

PYTHON_BIN="${PYTHON_BIN:-python3}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  echo "ERROR: '$PYTHON_BIN' not found on PATH. Set PYTHON_BIN to a valid Python 3 interpreter." >&2
  exit 1
fi

MODAL_BIN="${MODAL_BIN:-modal}"
if ! command -v "$MODAL_BIN" >/dev/null 2>&1; then
  CANDIDATE_MODAL="$(dirname "$(command -v "$PYTHON_BIN")")/modal"
  if [ -x "$CANDIDATE_MODAL" ]; then
    MODAL_BIN="$CANDIDATE_MODAL"
  else
    echo "ERROR: 'modal' CLI not found on PATH." >&2
    echo "Install dependencies with 'pip install -r harbor_task/requirements.txt' and authenticate via 'modal setup'." >&2
    exit 1
  fi
fi

SUBSET_FLAG="--no-strict-an"
SMOKE=0
LIMIT=500
SEED=42
DATASET_REVISION="4230bf2b5f558681e4fd04078bbd5de5137d84f6"
REQUIRED_SECRET="${MODAL_HF_SECRET_NAME:-hf-secret}"

usage() {
  cat <<'EOF'
Usage: bash harbor_task/run.sh [OPTIONS]

Options:
  --no-strict-an          Evaluate headline upstream A\N subset (n=47,979; default)
  --strict-an             Evaluate strict -1-free subset (n=45,759)
  --smoke                 Run fast 1x L40S smoke pass (default --limit 500 -> smoke_result.json)
  --limit N               Run fast 1x L40S smoke pass capped at N images (-> smoke_result.json)
  --seed N                Fixed random seed (default: 42)
  --dataset-revision SHA  Pinned vrg-prague/ReImageNet revision (default: 4230bf2...)
  -h, --help              Show this help message
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --no-strict-an)
      SUBSET_FLAG="--no-strict-an"
      shift
      ;;
    --strict-an)
      SUBSET_FLAG="--strict-an"
      shift
      ;;
    --smoke)
      SMOKE=1
      shift
      ;;
    --limit)
      if [ $# -lt 2 ]; then
        echo "ERROR: --limit requires an integer argument." >&2
        exit 1
      fi
      SMOKE=1
      LIMIT="$2"
      shift 2
      ;;
    --limit=*)
      SMOKE=1
      LIMIT="${1#*=}"
      shift
      ;;
    --seed)
      SEED="$2"
      shift 2
      ;;
    --seed=*)
      SEED="${1#*=}"
      shift
      ;;
    --dataset-revision)
      DATASET_REVISION="$2"
      shift 2
      ;;
    --dataset-revision=*)
      DATASET_REVISION="${1#*=}"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "ERROR: Unknown argument '$1'." >&2
      usage >&2
      exit 1
      ;;
  esac
done

# Fail early with a clear message if Modal auth or hf-secret is missing
if ! SECRET_JSON="$("$MODAL_BIN" secret list --json 2>/dev/null)"; then
  echo "ERROR: Unable to query Modal secrets. Run 'modal setup' to authenticate Modal first." >&2
  exit 1
fi

if ! "$PYTHON_BIN" -c '
import json, sys
target, raw = sys.argv[1], sys.argv[2]
secrets = json.loads(raw) if raw.strip() else []
names = {s.get("Name") or s.get("name") for s in secrets if isinstance(s, dict)}
sys.exit(0 if target in names else 1)
' "$REQUIRED_SECRET" "$SECRET_JSON"
then
  echo "ERROR: Required Modal secret '$REQUIRED_SECRET' is missing." >&2
  echo "Create it before running (requires gated access to vrg-prague/ReImageNet and ILSVRC/imagenet-1k):" >&2
  echo "  modal secret create $REQUIRED_SECRET HF_TOKEN=<your_huggingface_read_token>" >&2
  exit 1
fi

scrub_stream() {
  sed -E \
    -e 's#/Users/[A-Za-z0-9_.-]+#<HOME>#g' \
    -e 's#hf_[A-Za-z0-9]{20,}#<HF_TOKEN>#g' \
    -e 's#(^|[^A-Za-z0-9_])(ak|as)-[A-Za-z0-9]{10,}#\1<MODAL_TOKEN>#g' \
    -e 's#[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}#<EMAIL>#g'
}

cd "$ROOT_DIR"

if [ "$SMOKE" -eq 1 ]; then
  LOG_FILE="$LOG_DIR/modal_smoke_limit_${LIMIT}.log"
  echo "==> Running ReImageNet Modal smoke check (1x L40S, limit=${LIMIT}, ${SUBSET_FLAG}, seed=${SEED})..."
  "$MODAL_BIN" run harbor_task/modal_runner.py \
    --smoke \
    --max-images "$LIMIT" \
    --batch-size 64 \
    --seed "$SEED" \
    --dataset-revision "$DATASET_REVISION" \
    "$SUBSET_FLAG" 2>&1 | scrub_stream | tee "$LOG_FILE"
  echo "==> Smoke result written to harbor_task/smoke_result.json (log: harbor_task/logs/$(basename "$LOG_FILE"))."
  exit 0
fi

MODE_TAG="no_strict_an"
if [ "$SUBSET_FLAG" = "--strict-an" ]; then
  MODE_TAG="strict_an"
fi
LOG_FILE="$LOG_DIR/modal_full_${MODE_TAG}.log"

echo "==> Running ReImageNet full Modal reproduction (4x L40S shards, ${SUBSET_FLAG}, seed=${SEED})..."
"$MODAL_BIN" run harbor_task/modal_runner.py \
  --no-smoke \
  --num-shards 4 \
  --batch-size 64 \
  --seed "$SEED" \
  --dataset-revision "$DATASET_REVISION" \
  "$SUBSET_FLAG" 2>&1 | scrub_stream | tee "$LOG_FILE"

echo "==> Syncing results.json to Space..."
cp "$ROOT_DIR/harbor_task/results.json" "$ROOT_DIR/space/results.json"

echo "==> Verifying Modal harness reward & Space numbers..."
bash "$ROOT_DIR/harbor_task/tests/test.sh" "$ROOT_DIR/harbor_task/results.json" "$ROOT_DIR/harbor_task/reward.txt"
if "$PYTHON_BIN" -c "import gradio, pandas" >/dev/null 2>&1; then
  "$PYTHON_BIN" "$ROOT_DIR/space/check_numbers.py"
  "$PYTHON_BIN" "$ROOT_DIR/space/smoke_test.py"
else
  "$PYTHON_BIN" "$ROOT_DIR/space/check_numbers.py" --json-only
  echo "==> Skipping Gradio UI render smoke test (only 'modal' installed in host Python; install space/requirements.txt for UI checks)."
fi
