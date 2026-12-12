# ReImageNet Reproduction (`reimagenet-repro`) Agent Guide

## Repository Layout
- `space/`: Hugging Face Gradio Space (`app.py`, `illustrations.py`, `assets/`, `results.json`, `smoke_test.py`, `check_numbers.py`, `requirements.txt`, `README.md`, `DESIGN.md`, `tiger-cat-cover.svg`).
- `harbor_task/`: Reproduction evaluation harness (`instruction.md`, `modal_runner.py`, `results.json`, `smoke_result.json`, `reward.txt`, `environment/Dockerfile`, `environment/requirements.txt`, `tests/test.sh`).
- `upstream/`: Upstream paper/site reference clone (`blog/`, `classes/`, `eval_corrections/`, `expert_annotations/`, `images/`, `neurips-blog/`, `visualization/`, `index.html`, `config.js`).

## Python Environment & Commands
- System `python3` lacks `gradio`. Use the parent workspace venv:
  `python3` (Python 3.14.3; `space/requirements.txt` pins `gradio==5.16.0`, `pandas==2.2.3` for HF Spaces).
- Run all checks from `reimagenet-repro/`:
  - **Smoke test** (4 specimens, 3 WebP assets, CSS/a11y invariants):
    `python3 space/smoke_test.py`
  - **Numbers & parity check** (`space/results.json` vs `harbor_task/results.json`, deltas, SE/CI tokens, no base64 image blobs):
    `python3 space/check_numbers.py`
  - **Launch Space locally**:
    `python3 space/app.py`
  - **Harbor reward script**:
    `bash harbor_task/tests/test.sh harbor_task/results.json harbor_task/reward.txt`

## Code Reading Rule (Bounded Reads Only)
- Never full-read `space/app.py` (1,416 lines) or `space/illustrations.py` (513 lines).
- First locate targets with `rg -n`, then call `read_file` with `StartLine`/`EndLine` covering `<= 150` lines.

## File Map
- `space/app.py` (1,416 lines):
  - `1–111`: Imports, `gr.set_static_paths`, `results.json` load, `CASES`, `EVIDENCE_LINKS`
  - `112–253`: Game helpers & callbacks (`_find_record`, `_get_prediction`, `_render_score_badge`, `_render_game_reveal`, `on_game_guess`, `on_quick_btn_1`, `on_quick_btn_2`, `on_case_change`)
  - `254–608`: `_binomial_se_pct`, section renderers (`_render_evidence_strip`, `_render_author_note`, `_render_story_strip`, `_render_paper_intro`, `_render_encyclopedia_section`, `_render_scale_strip`, `_render_results_strip`, `_render_limitations_block`, `_render_history_strip`), `_clean_regt_names`
  - `609–650`: `comparison_df`, `disagree_df`, `GOOGLE_FONTS_HEAD`
  - `651–1255`: `KUBASTA_CSS`
  - `1257–1416`: `SCROLL_REVEAL_JS`, `gr.Blocks` layout & wiring, `demo.launch(allowed_paths=[str(ASSETS_DIR)])`
- `space/illustrations.py` (513 lines):
  - `1–26`: `ASSETS_DIR`, `_asset_url`
  - `27–208`: `kubasta_svg_defs`, `story_panel_svg`, `dalmatian_cherries_svg`
  - `209–302`: `pipeline_flow_svg`
  - `303–402`: `render_specimen_plate`, `render_annotation_overlay`
  - `403–513`: `history_panel_svg`

## Verification Rules
- **Local-first verification**: Always verify UI, layout, and interactions on `localhost` (`space/app.py`) before testing live Hugging Face Spaces, to avoid 60s `chrome_devtools` timeouts on cold-starting Spaces.
- Run both `space/smoke_test.py` and `space/check_numbers.py` after any edit to `space/`.
