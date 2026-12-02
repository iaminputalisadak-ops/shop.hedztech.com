#!/usr/bin/env python3
"""
Fix legacy catalog products that were NOT exact-matched to the OSP sheet
(because newer sync created parallel products with different titles),
but clearly correspond to a priced sheet row.

Includes https://shop.hedztech.com/product/autodesk-bim-collaborate-1y (id 99).
"""
from __future__ import annotations

import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import LIVE_BASE, OUT_DIR, REPORTS, UA, fetch_all_products, live_unit_price, write_json

TOKEN = "sheet-sync-token-20261202"

# Explicit high-confidence remaps: live_id -> sheet NPR price + reason
ORPHAN_FIXES = [
    {
        "id": 99,
        "sheet_price": 50000,
        "reason": "Sheet row 121 Commercial Forma Design Collaboration (BIM Collaborate Pro) 1 year = NPR 50,000; blank 'Autodesk BIM Collaborate Pro' row has no price",
    },
    {
        "id": 97,
        "sheet_price": 50000,
        "reason": "Sheet row 119 Commercial AutoCAD 1 Year = NPR 50,000",
    },
    {
        "id": 100,
        "sheet_price": 100000,
        "reason": "Sheet row 122 Commercial PDMC 1 year = NPR 100,000",
    },
    {
        "id": 101,
        "sheet_price": 100000,
        "reason": "Sheet row 123 Commercial AEC 1 year = NPR 100,000",
    },
    {
        "id": 105,
        "sheet_price": 2000,
        "reason": "Sheet Autodesk One edu Software 1 Year = NPR 2,000",
    },
    {
        "id": 107,
        "sheet_price": 7500,
        "reason": "Sheet AEC edu 1 year = NPR 7,500",
    },
    {
        "id": 108,
        "sheet_price": 12000,
        "reason": "Sheet AEC edu 3 years = NPR 12,000",
    },
    {
        "id": 109,
        "sheet_price": 7000,
        "reason": "Sheet PDM edu 1 Year = NPR 7,000",
    },
    {
        "id": 110,
        "sheet_price": 12000,
        "reason": "Sheet PDM edu 3 Year = NPR 12,000",
    },
    {
        "id": 112,
        "sheet_price": 12000,
        "reason": "Sheet Autodesk All 40 edu apps 3 Year = NPR 12,000",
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


def main() -> None:
    live = {int(p["id"]): p for p in fetch_all_products()}
    log = []
    updated = 0
    errors = []

    for fix in ORPHAN_FIXES:
        p = live.get(fix["id"])
        if not p:
            errors.append({"id": fix["id"], "error": "not_in_active_catalog"})
            print(f"MISSING id={fix['id']}")
            continue
        old = live_unit_price(p)
        new = float(fix["sheet_price"])
        if abs(old - new) < 1:
            log.append(
                {
                    "id": fix["id"],
                    "slug": p.get("slug"),
                    "name": p["name"],
                    "old_price": old,
                    "new_price": new,
                    "action": "already_ok",
                    "ok": True,
                }
            )
            print(f"SKIP already ok id={fix['id']} Rs.{old:.0f}")
            continue

        variants = p.get("variants") or []
        vname = (variants[0].get("name") if variants else None) or "Standard"
        vsku = (variants[0].get("sku") if variants else None) or None
        payload = {
            "id": fix["id"],
            "price_min": new,
            "price_max": new,
            # clear stale compare-at that would undercut/conflict with new price
            "original_price": "",
            "discount_percent": 0,
            "variants": [
                {
                    "name": vname,
                    "price": new,
                    "original_price": "",
                    "stock": 100,
                    "sku": vsku,
                }
            ],
        }
        code, resp = api_json("POST", "/api/admin/products/update.php", payload)
        ok = code == 200 and resp.get("success")
        row = {
            "id": fix["id"],
            "slug": p.get("slug"),
            "name": p["name"],
            "old_price": old,
            "new_price": new,
            "action": "orphan_price_fix",
            "reason": fix["reason"],
            "ok": ok,
            "http": code,
        }
        log.append(row)
        if ok:
            updated += 1
            print(f"OK id={fix['id']} {old:.0f} -> {new:.0f} | {p['name'][:60]}")
        else:
            errors.append({"id": fix["id"], "code": code, "resp": resp})
            print(f"FAIL id={fix['id']} {code} {resp}")
        time.sleep(0.1)

    REPORTS.mkdir(parents=True, exist_ok=True)
    csv_path = REPORTS / "orphan-price-fixes.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        fields = ["id", "slug", "name", "old_price", "new_price", "action", "reason", "ok", "http"]
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(log)

    # Append to price-changes.csv
    price_path = REPORTS / "price-changes.csv"
    with price_path.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        for row in log:
            if row.get("action") == "orphan_price_fix" and row.get("ok"):
                w.writerow(
                    [
                        row["id"],
                        row.get("slug"),
                        row["name"],
                        row["old_price"],
                        row["new_price"],
                        "orphan_price_fix",
                        True,
                        row.get("http"),
                    ]
                )

    summary = {"updated": updated, "errors": errors, "log": log}
    write_json(OUT_DIR / "orphan-fix-summary.json", summary)
    print(json.dumps({"updated": updated, "error_count": len(errors)}, indent=2))
    print(f"Wrote {csv_path}")


if __name__ == "__main__":
    main()
