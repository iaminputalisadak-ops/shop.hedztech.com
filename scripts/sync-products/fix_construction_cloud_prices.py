#!/usr/bin/env python3
"""
User clarification: under Autodesk construction cloud, these share NPR 150,000:
  - Autodesk Docs
  - Autodesk BIM Collaborate Pro
  - Autodesk Build
  - Autodesk Takeoff
(plus the parent package already at 150,000).
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import LIVE_BASE, OUT_DIR, REPORTS, UA, fetch_all_products, live_unit_price, slugify, write_json

TOKEN = "sheet-sync-token-20261202"
PRICE = 150000
CATEGORY_ID = 18  # design-architecture-software

ITEMS = [
    {
        "match_ids": [99],
        "match_slugs": ["autodesk-bim-collaborate-1y"],
        "name": "Autodesk BIM Collaborate Pro",
        "slug": "autodesk-bim-collaborate-pro",
    },
    {
        "match_ids": [],
        "match_slugs": ["autodesk-docs"],
        "name": "Autodesk Docs",
        "slug": "autodesk-docs",
    },
    {
        "match_ids": [],
        "match_slugs": ["autodesk-build"],
        "name": "Autodesk Build",
        "slug": "autodesk-build",
    },
    {
        "match_ids": [],
        "match_slugs": ["autodesk-takeoff"],
        "name": "Autodesk Takeoff",
        "slug": "autodesk-takeoff",
    },
]


def api_json(method: str, path: str, payload: dict):
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        LIVE_BASE + path,
        data=body,
        method=method,
        headers={
            "User-Agent": UA,
            "Content-Type": "application/json",
            "Authorization": f"Bearer {TOKEN}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")
        try:
            data = json.loads(raw)
        except Exception:
            data = {"message": raw[:300]}
        return e.code, data


def build_payload(name: str, slug: str, existing: dict | None = None) -> dict:
    desc = (
        f"Buy genuine {name} in Nepal at Nepal TechGuard. "
        f"Part of Autodesk Construction Cloud pricing (NPR {PRICE:,}). "
        f"Instant delivery via WhatsApp, SMS and email with activation support."
    )
    payload = {
        "category_id": CATEGORY_ID,
        "name": name,
        "slug": slug,
        "short_description": f"Autodesk Construction Cloud — Rs. {PRICE:,} NPR. Instant delivery in Nepal.",
        "description": desc,
        "price_min": PRICE,
        "price_max": PRICE,
        "original_price": "",
        "discount_percent": 0,
        "is_active": 1,
        "availability": "In Stock",
        "region": "Nepal",
        "brand_name": "Autodesk",
        "version_info": "subscription",
        "status": "published",
        "variants": [{"name": "Standard", "price": PRICE, "stock": 100}],
    }
    if existing:
        payload["id"] = existing["id"]
        # Keep existing slug/URL for BIM page customers already open
        if existing.get("slug"):
            payload["slug"] = existing["slug"]
        if existing.get("name") and "BIM Collaborate" in existing["name"]:
            # keep familiar title on the existing PDP
            payload["name"] = existing["name"]
        variants = existing.get("variants") or []
        if variants:
            payload["variants"] = [
                {
                    "name": variants[0].get("name") or "Standard",
                    "price": PRICE,
                    "original_price": "",
                    "stock": 100,
                    "sku": variants[0].get("sku"),
                }
            ]
        if existing.get("image_url"):
            payload["image_url"] = existing["image_url"]
    return payload


def find_existing(live_by_id: dict, live_list: list, item: dict) -> dict | None:
    for pid in item["match_ids"]:
        if pid in live_by_id:
            return live_by_id[pid]
    for p in live_list:
        if (p.get("slug") or "") in item["match_slugs"]:
            return p
        if normalize_loose(p.get("name")) == normalize_loose(item["name"]):
            return p
    return None


def normalize_loose(s: str | None) -> str:
    import re

    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def main() -> None:
    live_list = fetch_all_products()
    live_by_id = {int(p["id"]): p for p in live_list}
    log = []

    # Ensure parent package stays at 150000
    parent = next((p for p in live_list if (p.get("slug") or "") == "autodesk-construction-cloud"), None)
    if parent and abs(live_unit_price(parent) - PRICE) >= 1:
        code, resp = api_json(
            "POST",
            "/api/admin/products/update.php",
            {
                "id": parent["id"],
                "price_min": PRICE,
                "price_max": PRICE,
                "variants": [{"name": (parent.get("variants") or [{}])[0].get("name") or "Standard", "price": PRICE, "stock": 100}],
            },
        )
        print("parent update", code, resp)

    for item in ITEMS:
        existing = find_existing(live_by_id, live_list, item)
        if existing:
            old = live_unit_price(existing)
            payload = build_payload(item["name"], item["slug"], existing)
            code, resp = api_json("POST", "/api/admin/products/update.php", payload)
            ok = code == 200 and resp.get("success")
            print(f"UPDATE {existing['id']} {old:.0f}->{PRICE} {existing['name'][:50]} ok={ok}")
            log.append({"action": "update", "id": existing["id"], "old": old, "new": PRICE, "name": existing["name"], "ok": ok})
        else:
            payload = build_payload(item["name"], item["slug"], None)
            code, resp = api_json("POST", "/api/admin/products/create.php", payload)
            ok = code == 200 and resp.get("success")
            new_id = (resp.get("data") or {}).get("id") if isinstance(resp, dict) else None
            print(f"CREATE {item['name']} -> {new_id} ok={ok} {resp}")
            log.append({"action": "create", "id": new_id, "old": None, "new": PRICE, "name": item["name"], "ok": ok})
        time.sleep(0.1)

    write_json(OUT_DIR / "construction-cloud-fix.json", {"price": PRICE, "log": log})
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "construction-cloud-prices.md").write_text(
        "\n".join(
            [
                "# Autodesk Construction Cloud price clarification",
                "",
                "User confirmed Docs / BIM Collaborate Pro / Build / Takeoff all share **NPR 150,000**.",
                "",
                *[f"- {row}" for row in log],
                "",
            ]
        ),
        encoding="utf-8",
    )

    # verify
    live2 = fetch_all_products()
    print("\nVERIFY:")
    for p in live2:
        blob = ((p.get("name") or "") + " " + (p.get("slug") or "")).lower()
        if any(
            k in blob
            for k in (
                "autodesk docs",
                "bim collaborate",
                "autodesk build",
                "autodesk takeoff",
                "construction cloud",
            )
        ):
            print(p["id"], live_unit_price(p), p.get("slug"), "|", p["name"])


if __name__ == "__main__":
    main()
