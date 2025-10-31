# outlook_diag.py
from win32com.client import Dispatch

ns = Dispatch("Outlook.Application").GetNamespace("MAPI")

stores = [ns.Stores.Item(i) for i in range(1, ns.Stores.Count + 1)]
print(f"Found {len(stores)} mailbox/data store(s)")

for idx, store in enumerate(stores, start=1):
    root = store.GetRootFolder()
    print(f"\nSTORE {idx}: {root.Name}")
    try:
        inbox = root.Folders['Inbox']
        print("  Inbox items:", inbox.Items.Count)
        items = inbox.Items
        items.Sort("ReceivedTime", True)
        shown = 0
        for itm in list(items):
            if getattr(itm, "Class", None) == 43:  # MailItem
                print("   Subject:", getattr(itm, "Subject", "<no subject>"))
                shown += 1
                if shown >= 10:
                    break
    except Exception as e:
        print("  Could not access Inbox:", e)
