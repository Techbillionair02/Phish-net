# fix_outlook_json.py
# Usage: python fix_outlook_json.py [input.json] [output.json]
# Example: python fix_outlook_json.py outlook_results.json outlook_results_fixed.json

import sys, re, json, pathlib

IN = sys.argv[1] if len(sys.argv) > 1 else "outlook_results.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "outlook_results_fixed.json"

txt = pathlib.Path(IN).read_text(encoding="utf-8", errors="replace")

# Normalize whitespace broadly (keep it simple)
txt = txt.replace("\r\n", "\n")

# We'll fix quoted strings: collapse single-letter spaced sequences,
# remove spaces around punctuation inside quotes, then strip leading/trailing spaces
def fix_quoted(match):
    inner = match.group(1)
    # Collapse repeated single-letter spacing: 'A B C' -> 'ABC'
    # Repeatedly remove patterns of letter + single-space + letter
    s = inner
    prev = None
    # limit iterations to avoid infinite loops
    for _ in range(10):
        new = re.sub(r'([A-Za-z0-9])\s(?=[A-Za-z0-9])', r'\1', s)
        if new == s:
            break
        s = new
    # Remove spaces around certain punctuation inside quotes: _ . - @ / :
    s = re.sub(r'\s*([_\.\-@/:])\s*', r'\1', s)
    # Collapse multiple spaces (word boundaries) to single space
    s = re.sub(r'\s{2,}', ' ', s)
    s = s.strip()
    # Return as a normal JSON string (escape any embedded quotes)
    s = s.replace('"', '\\"')
    return '"' + s + '"'

# Apply fix to every quoted string
fixed = re.sub(r'"([^"]*)"', fix_quoted, txt)

# Some exports omit surrounding array brackets. Try to parse exactly;
# if that fails and the text looks like many top-level dicts separated by commas,
# try wrapping with brackets.
def try_parse(s):
    try:
        return json.loads(s)
    except Exception as e:
        # try to wrap with [ ... ] if it looks like multiple objects
        s2 = s.strip()
        if s2.startswith('{') and s2.endswith('}'):
            # maybe it's a single object but with trailing commas or so
            try:
                return json.loads(s2)
            except Exception:
                pass
        # if there are multiple top-level objects separated by commas, add brackets
        try:
            return json.loads('[' + s + ']')
        except Exception:
            raise

try:
    data = try_parse(fixed)
except Exception as e:
    print("ERROR: could not parse JSON after cleaning. Showing small preview to help:")
    print()
    print(fixed[:2000])
    print()
    print("Please paste the first ~1200 characters of your original file if you want me to adapt.")
    sys.exit(1)

# If top-level is a dict, convert to list for uniform handling
if isinstance(data, dict):
    data = [data]

# Basic normalization on each entry
for obj in data:
    # normalize key names (strip spaces)
    for k in list(obj.keys()):
        if k != k.strip():
            obj[k.strip()] = obj.pop(k)
# Pretty write
pathlib.Path(OUT).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

# Print short summary
labels = {}
scores = []
for obj in data:
    label = obj.get("label") or obj.get("Label") or obj.get("l a b e l")
    # handle spaced-letter keys if still present
    if isinstance(label, str):
        label = label.strip()
    score = obj.get("score") or obj.get("s c o r e")
    try:
        scoref = float(score) if score is not None else None
    except Exception:
        scoref = None
    if label:
        labels[label] = labels.get(label, 0) + 1
    if scoref is not None:
        scores.append(scoref)

print(f"Wrote cleaned JSON to: {OUT}")
print("Summary:")
for k, v in labels.items():
    print(f"  {k}: {v} message(s)")
if scores:
    print(f"  Average score: {sum(scores)/len(scores):.2f}  (n={len(scores)})")
else:
    print("  No numeric scores found.")
