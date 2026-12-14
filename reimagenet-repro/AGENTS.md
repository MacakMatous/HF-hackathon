# ReImageNet Reproduction (`reimagenet-repro`) Agent Guide

## Repository Layout
- `space/`: Hugging Face Gradio Space (`app.py`, `illustrations.py`, `assets/`, `results.json`, `smoke_test.py`, `check_numbers.py`, `requirements.txt`, `README.md`, `DESIGN.md`, `tiger-cat-cover.svg`).
- `harbor_task/`: Modal-based reproduction and verification harness (`instruction.md`, `modal_runner.py`, `run.sh`, `requirements.txt`, `results.json`, `smoke_result.json`, `per_image_predictions.jsonl`, `PER_IMAGE_PREDICTIONS_README.md`, `logs/`, `reward.txt`, `environment/Dockerfile`, `environment/requirements.txt`, `tests/test.sh`).

## Python Environment & Commands
- Use an activated Python 3 environment with dependencies installed (`space/requirements.txt` pins `gradio==5.16.0`, `pandas==2.2.3` for HF Spaces; `harbor_task/requirements.txt` pins `modal==1.7.0` and evaluation packages).
- Run all checks from `reimagenet-repro/`:
  - **Entrypoint (Modal rerun + automated checks)**:
    `bash harbor_task/run.sh` (or `bash harbor_task/run.sh --limit 64` for a fast smoke pass)
  - **Smoke test** (4 specimens, 3 WebP assets, CSS/a11y invariants):
    `python3 space/smoke_test.py`
  - **Numbers & parity check** (`space/results.json` vs `harbor_task/results.json`, deltas, SE/CI tokens, subset flags, no base64 image blobs):
    `python3 space/check_numbers.py`
  - **Launch Space locally**:
    `python3 space/app.py`
  - **Verification check script** (`reward.txt` = `1`/`0`):
    `bash harbor_task/tests/test.sh harbor_task/results.json harbor_task/reward.txt`

## Code Reading Rule (Bounded Reads Only)
- Never full-read `space/app.py` or `space/illustrations.py`.
- First locate targets with `rg -n`, then read bounded line slices (`<= 150` lines).

## Verification Rules
- **Local-first verification**: Verify UI, layout, and interactions on `localhost` before testing live Hugging Face Spaces.
- Run `harbor_task/tests/test.sh`, `space/smoke_test.py`, and `space/check_numbers.py` after any edit to `harbor_task/` or `space/`.
