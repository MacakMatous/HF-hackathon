#!/usr/bin/env python3
"""Score ImageNet predictions against ReImageNet annotations.

This is the lightweight evaluator expected by the Harbor environment. The
full end-to-end Modal reproduction remains in ``modal_runner.py``.

Predictions may be a JSON object mapping image paths to either a single class
index or a ranked list of class indices. Annotations must be JSONL records
with ``file_path`` and ``reannotated_labels`` fields.
"""

import argparse
import json
from pathlib import Path


def load_predictions(path):
    data = json.loads(Path(path).read_text())
    if not isinstance(data, dict):
        raise ValueError("predictions must be a JSON object keyed by image path")
    return data


def load_equivalences(path):
    if not path:
        return {}
    data = json.loads(Path(path).read_text())
    pairs = data.get("eq_classes", data) if isinstance(data, dict) else data
    if isinstance(pairs, dict):
        pairs = list(pairs.values())
    canon = {}
    for pair in pairs:
        if isinstance(pair, list) and len(pair) >= 2:
            representative = min(int(value) for value in pair)
            for value in pair:
                canon[int(value)] = representative
    return canon


def score(predictions, annotations, equivalences, top_k):
    canon = lambda label: equivalences.get(int(label), int(label))
    scored = 0
    correct = 0
    excluded = 0
    missing = 0

    with Path(annotations).open() as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            key = record["file_path"]
            if key not in predictions:
                missing += 1
                continue
            labels = [int(label) for label in record.get("reannotated_labels", [])]
            labels = [label for label in labels if label >= 0]
            if not labels:
                excluded += 1
                continue
            prediction = predictions[key]
            if isinstance(prediction, list):
                prediction = prediction[:top_k]
            else:
                prediction = [prediction]
            predicted = {canon(label) for label in prediction}
            expected = {canon(label) for label in labels}
            scored += 1
            correct += bool(predicted & expected)

    accuracy = 100.0 * correct / scored if scored else 0.0
    return {
        "scored": scored,
        "correct": correct,
        "excluded_empty": excluded,
        "missing_predictions": missing,
        "top_k": top_k,
        "accuracy_pct": round(accuracy, 4),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Score predictions against ReImageNet annotations."
    )
    parser.add_argument("--predictions", help="JSON file of per-image predictions")
    parser.add_argument("--annotations", help="ReImageNet annotation JSONL file")
    parser.add_argument("--equivalent-classes", help="optional equivalent-class JSON")
    parser.add_argument("--top-k", type=int, default=1, help="number of predictions to accept")
    args = parser.parse_args()

    if not args.predictions or not args.annotations:
        parser.print_help()
        return 0

    predictions = load_predictions(args.predictions)
    equivalences = load_equivalences(args.equivalent_classes)
    result = score(predictions, args.annotations, equivalences, args.top_k)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
