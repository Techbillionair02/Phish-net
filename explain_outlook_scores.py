from phishnet.extractor import load_eml, extract_features
from phishnet.rules import score_features
from glob import glob

paths = sorted(glob(r'.\emails\outlook_export\*.eml'))[:5]
for p in paths:
    feats = extract_features(load_eml(p))
    res = score_features(feats)
    print(p)
    print("  label:", res["label"], "score:", res["score"])
    for r in res["reasons"]:
        print("   -", r)
