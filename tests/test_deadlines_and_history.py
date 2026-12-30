from datetime import datetime, timedelta, timezone

import pytest

from app.config import Settings
from app.deadlines import deadline
from app.history import past_fixes
from tests.test_service import client, save  # noqa: F401

START = datetime(2026, 12, 1, 9, tzinfo=timezone.utc)
HOURS = {"urgent": 4, "high": 24, "normal": 72}


def request(**changes):
    return {"created_at": START.isoformat(), "updated_at": START.isoformat(), "priority": "urgent", "status": "needs_review", **changes}


@pytest.mark.parametrize("hours,state", [(0, "on_track"), (2.9, "on_track"), (3, "due_soon"), (4, "due_soon"), (4.01, "overdue")])
def test_deadline_follows_the_clock(hours, state):
    result = deadline(request(), HOURS, START + timedelta(hours=hours))
    assert result == {"due_at": (START + timedelta(hours=4)).isoformat(), "deadline": state}


def test_solved_requests_are_judged_by_when_they_were_solved():
    late = START + timedelta(days=30)
    solved = lambda hours: request(status="resolved", updated_at=(START + timedelta(hours=hours)).isoformat())  # noqa: E731
    assert deadline(solved(3), HOURS, late)["deadline"] == "met"
    assert deadline(solved(5), HOURS, late)["deadline"] == "missed"


def test_deadline_hours_come_from_settings():
    assert Settings(urgent_hours=1, _env_file=None).deadline_hours == {"urgent": 1, "high": 24, "normal": 72}
    with pytest.raises(ValueError):
        Settings(high_hours=0, _env_file=None)


def solve(client, note, **ticket):  # noqa: F811
    created = save(client, **ticket)
    client.post(f"/api/tickets/{created['id']}/approve", json={"version": 1, "response": created["response"]}).raise_for_status()
    done = client.post(f"/api/tickets/{created['id']}/resolve", json={"version": 2, "note": note})
    assert done.status_code == 200, done.text
    return done.json()


def test_past_fixes_show_similar_solved_requests_only(client):  # noqa: F811
    fixed = solve(client, "Reinstalled the VPN client", request_id="req-solved-1", text="VPN disconnects every few minutes at home")
    solve(client, "Replaced the toner", request_id="req-solved-2", text="Printer leaves grey streaks on paper", category="device")
    save(client, request_id="req-open-001", text="VPN disconnects during calls")
    current = save(client, request_id="req-open-002", text="My VPN disconnects repeatedly")
    detail = client.get(f"/api/tickets/{current['id']}").json()
    assert [(f["id"], f["fix"]) for f in detail["past_fixes"]] == [(fixed["id"], "Reinstalled the VPN client")]
    assert detail["deadline"] == "on_track"
    assert fixed["past_fixes"] == [] and fixed["deadline"] == "met"
    assert all("due_at" in t for t in client.get("/api/tickets").json()["tickets"])


def test_closest_match_comes_first_and_the_list_is_short():
    solved = [{"id": str(i), "text": text, "summary": text, "category": "vpn", "resolution_note": "", "updated_at": ""} for i, text in enumerate(
        ["vpn slow", "vpn disconnects on wifi", "vpn disconnects on wifi after update", "vpn disconnects", "vpn disconnects wifi"])]
    found = past_fixes({"id": "x", "text": "vpn disconnects on wifi after update"}, solved)
    assert found[0]["id"] == "2" and len(found) == 3
    assert past_fixes({"id": "x", "text": "?!"}, solved) == []
