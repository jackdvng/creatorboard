"""
instagram_token.py — Creatorboard
===================================
Exchanges a short-lived Instagram token for a long-lived one (60 days).
Run this once to get your long-lived token, then save it in instagram_auth.py.

Usage:
    python instagram_token.py
"""

import urllib.request
import urllib.parse
import json

# ── Fill these in ──────────────────────────────────────────────────────────
APP_ID        = "1243276317937201"           # From App Settings → Basic
APP_SECRET    = "1e8a8fa4b86f677285eb52b9f33706ee"       # From App Settings → Basic
SHORT_TOKEN   = "EAARqwNNJzjEBRgoiP1iOfyacWbjsjMo53p3kpZBykyQd6Vl9OiPuEY9ekFkeijZAUpFufZCLZAIcbx9euLoGOgt1ZAtOALBhnCbgvZBrMrCeZCkvfqZAm3vn3RIseCIWmIYJ73e6OracCj2lnLWsf2jZAjJeoz7ilj9OlrMSR15xR1NWrxWLSqhaFoEDAbAPzh9Jk6MWhsqzOkKjxhs8lXHfLzNXJUJKa2kZBLVmW7OOAQ9oR12zArZBfCh0MM2gsm60ZArqiyAeqSJVsXqSD1bojiUSGLgK"  # The token from Graph API Explorer
# ───────────────────────────────────────────────────────────────────────────

def exchange_token():
    url = "https://graph.facebook.com/v25.0/oauth/access_token"
    params = urllib.parse.urlencode({
        "grant_type":        "fb_exchange_token",
        "client_id":         APP_ID,
        "client_secret":     APP_SECRET,
        "fb_exchange_token": SHORT_TOKEN,
    })

    full_url = f"{url}?{params}"
    print("Exchanging token...")

    with urllib.request.urlopen(full_url) as response:
        data = json.loads(response.read().decode())

    long_token = data.get("access_token")
    expires_in = data.get("expires_in", "unknown")
    days = int(expires_in) // 86400 if isinstance(expires_in, int) else "~60"

    print(f"\n✅ Long-lived token obtained! (expires in ~{days} days)")
    print(f"\nYour long-lived token:\n{long_token}")
    print("\n⚠️  Save this token — add it to instagram_auth.py as LONG_LIVED_TOKEN")
    print("   Never commit it to GitHub or share it publicly.")

    return long_token

if __name__ == "__main__":
    exchange_token()
