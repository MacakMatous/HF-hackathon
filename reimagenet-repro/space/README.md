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

![What is a tiger cat? — Four-panel annotated field-guide contact sheet](./tiger-cat-cover.svg)

## What confused me—and how this interaction clears it up

When I first read the ReImageNet paper (*Doomed to Re-Annotate, Forever: The ImageNet Story*) and ran the reproduction, the headline numbers felt backwards at a glance: **why did switching to cleaner, revised labels make a zero-shot model (`SigLIP 2`) jump by `+1.99 pp`, while a strong ImageNet-supervised model (`EVA-02-Large`) barely moved—and in my run even dipped by `−0.61 pp`?**

Seeing a table of percentages didn’t make that click. What cleared it up was separating **what the model predicted** from **what the answer key allowed**:

- In ImageNet-1k, each photo has a single official label—even when two objects share the frame (like a **tractor** pulling a **plow**) or when the original label is slightly off (like calling a **digital watch** a **stopwatch**).
- A model trained directly on ImageNet (`EVA-02-Large`) learns the quirks and single-label habits of the original exam key. A zero-shot vision-language model (`SigLIP 2`) names what is actually in the photo—so the old single-label key penalizes it for being right about a second object or a cleaner category name.
- By locking the model’s prediction in place and letting you flip only the **answer key** (`Original` vs. `Revised`), you can see in ten seconds that **the model didn’t change—only what counts as a correct answer did.**
