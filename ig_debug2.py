"""
ig_debug2.py — Creatorboard
Tries multiple approaches to find the Instagram Business Account.
"""

import urllib.request
import urllib.parse
import json

LONG_LIVED_TOKEN = "EAARqwNNJzjEBQ2FxPD7HZB2xNrZBxsHM2KIRJr8CnGknA6ZB5JL4LCP0q5L3vxkCzY7MnqmdhB0ZAHiQyaOjUIExmUhV7SAhDyjdbGxUFAdei8h6yXQPMNgDL7ZAUZCIEYjD1tY5qnIPBgzHLiZBtVVjzqMzkRvQ1h9Rf0CDmkbcHSGltnA6YKSP9ZCYRs9tctTf"   # paste your latest long-lived token here
API_VERSION      = "v25.0"
BASE_URL         = f"https://graph.facebook.com/{API_VERSION}"

def api_get(endpoint, params={}):
    params["access_token"] = LONG_LIVED_TOKEN
    url = f"{BASE_URL}/{endpoint}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        return {"error": str(e)}

# Try 1: Direct Instagram account lookup via user ID
print("=== Try 1: Direct Instagram accounts on me ===")
result = api_get("me", {"fields": "id,name,instagram_business_account"})
print(json.dumps(result, indent=2))

# Try 2: Look for pages with broader fields
print("\n=== Try 2: Pages with broader fields ===")
result = api_get("me/accounts", {
    "fields": "id,name,access_token,instagram_business_account,connected_instagram_account"
})
print(json.dumps(result, indent=2))

# Try 3: Try the known Instagram account ID directly
print("\n=== Try 3: Direct lookup of jxcksjourney account ID ===")
# Using the ID we saw in the permissions screen: 17841479935122216
result = api_get("17841479935122216", {
    "fields": "id,username,followers_count,media_count"
})
print(json.dumps(result, indent=2))

# Try 4: Check if we can find it via business discovery
print("\n=== Try 4: Business discovery API ===")
result = api_get("me", {
    "fields": "id,name,businesses"
})
print(json.dumps(result, indent=2))
