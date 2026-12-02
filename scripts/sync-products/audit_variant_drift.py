#!/usr/bin/env python3
"""Check matched sheet products for price_min vs variant price drift, and Autodesk orphans."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import OUT_DIR, fetch_all_products, live_unit_price, normalize_key


def main() -> None:
    dry = json.loads((OUT_DIR / "dry-run.json").read_text(encoding="utf-8"))
    norm = json.loads((OUT_DIR / "normalized.json").read_text(encoding="utf-8"))
    sheet_by_norm = {p["norm"]: p for p in norm["products"] if p.get("price") is not None}
    live = {int(p["id"]): p for p in fetch_all_products()}

    drift = []
    for m in dry["matched"]:
        if m.get("sold_out"):
            continue
        p = live.get(m["live_id"])
        if not p:
            continue
        sp = float(m["new_price"] or 0)
        pmin = float(p.get("price_min") or 0)
        variants = p.get("variants") or []
        vprices = [float(v.get("price") or 0) for v in variants]
        display = live_unit_price(p)
        if abs(display - sp) >= 1 or any(abs(v - sp) >= 1 for v in vprices) or abs(pmin - sp) >= 1:
            drift.append(
                {
                    "id": p["id"],
                    "name": p["name"],
                    "sheet": sp,
                    "price_min": pmin,
                    "variants": vprices,
                    "display": display,
                }
            )

    print(f"Matched products with price drift vs sheet: {len(drift)}")
    for d in drift[:40]:
        print(d)

    # High-confidence orphan remaps (old catalog titles -> sheet commercial rows)
    orphans = [
        (97, "commercial autocad 1 year", "Autodesk AutoCAD commercial 1 Year"),
        (99, "commercial forma design collaboration bim collaborate pro 1 year", "Autodesk BIM Collaborate Pro 1 Year"),
        (100, "commercial product design manufacturing pdmc commercial 1 year", "Autodesk PDMD Package 1 Year"),
        (101, "commercial architecture engineering construction collection aec commercial 1 year", "Autodesk AEC Package 1 Year"),
        (112, "autodesk all 40 edu apps 3 year", "Autodesk All 40 apps Edu 3 Year"),
        (107, "autodesk architecture engineering construction collection aec edu 1 year", "Autodesk AEC edu Collection 1 Year"),
        (108, "autodesk architecture engineering construction collection aec edu 3 years", "Autodesk AEC Collection edu 3 Years"),
        (109, "autodesk product design and manufacturing collection edu 13 apps included 1 year", "Autodesk PDM Edu Collection 1 Year"),
        (110, "autodesk product design and manufacturing collection edu 13 apps included 3 year", "Autodesk PDM Edu Collection 3 Year"),
        (105, "autodesk one edu software 1 year inventor professional maya civil 3d revit autocad lt etc", "Autodesk One Software Edu 1 Year"),
    ]
    print("\nProposed orphan Autodesk remaps:")
    for pid, sheet_norm, label in orphans:
        p = live.get(pid)
        sp = sheet_by_norm.get(normalize_key(sheet_norm.replace(" bim ", " ")))
        # try direct
        if not sp:
            for k, v in sheet_by_norm.items():
                if normalize_key(sheet_norm) == k or sheet_norm in k or k in sheet_norm:
                    sp = v
                    break
        # fuzzy from norm products
        if not sp:
            target = normalize_key(sheet_norm)
            best = None
            best_s = 0
            for v in sheet_by_norm.values():
                from difflib import SequenceMatcher

                s = SequenceMatcher(None, target, v["norm"]).ratio()
                if s > best_s:
                    best_s = s
                    best = v
            sp = best if best_s >= 0.7 else None
        if not p:
            print(f"  missing live {pid}")
            continue
        print(
            f"  id={pid} live={live_unit_price(p):.0f} -> sheet={sp['price'] if sp else '?'} "
            f"| {p['name'][:50]} <= {(sp['name'] if sp else '?')[:50]}"
        )


if __name__ == "__main__":
    main()
