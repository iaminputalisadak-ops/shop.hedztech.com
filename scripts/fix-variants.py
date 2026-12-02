#!/usr/bin/env python3
"""Sync product_variants prices to sheet prices (frontend reads variants first)."""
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
sheet = {s["norm"]: s for s in m.parse_sheet(ROOT / "ref-products.csv") if s["price"] is not None and not s["sold_out"]}

live = fetch_all()
fixed = 0
for p in live:
    s = sheet.get(m.normalize_key(p["name"]))
    if not s:
        continue
    want = float(s["price"])
    variants = p.get("variants") or []
    var_prices = [float(v.get("price") or 0) for v in variants]
    needs = (not variants) or any(abs(vp - want) >= 1 for vp in var_prices) or abs(float(p.get("price_min") or 0) - want) >= 1
    if not needs and p["name"] == s["name"]:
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
    if code == 200 and resp.get("success"):
        fixed += 1
        print("fixed", p["id"], s["name"][:50], var_prices, "->", want)
    else:
        print("FAIL", p["id"], code, resp)
    time.sleep(0.04)

print("FIXED", fixed)

# verify windows
live = fetch_all()
for p in live:
    if p["name"] in ("Windows 10/11 Pro Retail Key (1 PC)", "Windows 10/11 Pro OEM Key (1 PC)"):
        print("VERIFY", p["id"], p["name"], "min", p["price_min"], "vars", [(v.get("name"), v.get("price")) for v in (p.get("variants") or [])])
