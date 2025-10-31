
import json, argparse, os
from .extractor import load_eml, extract_features
from .rules import score_features

def evaluate(input_dir: str, labels_path: str):
    with open(labels_path, "r") as f:
        labels = json.load(f)  # {"filename": "SAFE|SUSPICIOUS|PHISHING"}

    y_true, y_pred = [], []
    results = []
    for fname in os.listdir(input_dir):
        if not fname.lower().endswith(".eml"):
            continue
        msg = load_eml(os.path.join(input_dir, fname))
        feats = extract_features(msg)
        scored = score_features(feats)
        pred = scored["label"]
        truth = labels.get(fname)
        if truth:
            y_true.append(truth)
            y_pred.append(pred)
        results.append({"file": fname, "pred": pred, "score": scored["score"]})

    # Simple metrics
    from collections import Counter
    correct = sum(1 for t,p in zip(y_true, y_pred) if t==p)
    total = len(y_true) if y_true else 0
    acc = (correct/total)*100 if total else 0.0

    by_class = {}
    classes = set(y_true) | set(y_pred)
    for c in classes:
        tp = sum(1 for t,p in zip(y_true, y_pred) if t==c and p==c)
        fp = sum(1 for t,p in zip(y_true, y_pred) if t!=c and p==c)
        fn = sum(1 for t,p in zip(y_true, y_pred) if t==c and p!=c)
        prec = tp/(tp+fp) if (tp+fp)>0 else 0.0
        rec  = tp/(tp+fn) if (tp+fn)>0 else 0.0
        by_class[c] = {"precision": round(prec,3), "recall": round(rec,3)}

    return {"accuracy": round(acc,2), "by_class": by_class, "results": results}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Folder with .eml files")
    ap.add_argument("--labels", required=True, help="Path to labels.json")
    args = ap.parse_args()
    metrics = evaluate(args.input, args.labels)
    print(json.dumps(metrics, indent=2))

if __name__ == "__main__":
    main()
