# Reproduction Task: Doomed to Re-Annotate, Forever: The ImageNet Story (arXiv:2608.13783)

## Claim
On the 48,114 ImageNet-1k validation images with at least one valid class (`A \ N`), switching from original single-label ImageNet-1k ground truth (`ImGT`) to the multilabel `ReGT` annotations (`vrg-prague/ReImageNet`) increases top-1 accuracy substantially more for language-supervised models than for supervised ImageNet classifiers:
- Language-supervised: `Gemma 4` (`69.48 -> 74.87`, `+5.39`), `Qwen3-VL` (`+6.09`), `SigLIP2` (`85.82 -> 88.43`, `+2.61`)
- Supervised ImageNet classifiers: `EffNet-L2` (`+0.70`), `EVA-02` (`91.33 -> 91.38`, `+0.05`; supervised range `0.2-1.3 pp` in arXiv v1 / NeurIPS poster abstract)

*Note: `harbor_task/` is a Modal-based reproduction and verification harness (`bash harbor_task/run.sh`) rather than a standalone Harbor container task.*

## Metric & Protocol
- Top-1 accuracy (%) on `A \ N` (48,114 images), higher is better.
- Prediction is counted as correct if it lies in the target label set (`ReGT` labels + equivalent classes, or original `ImGT` label).

## Falsification Criterion
Using the released `ReGT` labels, the `ImGT -> ReGT` gain for an open MLLM (`Gemma 4` or `Qwen3-VL`) or zero-shot `SigLIP 2` is not clearly larger than for `EVA-02` / `EfficientNet-L2` (e.g., language-supervised gain falls below ~1.5 points, or supervised models gain comparably).

## Starting Material
- Annotations: `https://huggingface.co/datasets/vrg-prague/ReImageNet`
- Images: `https://huggingface.co/datasets/ILSVRC/imagenet-1k` (validation split, 50,000 images)
- Official repo: `https://github.com/klarajanouskova/ImageNet`
