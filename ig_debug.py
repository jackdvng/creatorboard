"""
ig_debug.py — Creatorboard
Diagnoses why the Instagram Business Account isn't being found.
"""

import urllib.request
import urllib.parse
import json

LONG_LIVED_TOKEN = "EAARqwNNJzjEBQ24lYBjApM5fiXE5FVjOITqqphwDSb029XAHkx7WdmPZA9Uyah3nDUDNrQN99NVGjYrk6G3gaxi3KF1Y1ExYMIO1gIP0hkZCTJDBUBmMP7ybU7iZC5uMatdrZAkTY8fufw5SiUXcAvMGE05xnLtzsgXUkc8mjrhoPX5mI7cbsZAgwjFg2l4g7"   # paste your token here
API_VERSION      = "v25.0"
BASE_URL         = f"https://graph.facebook.com/{API_VERSION}"

def api_get(endpoint, params):
    params["access_token"] = LONG_LIVED_TOKEN
    url = f"{BASE_URL}/{endpoint}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url) as resp:
        return json.loads(resp.read().decode())

print("=== Step 1: Who am I? ===")
me = api_get("me", {"fields": "id,name"})
print(json.dumps(me, indent=2))

print("\n=== Step 2: What Pages do I manage? ===")
pages = api_get("me/accounts", {"fields": "id,name,instagram_business_account"})
print(json.dumps(pages, indent=2))

print("\n=== Step 3: Raw token permissions ===")
perms = api_get("me/permissions", {})
print(json.dumps(perms, indent=2))
