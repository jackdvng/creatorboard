"""
youtube_auth.py — Creatorboard
================================
Handles YouTube OAuth login and fetches real channel stats.

Usage:
    from youtube_auth import get_youtube_stats
    stats = get_youtube_stats()
"""

import os
import json
import pickle
from datetime import datetime, timedelta

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# ── Config ─────────────────────────────────────────────────────────────────
CLIENT_SECRET_FILE = "client_secret.json"   # path to your downloaded JSON
TOKEN_FILE         = "youtube_token.pickle"  # saved after first login (auto-created)

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
    "https://www.googleapis.com/auth/yt-analytics-monetary.readonly",
]

# ── Auth ────────────────────────────────────────────────────────────────────

def get_credentials():
    """
    Returns valid Google credentials.
    - First run: opens browser for you to log in → saves token locally
    - Later runs: loads saved token silently (no browser needed)
    """
    creds = None

    # Load saved token if it exists
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "rb") as f:
            creds = pickle.load(f)

    # If no valid credentials, do the OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("🔄  Refreshing access token...")
            creds.refresh(Request())
        else:
            print("🌐  Opening browser for YouTube login...")
            flow = InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRET_FILE, SCOPES
            )
            creds = flow.run_local_server(port=8080, prompt="consent")

        # Save token for next run
        with open(TOKEN_FILE, "wb") as f:
            pickle.dump(creds, f)
        print("✅  Credentials saved — you won't need to log in again")

    return creds


# ── Data Fetching ────────────────────────────────────────────────────────────

def get_youtube_stats():
    """
    Fetches real stats from the YouTube Data API and Analytics API.
    Returns a dict matching the PLATFORM_DATA format in creator_dashboard.py
    """
    creds = get_credentials()

    youtube   = build("youtube",          "v3",          credentials=creds)
    analytics = build("youtubeAnalytics", "v2",          credentials=creds)

    # ── 1. Channel basics (subscribers, total views) ──────────────────────
    channel_resp = youtube.channels().list(
        part="snippet,statistics",
        mine=True
    ).execute()

    channel      = channel_resp["items"][0]
    stats        = channel["statistics"]
    handle       = channel["snippet"].get("customUrl", "@yourchannel")
    subscribers  = int(stats.get("subscriberCount", 0))
    total_views  = int(stats.get("viewCount", 0))

    def fmt(n):
        if n >= 1_000_000: return f"{n/1_000_000:.1f}M"
        if n >= 1_000:     return f"{n/1_000:.1f}K"
        return str(n)

    # ── 2. Analytics — last 30 days ───────────────────────────────────────
    end_date   = datetime.today().strftime("%Y-%m-%d")
    start_date = (datetime.today() - timedelta(days=30)).strftime("%Y-%m-%d")

    analytics_resp = analytics.reports().query(
        ids="channel==MINE",
        startDate=start_date,
        endDate=end_date,
        metrics="views,estimatedMinutesWatched,averageViewDuration",
        dimensions="day",
        sort="day"
    ).execute()

    rows = analytics_resp.get("rows", [])

    # rows columns: [day, views, estimatedMinutesWatched, averageViewDuration]
    views_30d    = sum(int(float(r[1])) for r in rows)
    watch_mins   = sum(int(float(r[2])) for r in rows)
    watch_hours  = watch_mins // 60
    revenue      = 0.0  # requires YouTube Partner Program

    # Average view duration (seconds → mm:ss)
    avg_dur_secs = int(float(rows[-1][3])) if rows else 0
    avg_dur_fmt  = f"{avg_dur_secs // 60}:{avg_dur_secs % 60:02d}"

    # ── 3. Subscriber growth (daily, last 30 days) ─────────────────────────
    growth_resp = analytics.reports().query(
        ids="channel==MINE",
        startDate=start_date,
        endDate=end_date,
        metrics="subscribersGained,subscribersLost",
        dimensions="day",
        sort="day"
    ).execute()

    growth_rows = growth_resp.get("rows", [])
    # Build cumulative growth curve starting from (subscribers - total gained)
    total_gained = sum(int(r[1]) for r in growth_rows)
    base = subscribers - total_gained
    growth_curve = []
    running = base
    for r in growth_rows:
        running += int(r[1]) - int(r[2])
        growth_curve.append(running)

    # ── 4. Delta vs prior 30 days ─────────────────────────────────────────
    prior_start = (datetime.today() - timedelta(days=60)).strftime("%Y-%m-%d")
    prior_end   = (datetime.today() - timedelta(days=31)).strftime("%Y-%m-%d")

    prior_resp  = analytics.reports().query(
        ids="channel==MINE",
        startDate=prior_start,
        endDate=prior_end,
        metrics="subscribersGained"
    ).execute()

    prior_rows   = prior_resp.get("rows") or []
    prior_gained = int(float(prior_rows[0][0])) if prior_rows else 0
    delta_pct    = ((total_gained - prior_gained) / max(prior_gained, 1)) * 100
    delta_str    = f"+{delta_pct:.1f}%" if delta_pct >= 0 else f"{delta_pct:.1f}%"

    # ── 5. Return formatted stats ──────────────────────────────────────────
    max_val = max(subscribers, views_30d, watch_hours, 1)

    return {
        "handle":    handle,
        "color":     "#FF0000",
        "emoji":     "▶",
        "connected": True,
        "stats": {
            "Subscribers":       {"value": fmt(subscribers),  "raw": subscribers,  "delta": delta_str,          "bar": min(subscribers / max_val, 1)},
            "Views (30d)":       {"value": fmt(views_30d),    "raw": views_30d,    "delta": "+–%",              "bar": min(views_30d / max(views_30d, 1), 1)},
            "Watch Hours":       {"value": fmt(watch_hours),  "raw": watch_hours,  "delta": "+–%",              "bar": 0.54},
            "Avg View Duration": {"value": avg_dur_fmt,       "raw": None,         "delta": "+–",               "bar": min(avg_dur_secs / 600, 1)},
            "Est. Revenue":      {"value": "N/A (not monetized)", "raw": None, "delta": "–", "bar": 0, "accent": False},
        },
        "growth": growth_curve if len(growth_curve) == 30 else growth_curve + [subscribers] * (30 - len(growth_curve)),
    }


# ── Quick test ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Fetching your YouTube stats...\n")
    data = get_youtube_stats()
    print(f"Channel:     {data['handle']}")
    print(f"Stats:")
    for name, stat in data["stats"].items():
        print(f"  {name:<22} {stat['value']}")
