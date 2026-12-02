#!/usr/bin/env python3
"""Align every product's first variant price with price_min when they diverge."""
import json, time, urllib.request, urllib.error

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
        headers={"User-Agent": UA, "Content-Type": "application/json", "Authorization": f"Bearer {TOKEN}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8", "ignore") or "{}")


rows = []
off = 0
while True:
    chunk = get(f"/api/products/index.php?limit=100&offset={off}").get("data") or []
    rows.extend(chunk)
    if len(chunk) < 100:
        break
    off += 100

fixed = 0
for p in rows:
    want = float(p.get("price_min") or 0)
    variants = p.get("variants") or []
    if not variants:
        # ensure at least one variant exists for the shop UI
        code, resp = put({
            "id": p["id"],
            "price_min": want,
            "price_max": want,
            "variants": [{"name": "Standard", "price": want, "stock": 100}],
        })
        if resp.get("success"):
            fixed += 1
            print("added variant", p["id"], p["name"][:40], want)
        continue
    bad = any(abs(float(v.get("price") or 0) - want) >= 1 for v in variants)
    if not bad:
        continue
    code, resp = put({
        "id": p["id"],
        "price_min": want,
        "price_max": max(want, float(p.get("price_max") or want)),
        "variants": [{"name": variants[0].get("name") or "Standard", "price": want, "stock": 100}],
    })
    if resp.get("success"):
        fixed += 1
        print("aligned", p["id"], p["name"][:45], [float(v.get("price") or 0) for v in variants], "->", want)
    else:
        print("FAIL", p["id"], code, resp)
    time.sleep(0.03)

print("TOTAL", len(rows), "FIXED", fixed)
