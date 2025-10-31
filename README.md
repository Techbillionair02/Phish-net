<<<<<<< HEAD
# Phish-net Starter

**Course:** DeVry — TECH 460 Capstone  
**Project:** Phish-net — a lightweight email phishing scanner & Outlook export helper

## What this repo contains
- tools to export Outlook messages to `.eml`-like files
- a simple rules-based phish detector (example heuristics)
- scripts to evaluate sample emails and explain scores

## Author
Gary Griffith (DeVry)

## Usage (local)
1. Create and activate a Python venv: `py -3.12 -m venv .venv && . .\.venv\Scripts\Activate.ps1`
2. Install requirements: `pip install -r requirements.txt`
3. Export Outlook messages: `python outlook_export_folder.py`
4. Scan messages: `python -m phishnet.cli --input ./emails/outlook_export`

> NOTE: `.venv/` and `emails/` are ignored by `.gitignore` to avoid uploading private data.

=======

# Phish Net — AI‑Assisted Phishing Detection Using Email Headers (Starter Kit)

This is a lightweight, **capstone‑ready** starter project that detects phishing indicators
using **rule‑based scoring** on email headers and (optionally) message text. It includes
a CLI, evaluation script, and a small synthetic dataset so you can demo right away.

## Features
- Parse `.eml` files (raw emails) and extract header features
- Rule‑based score -> label: SAFE / SUSPICIOUS / PHISHING
- Simple CLI: `python -m phishnet.cli --input emails/`
- Evaluation script to compute accuracy vs. labels in `labels.json`
- Extensible: add ML via `classify.py` (scikit‑learn pipeline placeholder)

## Quickstart
```bash
# 1) (Optional) Create a virtual environment
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 2) Install deps
pip install -r requirements.txt

# 3) Run the rule‑based detector on sample emails
python -m phishnet.cli --input emails

# 4) Evaluate against provided labels
python -m phishnet.evaluate --input emails --labels emails/labels.json
```

## Project Layout
```
phish-net-starter/
  README.md
  requirements.txt
  emails/
    sample_legit1.eml
    sample_phish1.eml
    sample_suspicious1.eml
    labels.json
  phishnet/
    __init__.py
    extractor.py
    rules.py
    classify.py
    evaluate.py
    cli.py
```

## Add Your Real Dataset
- Place `.eml` files in `emails/` (or any folder) and run the CLI with `--input <folder>`.
- Public corpora you can later fetch: **Nazario Phishing Corpus**, **SpamAssassin**.
- Be sure to **remove PII** before sharing any real messages.

## Notes for Capstone
- Keep a changelog of detection rules you add and why (cite sources like NIST/OWASP) 
- Track false positives/negatives; propose improvements (SPF/DKIM parsing, URL intelligence)
- (Optional) Implement the ML baseline in `classify.py` and compare to rules
```
>>>>>>> d1395e8 (Initial commit - PhishNet Starter Project)
