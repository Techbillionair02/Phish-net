# outlook_export_folder.py
import os
from win32com.client import Dispatch
from phishnet.extractor import load_eml, extract_features
from phishnet.rules import score_features

STORE_INDEX = 1
FOLDER_NAME = "Inbox"
MAX_ITEMS = 10

OUT_DIR = r".\emails\outlook_export"
os.makedirs(OUT_DIR, exist_ok=True)

ns = Dispatch("Outlook.Application").GetNamespace("MAPI")
store = ns.Stores.Item(STORE_INDEX)
root = store.GetRootFolder()

folder = root
for part in FOLDER_NAME.split("\\"):
    folder = folder.Folders[part]

items = folder.Items
items.Sort("ReceivedTime", True)

processed = 0
for itm in list(items):
    if processed >= MAX_ITEMS:
        break
    # only MailItem (43)
    if getattr(itm, "Class", None) != 43:
        continue

    subject = (itm.Subject or "no-subject").replace("\r", " ").replace("\n", " ")
    from_addr = getattr(itm, "SenderEmailAddress", "") or ""
    to_addr = getattr(itm, "To", "") or ""
    sent_on = str(getattr(itm, "SentOn", "")) or ""
    body = itm.Body or ""

    try:
        hdr_prop = "http://schemas.microsoft.com/mapi/proptag/0x007D001E"
        headers = itm.PropertyAccessor.GetProperty(hdr_prop) or ""
    except Exception:
        headers = ""

    # Build a minimally well-formed RFC-822-ish text so parsers handle it
    lines = [
        f"From: {itm.SenderName} <{from_addr}>",
        f"To: {to_addr}",
        f"Date: {sent_on}",
        f"Subject: {subject}",
        "MIME-Version: 1.0",
        "Content-Type: text/plain; charset=utf-8",
    ]
    if headers:
        lines.append(headers.strip())
    lines.append("")  # blank line between headers and body
    lines.append(body or "")

    eml_text = "\r\n".join(lines)

    fname = f"outlook_{processed}.eml"
    path = os.path.join(OUT_DIR, fname)
    with open(path, "w", encoding="utf-8", errors="replace") as f:
        f.write(eml_text)

    # Robust loading / scoring: skip if something still can't be parsed into features
    msg = load_eml(path)
    if msg is None:
        print(f"{fname}  SKIPPED (unparseable EML)")
        continue

    feats = extract_features(msg)
    if not feats:
        print(f"{fname}  SKIPPED (no features)")
        continue

    try:
        res = score_features(feats)
        print(f"{fname}  {res['label']}  score {res['score']}")
    except Exception as e:
        print(f"{fname}  ERROR scoring: {e}")
    processed += 1

print(f"Exported {processed} messages to {OUT_DIR}")
