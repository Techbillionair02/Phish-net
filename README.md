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
=======
# Phish-net — AI-Assisted Phishing Detection (DeVry Capstone)

**Course:** DeVry — TECH 460 Capstone  
**Author:** Gary Griffith  

Phish-net is a lightweight, **rule-based phishing detection and analysis tool** built in Python.  
It scans Outlook-exported emails for suspicious indicators using header and content heuristics.  
This project demonstrates real-world cybersecurity automation and analysis methods suitable for a DeVry capstone showcase.

---

## 🔍 What This Repo Contains
- Tools to **export Outlook messages** to `.eml`-like files  
- A **rules-based phishing detector** using email header heuristics  
- Scripts to **evaluate sample emails and explain detection scores**  
- A **CLI tool** for scanning and labeling messages  
- Extensible foundation for adding **machine learning (ML) detection**

---

## ⚙️ Features
- Parse `.eml` files (raw emails) and extract header features  
- Apply rules to score and label messages as **SAFE / SUSPICIOUS / PHISHING**  
- Evaluate accuracy with a labeled dataset (`emails/labels.json`)  
- Command-line interface for scanning, explaining, and evaluating results  
- Ready for ML extension via `classify.py` (scikit-learn compatible)

---

## 🚀 Quickstart

### 1. Create and activate a Python virtual environment
```bash
py -3.12 -m venv .venv
. .\.venv\Scripts\Activate.ps1
(Normalize line endings and finalize PhishNet setup)
