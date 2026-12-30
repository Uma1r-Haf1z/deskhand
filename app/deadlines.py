"""Works out when each request should be solved, from its priority."""
from datetime import datetime, timedelta, timezone

DUE_SOON_SHARE = 0.25


def deadline(ticket, hours, at=None):
    """Hours run around the clock. A solved request is judged by when it was solved."""
    at = at or datetime.now(timezone.utc)
    created = datetime.fromisoformat(ticket["created_at"])
    allowed = timedelta(hours=hours[ticket["priority"]])
    due = created + allowed
    if ticket["status"] == "resolved":
        state = "met" if datetime.fromisoformat(ticket["updated_at"]) <= due else "missed"
    elif at > due:
        state = "overdue"
    elif due - at <= allowed * DUE_SOON_SHARE:
        state = "due_soon"
    else:
        state = "on_track"
    return {"due_at": due.isoformat(), "deadline": state}
