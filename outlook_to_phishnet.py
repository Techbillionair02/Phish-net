# outlook_to_phishnet.py
import os
from win32com.client import Dispatch
from phishnet.extractor import load_eml, extract_features
from phishnet.rules import score_features

# Where to store exports
OUT_DIR = r".\emails\outlook_export"
os.makedirs(OUT_DIR, exist_ok=True)

# Open Outlook MAPI
outlook = Dispatch("Outlook.Application").GetNamespace("MAPI")
inbox = outlook.GetDefaultFolder(6)  # 6 = olFolderInbox
items = inbox.Items
items.Sort("ReceivedTime", True)  # newest first

# Change this to scan more/less
MAX_ITEMS = 25

PR_TRANSPORT_MESSAGE_HEADERS = "http://schemas.microsoft.com/mapi/proptag/0x007D001E"

processed = 0
for item in items:
    if processed >= MAX_ITEMS:
        break
    try:
        # Only process MailItem
        if item.Class != 43:  # 43 = olMail
            continue

        subject = (item.Subject or "no-subject").replace("\r", " ").replace("\n", " ")
        try:
            headers = item.PropertyAccessor.GetProperty(PR_TRANSPORT_MESSAGE_HEADERS)
        except Exception:
            headers = ""

        from_addr = getattr(item, "SenderEmailAddress", "") or ""
        to_addr = getattr(item, "To", "") or ""
        sent_on = str(getattr(item, "SentOn", "")) or ""
        body = item.Body or ""

        # Build simple EML text
        eml_lines = [
            f"From: {item.SenderName} <{from_addr}>",
            f"To: {to_addr}",
            f"Date: {sent_on}",
            f"Subject: {subject}",
        ]
        if headers:
            # Ensure headers are on their own lines
            eml_lines.append(headers.strip())
        eml_lines.append("")  # blank line before body (RFC822 separation)
        eml_lines.append(body)

        eml_text = "\r\n".join(eml_lines)
        fname = f"outlook_{processed}.eml"
        path = os.path.join(OUT_DIR, fname)
        with open(path, "w", encoding="utf-8", errors="replace") as f:
            f.write(eml_text)

        # Score with Phish Net
        msg = load_eml(path)
        feats = extract_features(msg)
        res = score_features(feats)
        print(f"{fname}: {res['label']} (score {res['score']}) — reasons: {res['reasons']}")
        processed += 1

    except Exception as e:
        print("Skipping message; error:", e)

print(f"Done. Exported and scanned {processed} messages -> {OUT_DIR}")
