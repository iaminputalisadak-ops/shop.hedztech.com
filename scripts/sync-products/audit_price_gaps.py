#!/usr/bin/env python3
"""Find live products whose prices diverge from closest OSP sheet rows."""
from __future__ import annotations

import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import OUT_DIR, REPORTS, fetch_all_products, live_unit_price, normalize_key, write_json


def soft_score(live_name: str, sheet_norm: str) -> float:
    pn = normalize_key(live_name)
    sn = sheet_norm
    score = SequenceMatcher(None, pn, sn).ratio()
    st, lt = set(sn.split()), set(pn.split())
    if st and lt:
        score = max(score, len(st & lt) / len(st | lt))
    if sn in pn or pn in sn:
        shorter, longer = (sn, pn) if len(sn) <= len(pn) else (pn, sn)
        if len(shorter) / max(len(longer), 1) >= 0.55:
            score = max(score, 0.88)
    # token coverage of distinctive words
    skip = {"autodesk", "microsoft", "key", "for", "and", "the", "with", "in", "a", "pro", "plus"}
    st2 = {t for t in st if t not in skip and len(t) > 2}
    lt2 = {t for t in lt if t not in skip and len(t) > 2}
    if st2 and lt2:
        cov = len(st2 & lt2) / len(st2)
        if cov >= 0.8:
            score = max(score, 0.9)
    return score


def main() -> None:
    norm = json.loads((OUT_DIR / "normalized.json").read_text(encoding="utf-8"))
    dry = json.loads((OUT_DIR / "dry-run.json").read_text(encoding="utf-8"))
    sheet = [p for p in norm["products"] if p.get("price") is not None]
    matched_ids = {m["live_id"] for m in dry["matched"]}
    on_site_ids = {x["id"] for x in dry["on_site_not_in_sheet"]}

    live = fetch_all_products()
    print(f"Live={len(live)} sheet_priced={len(sheet)}")

    suspects = []
    for p in live:
        best = None
        best_score = 0.0
        for sp in sheet:
            score = soft_score(p["name"], sp["norm"])
            if score > best_score:
                best_score = score
                best = sp
        if not best or best_score < 0.82:
            continue
        lp = live_unit_price(p)
        sp_price = float(best["price"])
        if abs(lp - sp_price) < 1:
            continue
        suspects.append(
            {
                "id": p["id"],
                "slug": p.get("slug"),
                "live_name": p["name"],
                "live_price": lp,
                "sheet_name": best["name"],
                "sheet_price": sp_price,
                "sheet_row": best["sheet_row"],
                "score": round(best_score, 3),
                "was_matched_exact": p["id"] in matched_ids,
                "was_on_site_only": p["id"] in on_site_ids,
            }
        )

    suspects.sort(key=lambda x: (-x["score"], x["id"]))
    write_json(OUT_DIR / "price-gap-audit.json", {"count": len(suspects), "items": suspects})

    # Also list Autodesk live products for manual visibility
    auto = [p for p in live if "autodesk" in (p.get("name") or "").lower() or "bim" in (p.get("name") or "").lower()]
    print("\n=== LIVE Autodesk/BIM products ===")
    for p in sorted(auto, key=lambda x: x["id"]):
        print(
            f"id={p['id']} Rs.{live_unit_price(p):.0f} matched={p['id'] in matched_ids} "
            f"slug={p.get('slug')} | {p['name']}"
        )

    print(f"\nPRICE GAPS (score>=0.82, price differs): {len(suspects)}")
    for s in suspects:
        print(
            f"{s['score']:.2f} id={s['id']} matched={s['was_matched_exact']} "
            f"live={s['live_price']:.0f} sheet={s['sheet_price']:.0f}"
        )
        print(f"  LIVE : {s['live_name']}")
        print(f"  SHEET: {s['sheet_name']} (row {s['sheet_row']})")

    # Focus product 99
    p99 = next((p for p in live if p["id"] == 99), None)
    print("\n=== FOCUS id=99 ===")
    if p99:
        print(p99["name"], live_unit_price(p99), p99.get("slug"))
        print("matched_exact?", 99 in matched_ids, "on_site_only?", 99 in on_site_ids)
        ranked = sorted(
            ((soft_score(p99["name"], sp["norm"]), sp) for sp in sheet),
            key=lambda x: -x[0],
        )[:8]
        for score, sp in ranked:
            print(f"  {score:.3f} Rs.{sp['price']} | {sp['name']}")


if __name__ == "__main__":
    main()
