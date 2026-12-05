---
title: ReImageNet Reproduction (arXiv 2608.13783)
emoji: 🔍
colorFrom: yellow
colorTo: indigo
sdk: gradio
sdk_version: 5.16.0
app_file: app.py
pinned: false
---

# Same Photo. Different Grade. — ReImageNet Explainer (`arXiv:2608.13783`)

*Field-guide warm-up: an example of single-label ambiguity in ImageNet (`n02123159` “tiger cat”), before testing plow/tractor, digital watch, and rock crab specimens interactively in the app.*

![What is a tiger cat? — Four-panel annotated field-guide contact sheet](./tiger-cat-cover.svg)

## What confused me—and how this interaction clears it up

When I first read the ReImageNet paper (*Doomed to Re-Annotate, Forever: The ImageNet Story*) and ran the reproduction, the headline numbers felt backwards at a glance: **why did switching to cleaner, revised labels make a zero-shot model (`SigLIP 2`) jump by `+1.99 pp`, while a strong ImageNet-supervised model (`EVA-02-Large`) barely moved—and in my run even dipped by `−0.61 pp`?**

Seeing a table of percentages didn’t make that click. What cleared it up was separating **what the model predicted** from **what the answer key allowed**:

- In ImageNet-1k, each photo has a single official label—even when two objects share the frame (like a **tractor** pulling a **plow**) or when the original label is slightly off (like calling a **digital watch** a **stopwatch**).
- In our run across `48,484` images, **SigLIP 2 gained `1.99` percentage points** (`73.64% → 75.63%`) while **EVA-02-Large lost `0.61` points** (`91.25% → 90.64%`, whereas the paper’s EVA-02-Large result was slightly positive at `+0.05 pp`, `91.33% → 91.38%`).
- One plausible interpretation is that an ImageNet-supervised model (`EVA-02-Large`) aligns closely with the original single-label conventions, whereas a zero-shot vision-language model (`SigLIP 2`) is less tied to them—though a two-model comparison alone does not prove that mechanism.
- By locking each model’s prediction in place and letting you flip only the **answer key** (`Original` vs. `Revised`), the interactive grader shows how **only what counts as a correct answer changed**—including both `Wrong → Correct` and `Correct → Wrong` flips.

## Public Evidence & Reproducibility
- **Paper:** [arXiv:2608.13783](https://arxiv.org/abs/2608.13783) · **Official Repo:** [klarajanouskova/ImageNet](https://github.com/klarajanouskova/ImageNet) · **Dataset:** [vrg-prague/ReImageNet](https://huggingface.co/datasets/vrg-prague/ReImageNet)
- **Reproduction Runner & Verification:** [`modal_runner.py`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/harbor_task/modal_runner.py) · [`results.json`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/space/results.json) · [`test.sh`](https://github.com/MacakMatous/HF-hackathon/blob/main/reimagenet-repro/harbor_task/tests/test.sh)

## Scope & Honest Limitations
- Evaluated 2 of the paper’s models (`google/siglip2-so400m-patch14-384` with single prompt `"a photo of a {class}."` on the first comma-delimited synset name, and `timm:eva02_large_patch14_448.mim_m38m_ft_in22k_in1k`) across `48,484` non-empty `ReGT` rows (including `-1` flags; paper `A\N` subset: `48,114`).
- Specimen photos in the Space UI are CC-licensed Wikimedia stand-ins rather than raw ILSVRC2012 JPEGs.
