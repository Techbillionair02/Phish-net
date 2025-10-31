# Phish-net Starter

**Course:** DeVry — TECH 460 Capstone  
**Project:** Phish-net — AI-Assisted Email Phishing Detection & Outlook Export Helper  

---

## Overview
Phish-net is a lightweight, capstone-ready starter project that detects phishing indicators using rule-based scoring on email headers and message text. It includes a command-line interface (CLI), evaluation scripts, and sample datasets for quick demonstration.

---

## Features
- Export Outlook messages to `.eml`-style files
- Parse `.eml` emails and extract header features
- Apply rule-based scoring → classify as **SAFE**, **SUSPICIOUS**, or **PHISHING**
- Evaluate accuracy using sample `labels.json`
- Extensible with machine learning (via `classify.py` placeholder)

---

## Quickstart

### 1) Create a virtual environment
```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows PowerShell: .\.venv\Scripts\Activate.ps1
