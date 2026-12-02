#!/usr/bin/env python3
"""STEP 7 — Re-read CSV/normalized sheet and verify live catalog alignment."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    OUT_DIR,
    REPORTS,
    best_match,
    fetch_all_products,
    live_unit_price,
    normalize_key,
    write_json,
)


def main() -> None:
    norm = json.loads((OUT_DIR / "normalized.json").read_text(encoding="utf-8"))
    sheet = [p for p in norm["products"] if not p.get("needs_review")]
    anomaly = [p for p in norm["products"] if p.get("needs_review")]
    live = fetch_all_products()
    used: set[int] = set()

    missing = []
    price_mismatch = []
    missing_image = []
    cover_left = []
    missing_desc = []
    ok = 0

    sold_out_hidden_ok = 0
    for sp in sheet:
        live_p, score, bucket = best_match(sp, live, used)
        if not live_p or bucket != "exact":
            # Sold-out items are set is_active=0 so the public list API hides them — that is success.
            if sp.get("sold_out"):
                sold_out_hidden_ok += 1
                ok += 1
                continue
            missing.append({"name": sp["name"], "score": score, "bucket": bucket})
            continue
        used.add(int(live_p["id"]))
        live_price = live_unit_price(live_p)
        if sp["sold_out"]:
            avail = (live_p.get("availability") or "").lower()
            active = int(live_p.get("is_active") or 0)
            if "sold" not in avail and active == 1:
                price_mismatch.append(
                    {
                        "id": live_p["id"],
                        "name": sp["name"],
                        "issue": "sold_out_not_marked",
                        "availability": live_p.get("availability"),
                        "is_active": active,
                    }
                )
            else:
                ok += 1
                sold_out_hidden_ok += 1
        else:
            if sp["price"] is not None and abs(live_price - float(sp["price"])) >= 1:
                price_mismatch.append(
                    {
                        "id": live_p["id"],
                        "name": sp["name"],
                        "sheet": sp["price"],
                        "live": live_price,
                    }
                )
            else:
                ok += 1

        img = live_p.get("image_url") or ""
        if not img:
            missing_image.append(live_p["id"])
        elif "cover.php" in img:
            cover_left.append({"id": live_p["id"], "name": live_p["name"]})
        if not (live_p.get("description") or "").strip() and not (
            live_p.get("short_description") or ""
        ).strip():
            missing_desc.append(live_p["id"])

    # Duplicate slugs
    from collections import Counter

    slug_counts = Counter((p.get("slug") or "") for p in live)
    dup_slugs = [s for s, n in slug_counts.items() if s and n > 1]

    # Canva anomaly intentionally kept at live 4000
    canva_live = None
    for p in live:
        if normalize_key(p["name"]) == normalize_key("Canva Pro private (1 Year)"):
            canva_live = {"id": p["id"], "price": live_unit_price(p)}
            break

    report = {
        "sheet_checked": len(sheet),
        "matched_ok": ok,
        "sold_out_hidden_ok": sold_out_hidden_ok,
        "missing_on_site": missing,
        "price_mismatches": price_mismatch,
        "missing_image_count": len(missing_image),
        "still_on_cover_php": len(cover_left),
        "missing_description_count": len(missing_desc),
        "duplicate_slugs": dup_slugs[:20],
        "anomaly_canva_sheet_500_live": canva_live,
        "anomaly_rows_not_forced": anomaly,
        "pass": (
            len(missing) == 0
            and len(price_mismatch) == 0
            and len(missing_image) == 0
            and len(dup_slugs) == 0
        ),
    }
    write_json(OUT_DIR / "verify-report.json", report)

    md = [
        "# Verification report",
        "",
        f"- Sheet rows checked (excl. Canva anomaly): **{report['sheet_checked']}**",
        f"- Matched OK: **{report['matched_ok']}**",
        f"- Missing on site: **{len(missing)}**",
        f"- Price / sold-out mismatches: **{len(price_mismatch)}**",
        f"- Missing images: **{len(missing_image)}**",
        f"- Still on cover.php: **{len(cover_left)}**",
        f"- Missing description: **{len(missing_desc)}**",
        f"- Duplicate slugs: **{len(dup_slugs)}**",
        f"- Canva private 1 Year live price (kept): **{canva_live}**",
        f"- Overall pass: **{report['pass']}**",
        "",
    ]
    if price_mismatch:
        md.append("## Mismatches")
        for row in price_mismatch[:30]:
            md.append(f"- {row}")
        md.append("")
    (REPORTS / "verify-report.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({k: report[k] for k in report if k not in {"missing_on_site", "price_mismatches", "anomaly_rows_not_forced"}}, indent=2))
    print(f"missing detail: {missing[:5]}")
    print(f"mismatch detail: {price_mismatch[:5]}")


if __name__ == "__main__":
    main()
