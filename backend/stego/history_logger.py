from datetime import datetime, timezone
from configuration import history_collection


def log_history(user_id: str, filename: str, operation: str, media_type: str,
                 status: str, size: int = 0, detail: str = ""):
    """Record one hide/extract attempt so it shows up in the dashboard history.

    operation:   "hide" | "extract"
    media_type:  "image" | "audio"
    status:      "success" | "failed"

    IMPORTANT: this must never break the actual encode/decode response.
    If the DB write fails for any reason (network hiccup, bad connection,
    etc.) we just log it to the console and move on - the user still gets
    their decoded message / stego file either way.
    """
    try:
        history_collection.insert_one({
            "user_id": user_id,
            "filename": filename,
            "operation": operation,
            "media_type": media_type,
            "status": status,
            "detail": detail,
            "size": size,
            "timestamp": datetime.now(timezone.utc),
        })
    except Exception as e:
        print(f"[history_logger] failed to save history entry: {e}")