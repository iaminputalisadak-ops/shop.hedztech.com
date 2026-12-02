#!/usr/bin/env python3
import json, time, urllib.request, urllib.error
from urllib.parse import quote

BASE = "https://shop.hedztech.com"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"
TOKEN = "sheet-sync-token-20261202"

MISSING = [
    ("Office 2024 Home and Business win /mac Bind key", 40000, "office-2024", False),
    ("Office 2024 Home and Student win /mac", 20000, "office-2024", False),
    ("Flowjo 10.10 Lifetime License for WIN and MAC", 15000, "other", False),
    ("Netflix Premium 1 account (4K/UHD, 4 devices) for 1 month", 0, "streaming-subscriptions", True),
    ("Netflix Premium 1 account (4K/UHD, 1 device) for 1 month", 0, "streaming-subscriptions", True),
    ("Spotify Premium 6 months Extend your own account/new account", 0, "streaming-subscriptions", True),
    ("Spotify Premium 12 Months Extend your own account/new account", 0, "streaming-subscriptions", True),
    ("Adobe acrobat pro DC 2020 Lifetime win license", 10000, "adobe-products", False),
    ("Adobe acrobat pro DC 2022 Lifetime win license", 15000, "adobe-products", False),
    ("Corona account and password", 0, "design-architecture-software", True),
    ("Corona 12 premium commercial in user's own ID", 0, "design-architecture-software", True),
]


def api_get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def api_post(path, payload):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        BASE + path, data=body, method="POST",
        headers={"User-Agent": UA, "Content-Type": "application/json", "Authorization": f"Bearer {TOKEN}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8", "ignore") or "{}")


def slugify(n):
    import re
    return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")[:90]


cats = {c["slug"]: c["id"] for c in api_get("/api/categories/index.php")["data"]}
# existing names
existing = set()
off = 0
while True:
    rows = api_get(f"/api/products/index.php?limit=100&offset={off}").get("data") or []
    for p in rows:
        existing.add(p["name"].strip().lower())
    if len(rows) < 100:
        break
    off += 100

for name, price, cat_slug, sold in MISSING:
    if name.strip().lower() in existing:
        print("exists", name)
        continue
    # fuzzy exists?
    key = name.lower().replace("  ", " ")
    if any(key in e or e in key for e in existing):
        print("likely exists", name)
        continue
    cat_id = cats.get(cat_slug) or cats.get("other")
    slug = slugify(name)
    payload = {
        "category_id": cat_id,
        "name": name,
        "slug": slug,
        "short_description": "Sold Out" if sold else "Genuine license / account – Nepal TechGuard",
        "description": f"Buy {name} in Nepal from Nepal TechGuard. Price Rs. {int(price)}. Instant delivery via WhatsApp.",
        "price_min": price,
        "price_max": price,
        "is_active": 0 if sold else 1,
        "availability": "Sold Out" if sold else "In Stock",
        "region": "Nepal",
        "image_url": f"{BASE}/backend/cover.php?title={quote(name)}&slug={quote(slug)}",
        "variants": [{"name": "Standard", "price": price, "stock": 0 if sold else 100}],
        "status": "published",
    }
    code, resp = api_post("/api/admin/products/create.php", payload)
    print(code, resp.get("success"), name, price)
    time.sleep(0.05)

# recount
total = 0
off = 0
while True:
    rows = api_get(f"/api/products/index.php?limit=100&offset={off}").get("data") or []
    total += len(rows)
    if len(rows) < 100:
        break
    off += 100
print("TOTAL", total)
