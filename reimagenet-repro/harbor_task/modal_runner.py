"""Modal runner for ReImageNet (arXiv:2608.13783) evaluation.

Evaluates supervised (EVA-02-Large) vs language-supervised (SigLIP 2 zero-shot)
on ImageNet-1k validation under ImGT vs ReGT (+ eq_classes).
"""

from __future__ import annotations

import io
import json
import os
import re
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
    )
)

cache_vol = modal.Volume.from_name("reimagenet-cache", create_if_missing=True)
CACHE_DIR = "/cache"


def build_eq_map(eq_classes: dict[str, list[int]]) -> dict[int, set[int]]:
    eq_map: dict[int, set[int]] = {}
    for _, ids in eq_classes.items():
        id_set = set(int(x) for x in ids)
        for cid in id_set:
            eq_map.setdefault(cid, set()).update(id_set)
    return eq_map


@app.function(
    image=image,
    gpu="L40S",
    timeout=3600,
    volumes={CACHE_DIR: cache_vol},
    secrets=[modal.Secret.from_name("hf-secret")],
)
def run_eval(smoke: bool = True, max_images: int = 500, batch_size: int = 64) -> dict:
    t0 = time.time()
    token = os.environ["HF_TOKEN"]
    os.environ["HF_HOME"] = f"{CACHE_DIR}/hf"
    os.environ["HF_HUB_CACHE"] = f"{CACHE_DIR}/hf/hub"
    os.environ["HF_DATASETS_CACHE"] = f"{CACHE_DIR}/hf/datasets"

    from datasets import Image as HFImage, load_dataset
    from huggingface_hub import hf_hub_download
    from PIL import Image
    import timm
    import torch
    from transformers import AutoModel, AutoProcessor

    # 1. Load ReImageNet metadata
    reann_path = hf_hub_download("vrg-prague/ReImageNet", "reannotation.jsonl", repo_type="dataset", token=token)
    cfg_path = hf_hub_download("vrg-prague/ReImageNet", "class_update_config.json", repo_type="dataset", token=token)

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
        print("Downloading/loading ImageNet-1k validation parquet shards only...", flush=True)
        ds_stream = load_dataset("ILSVRC/imagenet-1k", split="validation", token=token, streaming=True)
        class_names = ds_stream.features["label"].names
        ds = load_dataset(
            "ILSVRC/imagenet-1k",
            data_files={"validation": "data/validation-*.parquet"},
            split="validation",
            verification_mode="no_checks",
            token=token,
        )
        print(f"Loaded {len(ds)} validation images.", flush=True)

    ds = ds.cast_column("image", HFImage(decode=False))

    # 3. Load models
    eva_name = "eva02_large_patch14_448.mim_m38m_ft_in22k_in1k"
    eva_model = timm.create_model(eva_name, pretrained=True).eval().cuda()
    eva_cfg = timm.data.resolve_model_data_config(eva_model)
    eva_tf = timm.data.create_transform(**eva_cfg, is_training=False)

    siglip_name = "google/siglip2-so400m-patch14-384"
    siglip_proc = AutoProcessor.from_pretrained(siglip_name, token=token)
    siglip_model = AutoModel.from_pretrained(siglip_name, torch_dtype=torch.bfloat16, token=token).eval().cuda()

    # Precompute SigLIP2 text embeddings for 1,000 ImageNet classes
    prompts = [f"a photo of a {name.split(',')[0].strip()}." for name in class_names]
    with torch.no_grad():
        txt_inputs = siglip_proc(text=prompts, padding="max_length", max_length=64, return_tensors="pt").to("cuda")
        txt_feats = siglip_model.get_text_features(**txt_inputs)
        txt_feats = txt_feats / txt_feats.norm(dim=-1, keepdim=True)

    # 4. Batched evaluation
    val_re = re.compile(r"(ILSVRC2012_val_\d+)")
    stats = {
        "total_seen": 0,
        "an_count": 0,
        "eva_imgt": 0,
        "eva_regt": 0,
        "siglip_imgt": 0,
        "siglip_regt": 0,
    }
    disagreements = []

    batch_imgs_pil = []
    batch_meta = []
    limit = max_images if smoke else 50000

    def flush_batch():
        if not batch_imgs_pil:
            return
        # EVA-02
        eva_x = torch.stack([eva_tf(im) for im in batch_imgs_pil]).cuda()
        with torch.no_grad(), torch.amp.autocast("cuda", dtype=torch.bfloat16):
            eva_preds = eva_model(eva_x).argmax(dim=-1).cpu().tolist()

        # SigLIP 2
        sig_inputs = siglip_proc(images=batch_imgs_pil, return_tensors="pt").to("cuda")
        with torch.no_grad(), torch.amp.autocast("cuda", dtype=torch.bfloat16):
            img_feats = siglip_model.get_image_features(**sig_inputs)
            img_feats = img_feats / img_feats.norm(dim=-1, keepdim=True)
            sig_preds = (img_feats @ txt_feats.T).argmax(dim=-1).cpu().tolist()

        for meta, ep, sp in zip(batch_meta, eva_preds, sig_preds):
            stats["total_seen"] += 1
            regt = [int(c) for c in meta["regt"] if int(c) >= 0]
            if not regt:
                continue
            stats["an_count"] += 1
            imgt = meta["imgt"]
            expanded_regt = set()
            for c in regt:
                expanded_regt.update(eq_map.get(c, {c}))

            e_im = int(ep in imgt)
            e_re = int(ep in expanded_regt)
            s_im = int(sp in imgt)
            s_re = int(sp in expanded_regt)

            stats["eva_imgt"] += e_im
            stats["eva_regt"] += e_re
            stats["siglip_imgt"] += s_im
            stats["siglip_regt"] += s_re

            if len(disagreements) < 100 and s_im == 0 and s_re == 1:
                disagreements.append(
                    {
                        "image_name": meta["image_name"],
                        "imgt": imgt,
                        "regt": regt,
                        "eva_pred": ep,
                        "siglip_pred": sp,
                        "imgt_names": [class_names[c] for c in imgt],
                        "regt_names": [class_names[c] for c in regt],
                        "siglip_pred_name": class_names[sp],
                    }
                )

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
                    f"Processed {stats['total_seen']} images ({time.time() - t_eval_start:.1f}s)",
                    flush=True,
                )

        if stats["total_seen"] + len(batch_imgs_pil) >= limit:
            break

    flush_batch()
    eval_secs = time.time() - t_eval_start
    cache_vol.commit()

    n = max(stats["an_count"], 1)
    eva_im_acc = round(100.0 * stats["eva_imgt"] / n, 2)
    eva_re_acc = round(100.0 * stats["eva_regt"] / n, 2)
    sig_im_acc = round(100.0 * stats["siglip_imgt"] / n, 2)
    sig_re_acc = round(100.0 * stats["siglip_regt"] / n, 2)

    return {
        "smoke": smoke,
        "total_seen": stats["total_seen"],
        "an_count": stats["an_count"],
        "models": {
            "eva02_large": {
                "imgt_top1": eva_im_acc,
                "regt_top1": eva_re_acc,
                "delta": round(eva_re_acc - eva_im_acc, 2),
            },
            "siglip2_so400m": {
                "imgt_top1": sig_im_acc,
                "regt_top1": sig_re_acc,
                "delta": round(sig_re_acc - sig_im_acc, 2),
            },
        },
        "sup_deltas": [round(eva_re_acc - eva_im_acc, 2)],
        "lang_deltas": [round(sig_re_acc - sig_im_acc, 2)],
        "eval_seconds": round(eval_secs, 2),
        "total_seconds": round(time.time() - t0, 2),
        "projected_50k_seconds": round(eval_secs * (50000 / max(stats["total_seen"], 1)), 1),
        "sample_disagreements": disagreements[:20],
    }


@app.local_entrypoint()
def main(smoke: bool = True, max_images: int = 500, batch_size: int = 64):
    res = run_eval.remote(smoke=smoke, max_images=max_images, batch_size=batch_size)
    out_name = "smoke_result.json" if smoke else "results.json"
    out_path = Path(__file__).parent / out_name
    out_path.write_text(json.dumps(res, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k != "sample_disagreements"}, indent=2))
