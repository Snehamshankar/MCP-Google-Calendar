from __future__ import annotations
import os
from datetime import datetime, timedelta
from typing import List, Dict
import calendar
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/calendar"]

def resolve_base_date(parsed_intent: dict) -> datetime:
    now = datetime.utcnow()
    base_date = now.replace(hour=0, minute=0, second=0, microsecond=0)

    # Handle day
    day_map = {
        "today": 0,
        "tomorrow": 1,
        "yesterday": -1,
        "day after tomorrow": 2,
    }

    if parsed_intent.get("day"):
        day = parsed_intent["day"].lower()

        if day in day_map:
            return base_date + timedelta(days=day_map[day])

        weekday_map = {
            "monday": 0, "tuesday": 1, "wednesday": 2,
            "thursday": 3, "friday": 4,
            "saturday": 5, "sunday": 6,
        }
        target = weekday_map[day]
        delta = (target - base_date.weekday()) % 7
        return base_date + timedelta(days=delta)

    # Handle month
    if parsed_intent.get("month"):
        month_index = list(calendar.month_name).index(parsed_intent["month"])
        return datetime(now.year, month_index, 1)

    # Default: today
    return base_date

def apply_time(base_date: datetime, time_str: str) -> datetime:
    hour, minute = map(int, time_str.split(":"))
    return base_date.replace(hour=hour, minute=minute)

def resolve_time_range(parsed_intent: dict):
    now = datetime.utcnow()
    year = now.year
    ordinal = parsed_intent.get("ordinal")

    # ---------- UPCOMING (STRONGEST OVERRIDE) ----------
    if ordinal == "upcoming":
        return now.isoformat() + "Z", None

    # ---------- MONTH ----------
    if parsed_intent.get("month"):
        month_index = list(calendar.month_name).index(parsed_intent["month"])
        start = datetime(year, month_index, 1, 0, 0, 0)
        last_day = calendar.monthrange(year, month_index)[1]
        end = datetime(year, month_index, last_day, 23, 59, 59)

    # ---------- DAY ----------
    else:
        base = now.replace(hour=0, minute=0, second=0, microsecond=0)

        day_map = {
            "today": 0,
            "tomorrow": 1,
            "yesterday": -1,
            "day after tomorrow": 2,
        }

        if parsed_intent.get("day"):
            day = parsed_intent["day"].lower()

            if day in day_map:
                base += timedelta(days=day_map[day])
            else:
                weekday_map = {
                    "monday": 0, "tuesday": 1, "wednesday": 2,
                    "thursday": 3, "friday": 4,
                    "saturday": 5, "sunday": 6,
                }
                target = weekday_map[day]
                delta = (target - base.weekday()) % 7
                base += timedelta(days=delta)

        start = base
        end = base + timedelta(days=1)

        # ---------- TIME OVERRIDE ----------
        if parsed_intent.get("start_time"):
            h, m = map(int, parsed_intent["start_time"].split(":"))
            start = start.replace(hour=h, minute=m)

        if parsed_intent.get("end_time"):
            h, m = map(int, parsed_intent["end_time"].split(":"))
            end = end.replace(hour=h, minute=m)

    # ---------- FUTURE-ONLY ----------
    if start < now:
        start = now

    return start.isoformat() + "Z", end.isoformat() + "Z"

class GoogleCalendarMCPClient:
    def __init__(self):
        self.creds = self._authenticate()
        self.service = build("calendar", "v3", credentials=self.creds)

    def _authenticate(self):
        creds = None

        if os.path.exists("token.json"):
            creds = Credentials.from_authorized_user_file("token.json", SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    "credentials.json", SCOPES
                )
                # 🔥 FIX HERE
                creds = flow.run_console()

            with open("token.json", "w") as token:
                token.write(creds.to_json())

        return creds

    def list_events(self, parsed_intent: dict, max_results: int = 5):
        time_min, time_max = resolve_time_range(parsed_intent)

        # ordinal = next → only the very next event
        if parsed_intent.get("ordinal") == "next":
            max_results = 1

        params = {
            "calendarId": "primary",
            "timeMin": time_min,
            "maxResults": max_results,
            "singleEvents": True,
            "orderBy": "startTime",
        }

        # Only include timeMax if present
        if time_max:
            params["timeMax"] = time_max

        events_result = self.service.events().list(**params).execute()
        return events_result.get("items", [])


    def create_event(self, title, start_time, end_time, description=""):
        event = {
            "title": title,
            "description": description,
            "start": {"dateTime": start_time, "timeZone": "Asia/Kolkata"},
            "end": {"dateTime": end_time, "timeZone": "Asia/Kolkata"},
        }
        return (
            self.service.events()
            .insert(calendarId="primary", body=event)
            .execute()
        )

    def update_event(self, event_id, title, start_time, end_time, description=""):
        event = self.service.events().get(
            calendarId="primary", eventId=event_id
        ).execute()

        event["title"] = title
        event["description"] = description
        event["start"]["dateTime"] = start_time
        event["end"]["dateTime"] = end_time

        return (
            self.service.events()
            .update(calendarId="primary", eventId=event_id, body=event)
            .execute()
        )

    def delete_event(self, event_id):
        self.service.events().delete(
            calendarId="primary", eventId=event_id
        ).execute()
