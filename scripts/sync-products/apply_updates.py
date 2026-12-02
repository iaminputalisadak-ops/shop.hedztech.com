#!/usr/bin/env python3
"""STEP 3 — Apply safe catalog updates from dry-run (sold-out only). Idempotent."""
from __future__ import annotations

import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import LIVE_BASE, OUT_DIR, REPORTS, UA, write_json  # noqa: E402

TOKEN = "sheet-sync-token-20261202"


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
    dry = json.loads((OUT_DIR / "dry-run.json").read_text(encoding="utf-8"))
    # Best path: only sold-out status updates; skip Canva anomaly; no NEW creates
    targets = [m for m in dry["matched"] if m.get("sold_out") and m.get("changed") == "yes"]
    print(f"Sold-out updates to apply: {len(targets)}")

    log_rows = []
    updated = 0
    errors = []

    for m in targets:
        payload = {
            "id": m["live_id"],
            "availability": "Sold Out",
            "is_active": 0,
            # keep price fields at 0 for sold-out; do not send variants (avoids index remap bugs)
            "price_min": 0,
            "price_max": 0,
        }
        code, resp = api_json("POST", "/api/admin/products/update.php", payload)
        ok = code == 200 and resp.get("success")
        log_rows.append(
            {
                "id": m["live_id"],
                "slug": m.get("live_slug"),
                "name": m["live_name"],
                "old_price": m["old_price"],
                "new_price": m["new_price"],
                "action": "mark_sold_out",
                "ok": ok,
                "http": code,
            }
        )
        if ok:
            updated += 1
            print(f"  OK {m['live_id']} {m['live_name'][:60]}")
        else:
            errors.append({"id": m["live_id"], "code": code, "resp": resp})
            print(f"  FAIL {m['live_id']} {code} {resp}")
        time.sleep(0.08)

    REPORTS.mkdir(parents=True, exist_ok=True)
    csv_path = REPORTS / "price-changes.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["id", "slug", "name", "old_price", "new_price", "action", "ok", "http"],
        )
        w.writeheader()
        w.writerows(log_rows)

    summary = {
        "updated": updated,
        "errors": errors,
        "skipped_canva_keep_live_4000": True,
        "new_created": 0,
        "note": "Only sold-out availability/is_active updates; Canva private 1 Year left at Rs. 4000",
    }
    write_json(OUT_DIR / "apply-summary.json", summary)
    print(json.dumps(summary, indent=2))
    print(f"Wrote {csv_path}")


if __name__ == "__main__":
    main()
