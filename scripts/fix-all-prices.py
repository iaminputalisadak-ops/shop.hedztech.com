#!/usr/bin/env python3
"""Force every live product that matches a sheet name to use the sheet price."""
import json, time, urllib.request, urllib.error
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

ROOT = Path(r"D:\Websites\shop hedztech")
BASE = "https://shop.hedztech.com"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
TOKEN = "sheet-sync-token-20261202"


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def put(payload):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        BASE + "/api/admin/products/update.php",
        data=body,
        method="PUT",
        headers={
            "User-Agent": UA,
            "Content-Type": "application/json",
            "Authorization": f"Bearer {TOKEN}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8", "ignore") or "{}")


def fetch_all():
    rows = []
    off = 0
    while True:
        chunk = get(f"/api/products/index.php?limit=100&offset={off}").get("data") or []
        rows.extend(chunk)
        if len(chunk) < 100:
            break
        off += 100
    return rows


spec = spec_from_file_location("sync", ROOT / "scripts" / "sync-sheet-products.py")
m = module_from_spec(spec)
spec.loader.exec_module(m)
sheet = m.parse_sheet(ROOT / "ref-products.csv")
sheet_by_norm = {s["norm"]: s for s in sheet if not s["sold_out"] and s["price"] is not None}

live = fetch_all()
updated = 0
checked = 0
for p in live:
    norm = m.normalize_key(p["name"])
    s = sheet_by_norm.get(norm)
    if not s:
        continue
    checked += 1
    live_price = float(p.get("price_min") or 0)
    want = float(s["price"])
    if abs(live_price - want) < 1 and (p.get("name") == s["name"]):
        continue
    payload = {
        "id": p["id"],
        "name": s["name"],
        "price_min": want,
        "price_max": want,
        "variants": [{"name": "Standard", "price": want, "stock": 100}],
    }
    if p.get("image_url"):
        payload["image_url"] = p["image_url"]
    code, resp = put(payload)
    print(p["id"], code, resp.get("success"), p["name"][:45], live_price, "->", want)
    updated += 1
    time.sleep(0.04)

print("CHECKED", checked, "UPDATED", updated)

# re-check windows retail/oem
live = fetch_all()
for name in ["Windows 10/11 Pro Retail Key (1 PC)", "Windows 10/11 Pro OEM Key (1 PC)", "Windows 10/11 Pro OEM Key (5 PC)"]:
    hits = [p for p in live if p["name"] == name]
    print(name, [(p["id"], p["price_min"]) for p in hits])
