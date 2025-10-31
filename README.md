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

