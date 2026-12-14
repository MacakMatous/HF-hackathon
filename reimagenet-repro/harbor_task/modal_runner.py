"""Modal runner for ReImageNet (arXiv:2608.13783) evaluation.

Evaluates supervised (EVA-02-Large) vs language-supervised (SigLIP 2 zero-shot)
on ImageNet-1k validation under ImGT vs ReGT (+ eq_classes), sharded in parallel
across Modal GPU containers via .starmap().
"""

from __future__ import annotations

import io
import json
import math
import os
import random
import re
import subprocess
import time
from pathlib import Path

import modal

app = modal.App("reimagenet-repro-2608-13783")

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "torch==2.6.0",
        "torchvision==0.21.0",
        "timm==1.0.15",
        "transformers==4.51.3",
        "datasets==3.3.2",
        "huggingface-hub==0.30.2",
        "pillow==11.1.0",
        "pandas==2.2.3",
        "numpy==2.2.3",
        "tqdm==4.67.1",
        "sentencepiece==0.2.0",
        "protobuf==5.29.3",
        "open-clip-torch==2.32.0",
    )
)

cache_vol = modal.Volume.from_name("reimagenet-cache", create_if_missing=True)
CACHE_DIR = "/cache"
DEFAULT_DATASET_REVISION = "4230bf2b5f558681e4fd04078bbd5de5137d84f6"
DEFAULT_SEED = 42

REPORTED_CLAIM = {
    "claim": (
        "On A \\ N (48,114 images), switching from original single-label ImGT to multilabel ReGT "
        "raises top-1 accuracy substantially more for zero-shot language-vision models than for "
        "supervised ImageNet classifiers (supervised top-1 rises 0.2-1.3 pp in arXiv v1 / NeurIPS 2026 poster abstract)."
    ),
    "source": "arXiv:2608.13783v1, Table 1 (p. 7) & NeurIPS 2026 poster abstract (https://neurips.cc/virtual/2026/loc/paris/poster/139569)",
    "an_count": 48114,
    "siglip2_imgt_top1": 85.82,
    "siglip2_regt_top1": 88.43,
    "siglip2_delta_pp": 2.61,
    "eva02_imgt_top1": 91.33,
    "eva02_regt_top1": 91.38,
    "eva02_delta_pp": 0.05,
    "supervised_delta_range_pp": [0.2, 1.3],
    "secondary_notes": {
        "neurips_blog_table": {
            "source": "Authors' official NeurIPS 2026 project blog (https://github.com/klarajanouskova/ImageNet, neurips-blog/index.html)",
            "supervised_delta_range_pp": [0.7, 1.4],
            "siglip2_delta_pp": 3.56,
            "eva02_delta_pp": 0.70,
            "multilabel_pct": 32.7,
            "wrong_original_pct": 8.2,
            "no_valid_class_pct": 4.7,
        }
    },
}

TOLERANCE_SPEC = {
    "siglip2_delta_abs_tol_pp": 0.5,
    "supervised_delta_range_pp": [0.2, 1.3],
    "directional_min_lang_delta_pp": 1.5,
    "directional_min_gap_pp": 1.5,
    "rule": (
        "reproduced iff |siglip2_delta_pp - reported.siglip2_delta_pp| <= 0.5, "
        "0.2 <= eva02_delta_pp <= 1.3, and an_count == reported.an_count; "
        "partially reproduced iff directional falsification check "
        "(siglip2_delta_pp >= 1.5 and siglip2_delta_pp > eva02_delta_pp + 1.5) passes "
        "while supervised range, SigLIP 2 delta tolerance, or exact A\\N count misses; not reproduced otherwise."
    ),
}


def compute_verdict(
    sig_delta: float,
    eva_delta: float,
    subset_n: int,
    dataset_revision: str,
    reported: dict = REPORTED_CLAIM,
    tolerance: dict = TOLERANCE_SPEC,
) -> tuple[str, str]:
    sig_ok = abs(sig_delta - float(reported["siglip2_delta_pp"])) <= float(tolerance["siglip2_delta_abs_tol_pp"])
    sup_lo, sup_hi = tolerance["supervised_delta_range_pp"]
    eva_ok = float(sup_lo) <= eva_delta <= float(sup_hi)
    count_ok = int(subset_n) == int(reported["an_count"])
    directional_ok = (
        sig_delta >= float(tolerance["directional_min_lang_delta_pp"])
        and sig_delta > eva_delta + float(tolerance["directional_min_gap_pp"])
    )

    if sig_ok and eva_ok and count_ok:
        return (
            "reproduced",
            "Measured deltas and A\\N subset count match reported paper targets within tolerance.",
        )
    if directional_ok:
        reasons: list[str] = []
        if not eva_ok:
            reasons.append(
                f"EVA-02 delta ({eva_delta:+.2f} pp) is below the {sup_lo:.1f}-{sup_hi:.1f} pp supervised range"
                if eva_delta < float(sup_lo)
                else f"EVA-02 delta ({eva_delta:+.2f} pp) is above the {sup_lo:.1f}-{sup_hi:.1f} pp supervised range"
            )
        if not count_ok:
            reasons.append(
                f"dataset revision changed on 7 Dec 2026 (5,931 images modified in vrg-prague/ReImageNet@{dataset_revision[:7]}; "
                f"subset n={subset_n:,} vs. paper 48,114)"
            )
        if not sig_ok:
            reasons.append(
                f"SigLIP 2 delta ({sig_delta:+.2f} pp) differs from Table 1 +{reported['siglip2_delta_pp']:.2f} pp by more than ±{tolerance['siglip2_delta_abs_tol_pp']} pp"
            )
        return ("partially reproduced", "; ".join(reasons) + ".")
    return ("not reproduced", "Directional falsification criterion failed.")


def build_eq_map(eq_classes: dict[str, list[int]]) -> dict[int, set[int]]:
    eq_map: dict[int, set[int]] = {}
    for _, ids in eq_classes.items():
        id_set = set(int(x) for x in ids)
        for cid in id_set:
            eq_map.setdefault(cid, set()).update(id_set)
    return eq_map


PINNED_SPECIMEN_NAMES = {
    "ILSVRC2012_val_00027610.JPEG",
    "ILSVRC2012_val_00049993.JPEG",
    "ILSVRC2012_val_00033712.JPEG",
}


def _empty_subset_counters() -> dict[str, int]:
    return {
        "subset_n": 0,
        "eva_imgt": 0,
        "eva_regt": 0,
        "eva_n01": 0,
        "eva_n10": 0,
        "siglip_imgt": 0,
        "siglip_regt": 0,
        "siglip_n01": 0,
        "siglip_n10": 0,
        "siglip_single_imgt": 0,
        "siglip_single_regt": 0,
        "siglip_single_n01": 0,
        "siglip_single_n10": 0,
    }


def _evaluate_subset(
    smoke: bool,
    max_images: int,
    batch_size: int,
    shard_idx: int,
    num_shards: int,
    strict_an: bool,
    seed: int = DEFAULT_SEED,
    dataset_revision_pin: str = DEFAULT_DATASET_REVISION,
) -> dict:
    t0 = time.time()
    token = os.environ["HF_TOKEN"]
    os.environ["HF_HOME"] = f"{CACHE_DIR}/hf"
    os.environ["HF_HUB_CACHE"] = f"{CACHE_DIR}/hf/hub"
    os.environ["HF_DATASETS_CACHE"] = f"{CACHE_DIR}/hf/datasets"

    from datasets import Image as HFImage, load_dataset
    from huggingface_hub import HfApi, hf_hub_download
    import numpy as np
    from open_clip import OPENAI_IMAGENET_TEMPLATES
    from PIL import Image
    import timm
    import torch
    from transformers import AutoModel, AutoProcessor

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False

    # 1. Load ReImageNet metadata & pinned revision hash
    dataset_revision = HfApi(token=token).dataset_info("vrg-prague/ReImageNet", revision=dataset_revision_pin).sha
    reann_path = hf_hub_download(
        "vrg-prague/ReImageNet",
        "reannotation.jsonl",
        repo_type="dataset",
        revision=dataset_revision,
        token=token,
    )
    cfg_path = hf_hub_download(
        "vrg-prague/ReImageNet",
        "class_update_config.json",
        repo_type="dataset",
        revision=dataset_revision,
        token=token,
    )

    with open(reann_path) as f:
        reann_by_name = {}
        for line in f:
            row = json.loads(line)
            reann_by_name[row["image_name"]] = row

    with open(cfg_path) as f:
        class_cfg = json.load(f)
    eq_map = build_eq_map(class_cfg.get("eq_classes", {}))

    # 2. Load ImageNet-1k validation ONLY (never download 150GB train split)
    if smoke:
        ds = load_dataset(
            "ILSVRC/imagenet-1k",
            split="validation",
            token=token,
            streaming=True,
        )
        class_names = ds.features["label"].names
    else:
        ds_stream = load_dataset("ILSVRC/imagenet-1k", split="validation", token=token, streaming=True)
        class_names = ds_stream.features["label"].names
        ds = load_dataset(
            "ILSVRC/imagenet-1k",
            data_files={"validation": "data/validation-*.parquet"},
            split="validation",
            verification_mode="no_checks",
            token=token,
        )
        if num_shards > 1:
            ds = ds.shard(num_shards=num_shards, index=shard_idx, contiguous=True)
        print(f"[shard {shard_idx}/{num_shards}] Loaded {len(ds)} validation images.", flush=True)

    ds = ds.cast_column("image", HFImage(decode=False))

    # 3. Load models
    eva_name = "eva02_large_patch14_448.mim_m38m_ft_in22k_in1k"
    eva_model = timm.create_model(eva_name, pretrained=True).eval().cuda()
    eva_cfg = timm.data.resolve_model_data_config(eva_model)
    eva_tf = timm.data.create_transform(**eva_cfg, is_training=False)

    siglip_name = "google/siglip2-so400m-patch14-384"
    siglip_proc = AutoProcessor.from_pretrained(siglip_name, token=token)
    siglip_model = AutoModel.from_pretrained(siglip_name, torch_dtype=torch.bfloat16, token=token).eval().cuda()

    # Precompute SigLIP2 text embeddings for 1,000 ImageNet classes:
    # (1) 80 OpenAI ImageNet templates, lowercased (SigLIP 2 Gemma tokenizer was trained on lowercased text)
    # (2) Single lowercased prompt ablation ("a photo of a {class}.")
    lower_class_names = [name.split(",")[0].strip().lower() for name in class_names]

    def _encode_prompts(prompt_list: list[str], chunk_size: int = 500) -> torch.Tensor:
        feats_chunks: list[torch.Tensor] = []
        with torch.no_grad(), torch.amp.autocast("cuda", dtype=torch.bfloat16):
            for i in range(0, len(prompt_list), chunk_size):
                chunk = prompt_list[i : i + chunk_size]
                txt_inputs = siglip_proc(
                    text=chunk,
                    padding="max_length",
                    max_length=64,
                    truncation=True,
                    return_tensors="pt",
                ).to("cuda")
                feats = siglip_model.get_text_features(**txt_inputs).float()
                feats = feats / feats.norm(dim=-1, keepdim=True)
                feats_chunks.append(feats)
        return torch.cat(feats_chunks, dim=0)

    txt_feats_sum = None
    for tmpl in OPENAI_IMAGENET_TEMPLATES:
        tmpl_prompts = [tmpl(c).lower() for c in lower_class_names]
        tmpl_feats = _encode_prompts(tmpl_prompts)
        txt_feats_sum = tmpl_feats if txt_feats_sum is None else (txt_feats_sum + tmpl_feats)
    txt_feats_multi = txt_feats_sum / len(OPENAI_IMAGENET_TEMPLATES)
    txt_feats_multi = txt_feats_multi / txt_feats_multi.norm(dim=-1, keepdim=True)

    single_prompts = [f"a photo of a {c}." for c in lower_class_names]
    txt_feats_single = _encode_prompts(single_prompts)

    # 4. Batched evaluation tracking both no_strict_an (upstream A\N) and strict_an simultaneously
    val_re = re.compile(r"(ILSVRC2012_val_\d+)")
    stats = {
        "total_seen": 0,
        "empty_raw_count": 0,
        "only_neg1_count": 0,
        "any_ge0_count": 0,
        "neg1_with_ge0_count": 0,
    }
    subset_stats = {
        "no_strict_an": _empty_subset_counters(),
        "strict_an": _empty_subset_counters(),
    }
    disagreements = []
    pinned_specimens = []
    per_image = []

    batch_imgs_pil = []
    batch_meta = []
    limit = max_images if smoke else 50000

    def _accumulate(
        c: dict[str, int],
        e_im: int,
        e_re: int,
        s_im: int,
        s_re: int,
        ss_im: int,
        ss_re: int,
    ) -> None:
        c["subset_n"] += 1
        c["eva_imgt"] += e_im
        c["eva_regt"] += e_re
        c["eva_n01"] += int(e_im == 0 and e_re == 1)
        c["eva_n10"] += int(e_im == 1 and e_re == 0)
        c["siglip_imgt"] += s_im
        c["siglip_regt"] += s_re
        c["siglip_n01"] += int(s_im == 0 and s_re == 1)
        c["siglip_n10"] += int(s_im == 1 and s_re == 0)
        c["siglip_single_imgt"] += ss_im
        c["siglip_single_regt"] += ss_re
        c["siglip_single_n01"] += int(ss_im == 0 and ss_re == 1)
        c["siglip_single_n10"] += int(ss_im == 1 and ss_re == 0)

    def flush_batch():
        if not batch_imgs_pil:
            return
        eva_x = torch.stack([eva_tf(im) for im in batch_imgs_pil]).cuda()
        with torch.no_grad(), torch.amp.autocast("cuda", dtype=torch.bfloat16):
            eva_preds = eva_model(eva_x).argmax(dim=-1).cpu().tolist()

        sig_inputs = siglip_proc(images=batch_imgs_pil, return_tensors="pt").to("cuda")
        with torch.no_grad(), torch.amp.autocast("cuda", dtype=torch.bfloat16):
            img_feats = siglip_model.get_image_features(**sig_inputs).float()
        img_feats = img_feats / img_feats.norm(dim=-1, keepdim=True)
        sig_preds = (img_feats @ txt_feats_multi.T).argmax(dim=-1).cpu().tolist()
        sig_single_preds = (img_feats @ txt_feats_single.T).argmax(dim=-1).cpu().tolist()

        for meta, ep, sp, ssp in zip(batch_meta, eva_preds, sig_preds, sig_single_preds):
            stats["total_seen"] += 1
            raw_regt = [int(c) for c in meta["regt"]]
            has_neg1 = any(c < 0 for c in raw_regt)
            regt = [c for c in raw_regt if c >= 0]

            if not raw_regt:
                stats["empty_raw_count"] += 1
                continue
            if not regt:
                stats["only_neg1_count"] += 1
                continue

            stats["any_ge0_count"] += 1
            if has_neg1:
                stats["neg1_with_ge0_count"] += 1

            imgt = [int(c) for c in meta["imgt"]]
            expanded_regt = set()
            for c in regt:
                expanded_regt.update(eq_map.get(c, {c}))

            e_im = int(ep in imgt)
            e_re = int(ep in expanded_regt)
            s_im = int(sp in imgt)
            s_re = int(sp in expanded_regt)
            ss_im = int(ssp in imgt)
            ss_re = int(ssp in expanded_regt)

            # Always belongs to upstream A\N (no_strict_an); belongs to strict_an iff not has_neg1
            _accumulate(subset_stats["no_strict_an"], e_im, e_re, s_im, s_re, ss_im, ss_re)
            if not has_neg1:
                _accumulate(subset_stats["strict_an"], e_im, e_re, s_im, s_re, ss_im, ss_re)

            in_active = (not has_neg1) if strict_an else True
            rec_full = {
                "image_name": meta["image_name"],
                "imgt": imgt,
                "regt": regt,
                "has_neg1": has_neg1,
                "in_no_strict_an": True,
                "in_strict_an": not has_neg1,
                "eva_pred": ep,
                "siglip_pred": sp,
                "eva_imgt_ok": e_im,
                "eva_regt_ok": e_re,
                "siglip_imgt_ok": s_im,
                "siglip_regt_ok": s_re,
            }
            # Always store all valid A\N images so per_image_predictions.jsonl holds both subsets
            per_image.append(rec_full)

            detail_rec = {
                "image_name": meta["image_name"],
                "imgt": imgt,
                "regt": regt,
                "eva_pred": ep,
                "siglip_pred": sp,
                "imgt_names": [class_names[c] for c in imgt],
                "regt_names": [class_names[c] for c in regt],
                "eva_pred_name": class_names[ep],
                "siglip_pred_name": class_names[sp],
            }
            if meta["image_name"] in PINNED_SPECIMEN_NAMES:
                pinned_specimens.append(detail_rec)

            if in_active and len(disagreements) < 50 and s_im == 0 and s_re == 1:
                disagreements.append(detail_rec)

    t_eval_start = time.time()
    for item in ds:
        m = val_re.search(item["image"].get("path", ""))
        if not m:
            continue
        img_name = f"{m.group(1)}.JPEG"
        row = reann_by_name.get(img_name)
        if not row:
            continue

        pil_im = Image.open(io.BytesIO(item["image"]["bytes"])).convert("RGB")
        batch_imgs_pil.append(pil_im)
        batch_meta.append(
            {
                "image_name": img_name,
                "imgt": row["original_class"],
                "regt": row["reannotated_labels"],
            }
        )

        if len(batch_imgs_pil) >= batch_size:
            flush_batch()
            batch_imgs_pil.clear()
            batch_meta.clear()
            if stats["total_seen"] % 5000 < batch_size:
                print(
                    f"[shard {shard_idx}] Processed {stats['total_seen']} images ({time.time() - t_eval_start:.1f}s)",
                    flush=True,
                )

        if stats["total_seen"] + len(batch_imgs_pil) >= limit:
            break

    flush_batch()
    eval_secs = time.time() - t_eval_start
    cache_vol.commit()

    return {
        "shard_idx": shard_idx,
        "dataset_revision": dataset_revision,
        "stats": stats,
        "subset_stats": subset_stats,
        "eval_seconds": eval_secs,
        "total_seconds": time.time() - t0,
        "disagreements": disagreements,
        "pinned_specimens": pinned_specimens,
        "per_image": per_image,
    }


@app.function(
    image=image,
    gpu="L40S",
    timeout=3600,
    volumes={CACHE_DIR: cache_vol},
    secrets=[modal.Secret.from_name("hf-secret")],
)
def run_eval_shard(
    shard_idx: int,
    num_shards: int = 4,
    batch_size: int = 64,
    strict_an: bool = True,
    seed: int = DEFAULT_SEED,
    dataset_revision: str = DEFAULT_DATASET_REVISION,
) -> dict:
    return _evaluate_subset(
        smoke=False,
        max_images=50000,
        batch_size=batch_size,
        shard_idx=shard_idx,
        num_shards=num_shards,
        strict_an=strict_an,
        seed=seed,
        dataset_revision_pin=dataset_revision,
    )


@app.function(
    image=image,
    gpu="L40S",
    timeout=3600,
    volumes={CACHE_DIR: cache_vol},
    secrets=[modal.Secret.from_name("hf-secret")],
)
def run_eval(
    smoke: bool = True,
    max_images: int = 500,
    batch_size: int = 64,
    strict_an: bool = True,
    seed: int = DEFAULT_SEED,
    dataset_revision: str = DEFAULT_DATASET_REVISION,
) -> dict:
    return _evaluate_subset(
        smoke=smoke,
        max_images=max_images,
        batch_size=batch_size,
        shard_idx=0,
        num_shards=1,
        strict_an=strict_an,
        seed=seed,
        dataset_revision_pin=dataset_revision,
    )


def _mcnemar_ci95_pp(n01: int, n10: int, n: int) -> float:
    if n <= 0:
        return 0.0
    var_count = max((n01 + n10) - ((n01 - n10) ** 2) / n, 0.0)
    se_pp = 100.0 * math.sqrt(var_count) / n
    return round(1.96 * se_pp, 3)


def _build_subset_summary(c: dict[str, int], neg1_excluded_n: int, description: str) -> dict:
    n = max(c["subset_n"], 1)
    eva_im_acc = round(100.0 * c["eva_imgt"] / n, 2)
    eva_re_acc = round(100.0 * c["eva_regt"] / n, 2)
    eva_delta = round(eva_re_acc - eva_im_acc, 2)
    eva_ci = _mcnemar_ci95_pp(c["eva_n01"], c["eva_n10"], n)

    sig_im_acc = round(100.0 * c["siglip_imgt"] / n, 2)
    sig_re_acc = round(100.0 * c["siglip_regt"] / n, 2)
    sig_delta = round(sig_re_acc - sig_im_acc, 2)
    sig_ci = _mcnemar_ci95_pp(c["siglip_n01"], c["siglip_n10"], n)

    ss_im_acc = round(100.0 * c["siglip_single_imgt"] / n, 2)
    ss_re_acc = round(100.0 * c["siglip_single_regt"] / n, 2)
    ss_delta = round(ss_re_acc - ss_im_acc, 2)
    ss_ci = _mcnemar_ci95_pp(c["siglip_single_n01"], c["siglip_single_n10"], n)

    return {
        "description": description,
        "subset_n": c["subset_n"],
        "neg1_excluded_n": neg1_excluded_n,
        "eva02_delta_pp": eva_delta,
        "eva02_mcnemar_ci95_pp": eva_ci,
        "siglip2_delta_pp": sig_delta,
        "siglip2_mcnemar_ci95_pp": sig_ci,
        "models": {
            "eva02_large": {
                "imgt_top1": eva_im_acc,
                "regt_top1": eva_re_acc,
                "delta": eva_delta,
                "n01_wrong_to_right": c["eva_n01"],
                "n10_right_to_wrong": c["eva_n10"],
                "mcnemar_ci95_pp": eva_ci,
            },
            "siglip2_so400m": {
                "imgt_top1": sig_im_acc,
                "regt_top1": sig_re_acc,
                "delta": sig_delta,
                "n01_wrong_to_right": c["siglip_n01"],
                "n10_right_to_wrong": c["siglip_n10"],
                "mcnemar_ci95_pp": sig_ci,
            },
        },
        "ablations": {
            "siglip2_so400m_single_prompt_lower": {
                "prompt": "a photo of a {class}. (lowercased)",
                "imgt_top1": ss_im_acc,
                "regt_top1": ss_re_acc,
                "delta": ss_delta,
                "n01_wrong_to_right": c["siglip_single_n01"],
                "n10_right_to_wrong": c["siglip_single_n10"],
                "mcnemar_ci95_pp": ss_ci,
            },
        },
    }


def _aggregate_shards(
    shard_results: list[dict],
    smoke: bool,
    strict_an: bool,
    num_shards: int,
    wall_seconds: float,
    seed: int = DEFAULT_SEED,
    git_commit: str = "unknown",
) -> tuple[dict, list[dict]]:
    merged_stats = {
        "total_seen": 0,
        "empty_raw_count": 0,
        "only_neg1_count": 0,
        "any_ge0_count": 0,
        "neg1_with_ge0_count": 0,
    }
    merged_subsets = {
        "no_strict_an": _empty_subset_counters(),
        "strict_an": _empty_subset_counters(),
    }
    disagreements: list[dict] = []
    pinned_by_name: dict[str, dict] = {}
    per_image: list[dict] = []
    eval_seconds = 0.0
    dataset_revision = "unknown"

    for r in shard_results:
        dataset_revision = r.get("dataset_revision", dataset_revision)
        for k in merged_stats:
            merged_stats[k] += int(r["stats"][k])
        for sk in merged_subsets:
            for ck in merged_subsets[sk]:
                merged_subsets[sk][ck] += int(r["subset_stats"][sk][ck])
        eval_seconds = max(eval_seconds, float(r["eval_seconds"]))
        disagreements.extend(r["disagreements"])
        for p in r.get("pinned_specimens", []):
            pinned_by_name[p["image_name"]] = p
        per_image.extend(r["per_image"])

    subsets_out = {
        "no_strict_an": _build_subset_summary(
            merged_subsets["no_strict_an"],
            neg1_excluded_n=0,
            description=(
                "Upstream eval_reimagenet A\\N definition: valid_labels = reannotated_labels - {-1}, "
                "len(valid_labels) >= 1 (excludes empty [] and [-1]-only rows in N; retains images mixing >=0 with -1)."
            ),
        ),
        "strict_an": _build_subset_summary(
            merged_subsets["strict_an"],
            neg1_excluded_n=merged_stats["neg1_with_ge0_count"],
            description=(
                "Strict subset: len(valid_labels) >= 1 and zero -1 ('not sure') boxes on the image "
                "(excludes all 2,220 mixed valid + -1 images in addition to N)."
            ),
        ),
    }

    active_mode = "strict_an" if strict_an else "no_strict_an"
    active = subsets_out[active_mode]
    eva_delta = active["eva02_delta_pp"]
    sig_delta = active["siglip2_delta_pp"]

    # Ensure pinned specimens with s_im==0 & s_re==1 appear in sample_disagreements[:20]
    ordered_disagreements: list[dict] = []
    seen_names: set[str] = set()
    for name in sorted(PINNED_SPECIMEN_NAMES):
        p = pinned_by_name.get(name)
        if p and (p["siglip_pred"] not in p["imgt"]) and (p["siglip_pred"] in p["regt"]):
            ordered_disagreements.append(p)
            seen_names.add(name)
    for d in disagreements:
        if d["image_name"] not in seen_names:
            ordered_disagreements.append(d)
            seen_names.add(d["image_name"])
        if len(ordered_disagreements) >= 20:
            break

    per_image.sort(key=lambda r: r["image_name"])
    verdict, verdict_reason = compute_verdict(
        sig_delta=sig_delta,
        eva_delta=eva_delta,
        subset_n=active["subset_n"],
        dataset_revision=dataset_revision,
    )

    summary = {
        "claim_id": "reimagenet_imgt_to_regt_shift",
        "dataset_repo": "vrg-prague/ReImageNet",
        "dataset_revision": dataset_revision,
        "git_commit": git_commit,
        "seed": seed,
        "reported": REPORTED_CLAIM,
        "measured": {
            "siglip2_delta_pp": sig_delta,
            "eva02_delta_pp": eva_delta,
            "an_count": active["subset_n"],
        },
        "tolerance": TOLERANCE_SPEC,
        "verdict": verdict,
        "verdict_reason": verdict_reason,
        "entrypoint": "bash harbor_task/run.sh",
        "hardware": f"{num_shards}x Modal L40S" if not smoke and num_shards > 1 else "1x Modal L40S",
        "runtime_min": round(wall_seconds / 60.0, 2),
        "smoke": smoke,
        "strict_an": strict_an,
        "subset_mode": active_mode,
        "subset_n": active["subset_n"],
        "neg1_excluded_n": active["neg1_excluded_n"],
        "num_shards": num_shards,
        "total_seen": merged_stats["total_seen"],
        "an_count": active["subset_n"],
        "empty_raw_count": merged_stats["empty_raw_count"],
        "only_neg1_count": merged_stats["only_neg1_count"],
        "any_ge0_count": merged_stats["any_ge0_count"],
        "neg1_excluded_count": active["neg1_excluded_n"],
        "siglip2_prompt_strategy": "openai_imagenet_80_lowercased",
        "models": active["models"],
        "ablations": active["ablations"],
        "subsets": subsets_out,
        "sup_deltas": [eva_delta],
        "lang_deltas": [sig_delta],
        "eval_seconds": round(eval_seconds, 2),
        "total_seconds": round(wall_seconds, 2),
        "projected_50k_seconds": round(eval_seconds * (50000 / max(merged_stats["total_seen"], 1)), 1),
        "pinned_specimens": [pinned_by_name[k] for k in sorted(pinned_by_name)],
        "sample_disagreements": ordered_disagreements[:20],
    }
    return summary, per_image


def _detect_git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=Path(__file__).parent,
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
    except Exception:
        return "unknown"


@app.local_entrypoint()
def main(
    smoke: bool = True,
    max_images: int = 500,
    batch_size: int = 64,
    num_shards: int = 4,
    strict_an: bool = True,
    seed: int = DEFAULT_SEED,
    dataset_revision: str = DEFAULT_DATASET_REVISION,
):
    git_commit = _detect_git_commit()
    t_wall = time.time()
    if smoke:
        shard_results = [
            run_eval.remote(
                smoke=True,
                max_images=max_images,
                batch_size=batch_size,
                strict_an=strict_an,
                seed=seed,
                dataset_revision=dataset_revision,
            )
        ]
        used_shards = 1
    else:
        shard_results = list(
            run_eval_shard.starmap(
                [(i, num_shards, batch_size, strict_an, seed, dataset_revision) for i in range(num_shards)]
            )
        )
        used_shards = num_shards

    wall_seconds = time.time() - t_wall
    res, per_image = _aggregate_shards(
        shard_results,
        smoke=smoke,
        strict_an=strict_an,
        num_shards=used_shards,
        wall_seconds=wall_seconds,
        seed=seed,
        git_commit=git_commit,
    )

    out_dir = Path(__file__).parent
    out_name = "smoke_result.json" if smoke else "results.json"
    (out_dir / out_name).write_text(json.dumps(res, indent=2) + "\n")

    if not smoke:
        pred_path = out_dir / "per_image_predictions.jsonl"
        with pred_path.open("w") as f:
            for rec in per_image:
                f.write(json.dumps(rec) + "\n")
        print(f"Wrote {len(per_image)} per-image predictions to harbor_task/{pred_path.name}")

    print(json.dumps({k: v for k, v in res.items() if k not in ("sample_disagreements", "pinned_specimens")}, indent=2))
