"""
instagram_auth.py — Creatorboard
==================================
Fetches real Instagram stats using the Graph API with a long-lived token.

Usage:
    from instagram_auth import get_instagram_stats
    stats = get_instagram_stats()
"""

import urllib.request
import urllib.parse
import json
from datetime import datetime, timedelta

# ── Config ──────────────────────────────────────────────────────────────────
LONG_LIVED_TOKEN = "EAARqwNNJzjEBQ9F0kVdbjtYrdNU7UMZCZAPfNAHUMWMvY1BDiaHYp4ZATwgxziZAWTkIHMXQRXtt5jbtbL6PqM44dJw1aK2x4lJhQ74eo7SZAkiUhTwiqy6tHlay3K4KaZA7s3wmJybHl78cEqIVnTajWtNXe23Nj2BdLBzOR0DMnivZC61QE6HZCjgpMMxx"   # Paste your long-lived token here
IG_ACCOUNT_ID    = "17841479935122216"            # jxcksjourney account ID
API_VERSION      = "v25.0"
BASE_URL         = f"https://graph.facebook.com/{API_VERSION}"
# ────────────────────────────────────────────────────────────────────────────


def api_get(endpoint, params):
    """Make a GET request to the Graph API and return parsed JSON."""
    params["access_token"] = LONG_LIVED_TOKEN
    url = f"{BASE_URL}/{endpoint}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url) as resp:
        return json.loads(resp.read().decode())


def fmt(n):
    """Format a number into K/M shorthand."""
    if n >= 1_000_000: return f"{n/1_000_000:.1f}M"
    if n >= 1_000:     return f"{n/1_000:.1f}K"
    return str(n)


def get_instagram_stats():
    """
    Fetches real stats from the Instagram Graph API.
    Returns a dict matching the PLATFORM_DATA format in creator_dashboard.py
    """

    # ── 1. Get the Instagram Business Account ID ───────────────────────────
    # Use the account ID directly — more reliable for personal creator accounts
    ig_account_id = IG_ACCOUNT_ID

    # ── 2. Basic profile stats ─────────────────────────────────────────────
    profile = api_get(ig_account_id, {
        "fields": "username,followers_count,media_count,profile_picture_url"
    })

    handle      = "@" + profile.get("username", "yourhandle")
    followers   = int(profile.get("followers_count", 0))
    media_count = int(profile.get("media_count", 0))

    # ── 3. Insights — last 30 days ─────────────────────────────────────────
    end_date   = datetime.today().strftime("%Y-%m-%d")
    start_date = (datetime.today() - timedelta(days=30)).strftime("%Y-%m-%d")

    reach         = 0
    impressions   = 0
    profile_views = 0

    try:
        insights = api_get(f"{ig_account_id}/insights", {
            "metric": "reach,impressions,profile_views",
            "period": "day",
            "since":  start_date,
            "until":  end_date,
        })
        for metric in insights.get("data", []):
            name  = metric["name"]
            total = sum(v["value"] for v in metric.get("values", []))
            if name == "reach":           reach         = total
            elif name == "impressions":   impressions   = total
            elif name == "profile_views": profile_views = total
    except Exception as e:
        print(f"  ⚠️  Insights unavailable (requires Business account): {e}")

    # ── 4. Engagement from recent media ───────────────────────────────────
    media = api_get(f"{ig_account_id}/media", {
        "fields": "like_count,comments_count,timestamp",
        "limit":  "20",
    })

    total_likes    = 0
    total_comments = 0
    recent_media   = media.get("data", [])

    for post in recent_media:
        total_likes    += int(post.get("like_count", 0))
        total_comments += int(post.get("comments_count", 0))

    avg_engagement = (
        round((total_likes + total_comments) / len(recent_media), 1)
        if recent_media else 0
    )

    # ── 5. Follower growth (approximate from insights) ────────────────────
    growth_curve = []
    daily_vals   = []

    try:
        follower_insights = api_get(f"{ig_account_id}/insights", {
            "metric": "follower_count",
            "period": "day",
            "since":  start_date,
            "until":  end_date,
        })
        for metric in follower_insights.get("data", []):
            if metric["name"] == "follower_count":
                daily_vals = [v["value"] for v in metric.get("values", [])]
    except Exception:
        pass

    # Build cumulative curve
    if daily_vals:
        base = followers - sum(daily_vals)
        running = base
        for v in daily_vals:
            running += v
            growth_curve.append(running)
    else:
        growth_curve = [followers] * 30

    # Pad to 30 days if needed
    while len(growth_curve) < 30:
        growth_curve.append(growth_curve[-1] if growth_curve else followers)

    # ── 6. Delta vs prior period ──────────────────────────────────────────
    prior_start = (datetime.today() - timedelta(days=60)).strftime("%Y-%m-%d")
    prior_end   = (datetime.today() - timedelta(days=31)).strftime("%Y-%m-%d")

    prior_gained = 0
    try:
        prior_insights = api_get(f"{ig_account_id}/insights", {
            "metric": "follower_count",
            "period": "day",
            "since":  prior_start,
            "until":  prior_end,
        })
        for metric in prior_insights.get("data", []):
            if metric["name"] == "follower_count":
                prior_gained = sum(v["value"] for v in metric.get("values", []))
    except Exception:
        pass

    current_gained = sum(daily_vals) if daily_vals else 0
    delta_pct = ((current_gained - prior_gained) / max(prior_gained, 1)) * 100
    delta_str = f"+{delta_pct:.1f}%" if delta_pct >= 0 else f"{delta_pct:.1f}%"

    # ── 7. Return formatted stats ──────────────────────────────────────────
    return {
        "handle":    handle,
        "color":     "#E1306C",
        "emoji":     "◉",
        "connected": True,
        "stats": {
            "Followers":      {"value": fmt(followers),      "raw": followers,      "delta": delta_str,    "bar": 0.68},
            "Reach (30d)":    {"value": fmt(reach),          "raw": reach,          "delta": "+–%",        "bar": min(reach / max(reach, 1), 1)},
            "Impressions":    {"value": fmt(impressions),    "raw": impressions,    "delta": "+–%",        "bar": 0.72},
            "Avg Engagement": {"value": str(avg_engagement), "raw": avg_engagement, "delta": "+–",         "bar": min(avg_engagement / 100, 1)},
            "Profile Views":  {"value": fmt(profile_views),  "raw": profile_views,  "delta": "+–%",        "bar": 0.45},
        },
        "growth": growth_curve[:30],
    }


# ── Quick test ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Fetching your Instagram stats...\n")
    data = get_instagram_stats()
    print(f"Account:  {data['handle']}")
    print("Stats:")
    for name, stat in data["stats"].items():
        print(f"  {name:<22} {stat['value']}")
