
import argparse, os, json
from .extractor import load_eml, extract_features
from .rules import score_features

def run(input_dir: str):
    rows = []
    for fname in sorted(os.listdir(input_dir)):
        if not fname.lower().endswith(".eml"):
            continue
        path = os.path.join(input_dir, fname)
        try:
            msg = load_eml(path)
            feats = extract_features(msg)
            scored = score_features(feats)
            rows.append({
                "file": fname,
                "label": scored["label"],
                "score": scored["score"],
                "reasons": scored["reasons"]
            })
        except Exception as e:
            rows.append({"file": fname, "error": str(e)})
    print(json.dumps(rows, indent=2))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Folder with .eml files")
    args = ap.parse_args()
    run(args.input)

if __name__ == "__main__":
    main()
