#!/usr/bin/env python3
import json, time, urllib.request, urllib.error
from urllib.parse import quote

BASE = "https://shop.hedztech.com"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
TOKEN = "sheet-sync-token-20261202"

ITEMS = [
    ("netflix-premium-4k-4-devices-1-month-soldout", "Netflix Premium 1 account (4K/UHD, 4 devices) for 1 month", "streaming-subscriptions"),
    ("netflix-premium-4k-1-device-1-month-soldout", "Netflix Premium 1 account (4K/UHD, 1 device) for 1 month", "streaming-subscriptions"),
    ("spotify-premium-6-months-soldout", "Spotify Premium 6 months Extend your own account/new account", "streaming-subscriptions"),
    ("spotify-premium-12-months-soldout", "Spotify Premium 12 Months Extend your own account/new account", "streaming-subscriptions"),
    ("corona-account-password-soldout", "Corona account and password", "design-architecture-software"),
    ("corona-12-premium-commercial-soldout", "Corona 12 premium commercial in user's own ID", "design-architecture-software"),
]


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def post(path, payload):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        BASE + path, data=body, method="POST",
        headers={"User-Agent": UA, "Content-Type": "application/json", "Authorization": "Bearer " + TOKEN},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8", "ignore") or "{}")


cats = {c["slug"]: c["id"] for c in get("/api/categories/index.php")["data"]}
for slug, name, cat in ITEMS:
    payload = {
        "category_id": cats[cat],
        "name": name,
        "slug": slug,
        "short_description": "Currently sold out - contact WhatsApp for restock",
        "description": f"{name} is currently sold out at Nepal TechGuard. WhatsApp +977 9708962308 for restock updates.",
        "price_min": 0,
        "price_max": 0,
        "is_active": 1,
        "availability": "Sold Out",
        "region": "Nepal",
        "image_url": BASE + "/backend/cover.php?title=" + quote(name) + "&slug=" + quote(slug),
        "variants": [{"name": "Sold Out", "price": 0, "stock": 0}],
        "status": "published",
    }
    code, resp = post("/api/admin/products/create.php", payload)
    print(code, resp.get("success"), name)

# recount active
total = 0
off = 0
while True:
    rows = get(f"/api/products/index.php?limit=100&offset={off}").get("data") or []
    total += len(rows)
    if len(rows) < 100:
        break
    off += 100
print("ACTIVE_TOTAL", total)
