#!/usr/bin/env python3
"""Generate title-based product cards for products with missing/broken/cover.php images."""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from backfill_seo_images import api_json, api_upload, make_card  # noqa: E402
from common import OUT_DIR, UA, LIVE_BASE, fetch_all_products, live_unit_price, write_json  # noqa: E402


def image_needs_fix(url: str) -> str | None:
    u = (url or "").strip()
    if not u:
        return "empty"
    if "cover.php" in u:
        return "cover.php"
    try:
        req = urllib.request.Request(u, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=25) as r:
            ct = (r.headers.get("Content-Type") or "").lower()
            data = r.read(32)
            ok = data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n" or data[:4] == b"RIFF"
            if "text/html" in ct or not ok:
                return "not_image"
            return None
    except Exception as e:
        return f"fetch_error:{e.__class__.__name__}"


def main() -> None:
    live = fetch_all_products()
    targets = []
    for p in live:
        url = p.get("image_url") or ""
        reason = image_needs_fix(url)
        # Also refresh legacy /uploads/products/*.jpg cards so every product
        # gets a clear title-based Nepal TechGuard image on the reliable /uploads/img_* path.
        if reason is None and "/uploads/products/" in url:
            reason = "legacy_products_path"
        if reason:
            targets.append((p, reason))

    print(f"Live products: {len(live)}; need image fix: {len(targets)}")
    updated = 0
    errors = []
    log = []

    for i, (p, reason) in enumerate(targets, 1):
        slug = p.get("slug") or f"product-{p['id']}"
        price = live_unit_price(p)
        try:
            jpeg, _ = make_card(p["name"], price, slug)
        except Exception as e:
            errors.append({"id": p["id"], "stage": "generate", "error": str(e)})
            print(f"[{i}/{len(targets)}] GEN FAIL {p['id']} {e}")
            continue
        url = api_upload(jpeg, f"{slug}-title-card.jpg")
        if not url:
            errors.append({"id": p["id"], "stage": "upload", "name": p["name"]})
            print(f"[{i}/{len(targets)}] UPLOAD FAIL {p['id']}")
            continue
        code, resp = api_json(
            "POST",
            "/api/admin/products/update.php",
            {"id": p["id"], "image_url": url},
        )
        ok = code == 200 and resp.get("success")
        if ok:
            updated += 1
            print(f"[{i}/{len(targets)}] OK {p['id']} ({reason}) {p['name'][:50]}")
        else:
            errors.append({"id": p["id"], "stage": "update", "code": code, "resp": resp})
            print(f"[{i}/{len(targets)}] UPDATE FAIL {p['id']} {code}")
        log.append({"id": p["id"], "reason": reason, "ok": ok, "url": url, "name": p["name"]})
        time.sleep(0.1)

    summary = {"targets": len(targets), "updated": updated, "errors": errors[:30], "error_count": len(errors)}
    write_json(OUT_DIR / "fix-missing-images.json", {"summary": summary, "log": log})
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
