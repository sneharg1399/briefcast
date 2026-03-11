"""
Google Calendar service.

First-time setup (run once on the machine that has a browser):
    python -c "from services.calendar_service import authorize; import asyncio; asyncio.run(authorize())"

Subsequent runs use the persisted token.json.
"""
import os
import asyncio
from datetime import datetime, timezone, timedelta
from functools import partial

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from schemas import CalendarEvent
from config import get_settings

_SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def _get_credentials() -> Credentials | None:
    settings = get_settings()
    creds: Credentials | None = None

    if os.path.exists(settings.google_token_file):
        creds = Credentials.from_authorized_user_file(settings.google_token_file, _SCOPES)

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        _save_token(creds, settings.google_token_file)
        return creds

    return None  # needs interactive authorization


def _save_token(creds: Credentials, path: str):
    with open(path, "w") as f:
        f.write(creds.to_json())


async def authorize():
    """Interactive OAuth flow — run once from terminal."""
    settings = get_settings()
    flow = InstalledAppFlow.from_client_secrets_file(
        settings.google_credentials_file, _SCOPES
    )
    creds = flow.run_local_server(port=0)
    _save_token(creds, settings.google_token_file)
    print(f"Token saved to {settings.google_token_file}")


def _fetch_events_sync(max_events: int) -> list[CalendarEvent]:
    creds = _get_credentials()
    if creds is None:
        return []

    service = build("calendar", "v3", credentials=creds)
    now = datetime.now(timezone.utc).isoformat()
    end = (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()

    result = (
        service.events()
        .list(
            calendarId="primary",
            timeMin=now,
            timeMax=end,
            maxResults=max_events,
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )

    events = []
    for item in result.get("items", []):
        start = item["start"].get("dateTime", item["start"].get("date", ""))
        end_t = item["end"].get("dateTime", item["end"].get("date", ""))
        events.append(
            CalendarEvent(
                title=item.get("summary", "Untitled"),
                start_time=start,
                end_time=end_t,
                location=item.get("location"),
                description=item.get("description"),
            )
        )
    return events


async def fetch_calendar_events() -> list[CalendarEvent]:
    settings = get_settings()
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        None, partial(_fetch_events_sync, settings.calendar_max_events)
    )
