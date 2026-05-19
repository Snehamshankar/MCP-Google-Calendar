from calendar_mcp_client import GoogleCalendarMCPClient
from llm_intent_parser import parse_intent
from datetime import datetime
from dateutil import tz

calendar = GoogleCalendarMCPClient()

def format_event_time(event):
    start = event.get("start", {})
    end = event.get("end", {})

    local_tz = tz.tzlocal()

    def parse_time(time_dict):
        # Timed event
        if "dateTime" in time_dict:
            dt = datetime.fromisoformat(time_dict["dateTime"])
            return dt.astimezone(local_tz).strftime("%d %b %Y, %I:%M %p")
        
        # All-day event
        if "date" in time_dict:
            return datetime.fromisoformat(time_dict["date"]).strftime("%d %b %Y (All day)")

        return "Unknown time"

    start_time = parse_time(start)
    end_time = parse_time(end)

    return start_time, end_time


def handle_user_message(message: str):
    data = parse_intent(message)
    intent = data["intent"]

    if intent == "list":
        events = calendar.list_events(data)
        if not events:
            return "No upcoming events found."

        return [
            f"{e.get('summary', 'No Title')} → {start}"
            for e in events
            for start, end in [format_event_time(e)]
        ]

    if intent == "create":
        event = calendar.create_event(
            title=data["title"],
            start_time=data["start_time"],
            end_time=data["end_time"],
            description=data.get("description", ""),
        )
        return f"✅ Event created: {event['title']}"

    if intent == "delete":
        events = calendar.list_events()
        for e in events:
            if data["title"].lower() in e.get("title", "").lower():
                calendar.delete_event(e["id"])
                return f"🗑 Deleted event: {e['title']}"

        return "❌ Event not found"

    return "Unsupported action"
