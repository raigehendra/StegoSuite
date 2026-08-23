"""
Run this from inside the backend/ folder:
    python check_history.py

Prints every history entry saved for the given user_id, exactly as
stored in MongoDB, so we can see if log_history() is actually writing
anything or not.
"""
from configuration import history_collection

USER_ID = "6a661f777aa72a497ebc9c9a"  # from the backend log you shared

entries = list(history_collection.find({"user_id": USER_ID}))

print(f"Total history entries in DB (any user): {history_collection.count_documents({})}")
print(f"Entries for user_id={USER_ID!r}: {len(entries)}\n")

for e in entries:
    print(f"  operation  = {e.get('operation')}")
    print(f"  media_type = {e.get('media_type')}")
    print(f"  status     = {e.get('status')}")
    print(f"  filename   = {e.get('filename')}")
    print(f"  timestamp  = {e.get('timestamp')}")
    print("-" * 40)

print("\nALL entries in the DB regardless of user_id, newest first:\n")
for e in history_collection.find().sort("timestamp", -1):
    print(f"  user_id={e.get('user_id')!r}  operation={e.get('operation')}  "
          f"media_type={e.get('media_type')}  status={e.get('status')}  "
          f"filename={e.get('filename')}  time={e.get('timestamp')}")