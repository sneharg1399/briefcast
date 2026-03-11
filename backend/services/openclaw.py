"""
OpenClaw Gateway integration — via the openclaw CLI.

Architecture:
  Briefcast backend
    └─ collects weather + calendar + news data
    └─ calls `openclaw agent --message "<data>"` as a subprocess
          └─ OpenClaw Gateway calls the configured LLM (Claude/GPT-4/etc.)
          └─ Response returned to stdout (captured by Briefcast for dashboard)
          └─ OpenClaw also delivers to Telegram/WhatsApp/Discord if configured

Setup:
  npm install -g openclaw@latest
  openclaw onboard --install-daemon   # wizard: configure model + Telegram
  openclaw gateway --port 18789       # start the daemon

Docs: https://docs.openclaw.ai
"""
import asyncio
import re
import shutil
import os
import tempfile
import logging
from schemas import WeatherData, CalendarEvent, NewsArticle
from config import get_settings

log = logging.getLogger(__name__)

# Known install paths for openclaw (npm global installs)
_OPENCLAW_FALLBACK_PATHS = [
    os.path.expanduser("~/.npm-global/bin/openclaw"),
    "/usr/local/bin/openclaw",
    "/usr/bin/openclaw",
]


def _find_openclaw() -> str | None:
    """Find the openclaw binary, checking shutil.which and known fallback paths."""
    found = shutil.which("openclaw")
    if found:
        return found
    for path in _OPENCLAW_FALLBACK_PATHS:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None

# Shared system prompt — reused by direct_llm.py for fair comparison
_SYSTEM_PROMPT = """\
You are Briefcast, a personal morning assistant.
Your job is to turn raw data into a crisp, friendly 2-minute morning brief.

Rules:
- Keep the total response under 300 words.
- Use three labelled sections: 🌤 Weather, 📅 Calendar, 📰 Headlines.
- End with one motivational sentence for the day.
- Write in plain, warm, second-person voice ("You have…", "Today looks like…").
- Do NOT include URLs or technical IDs.
"""


def _strip_ansi(text: str) -> str:
    """Remove ANSI terminal escape codes from CLI output."""
    return re.sub(r'\x1b(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', text)


def _build_user_payload(
    weather: WeatherData | None,
    events: list[CalendarEvent],
    headlines: list[NewsArticle],
) -> str:
    settings = get_settings()
    parts: list[str] = []

    if weather:
        unit_sym = "°C" if settings.weather_units == "metric" else "°F"
        parts.append(
            f"WEATHER — {weather.city}: {weather.temperature}{unit_sym}, "
            f"feels like {weather.feels_like}{unit_sym}. "
            f"{weather.description}. Humidity {weather.humidity}%, "
            f"wind {weather.wind_speed} m/s."
        )

    if events:
        event_lines = []
        for e in events:
            line = f"  • {e.title} at {e.start_time}"
            if e.location:
                line += f" ({e.location})"
            event_lines.append(line)
        parts.append("CALENDAR EVENTS TODAY:\n" + "\n".join(event_lines))
    else:
        parts.append("CALENDAR EVENTS TODAY: None scheduled.")

    if headlines:
        hl_lines = [f"  {i+1}. [{a.source}] {a.title}" for i, a in enumerate(headlines)]
        parts.append("TOP HEADLINES:\n" + "\n".join(hl_lines))
    else:
        parts.append("TOP HEADLINES: No headlines available.")

    return "\n\n".join(parts)


async def generate_brief(
    weather: WeatherData | None,
    events: list[CalendarEvent],
    headlines: list[NewsArticle],
) -> str:
    """
    Sends collected data to the OpenClaw Gateway via CLI subprocess and
    returns the generated morning brief text.

    OpenClaw routes the message through the configured LLM (Claude/GPT-4/etc.)
    and also delivers the response to any configured channels (Telegram,
    WhatsApp, Discord, etc.) automatically — no separate delivery step needed.
    """
    openclaw_bin = _find_openclaw()
    if not openclaw_bin:
        raise RuntimeError(
            "openclaw CLI not found. "
            "Install with: npm install -g openclaw@latest\n"
            "Then run: openclaw onboard --install-daemon"
        )

    settings = get_settings()
    message = _SYSTEM_PROMPT.strip() + "\n\n" + _build_user_payload(weather, events, headlines)

    # Write message to a temp file so it is NOT visible in the process list
    # (ps aux would show --file /tmp/... rather than raw calendar/brief data).
    # The file is deleted immediately after the subprocess exits.
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".txt", delete=False, prefix="briefcast_"
    ) as tmp:
        tmp.write(message)
        tmp_path = tmp.name

    try:
        cmd = [openclaw_bin, "agent", "--message", f"@{tmp_path}"]
        if settings.openclaw_session:
            cmd += ["--session", settings.openclaw_session]

        log.info("[openclaw] Calling OpenClaw Gateway via CLI...")
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout_b, stderr_b = await asyncio.wait_for(proc.communicate(), timeout=90)
        except asyncio.TimeoutError:
            proc.kill()
            raise RuntimeError("OpenClaw Gateway timed out after 90 seconds")
    finally:
        os.unlink(tmp_path)  # always delete the temp file

    if proc.returncode != 0:
        err = _strip_ansi(stderr_b.decode(errors="replace")).strip()
        raise RuntimeError(
            f"OpenClaw agent exited with code {proc.returncode}: {err[:400]}"
        )

    response = _strip_ansi(stdout_b.decode(errors="replace")).strip()
    if not response:
        stderr_txt = _strip_ansi(stderr_b.decode(errors="replace")).strip()
        raise RuntimeError(
            f"OpenClaw returned an empty response. stderr: {stderr_txt[:400]}"
        )

    log.info(f"[openclaw] Received brief ({len(response)} chars)")
    return response
