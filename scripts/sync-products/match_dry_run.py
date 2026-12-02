#!/usr/bin/env python3
"""STEP 2 — Match normalized sheet against live catalog; write dry-run reports. No writes."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    OUT_DIR,
    REPORTS,
    best_match,
    fetch_all_products,
    fetch_categories,
    live_unit_price,
    write_json,
)


def load_normalized() -> dict:
    path = OUT_DIR / "normalized.json"
    if not path.exists():
        raise SystemExit("Run normalize.py first — missing out/normalized.json")
    return json.loads(path.read_text(encoding="utf-8"))


def run() -> dict:
    norm = load_normalized()
    sheet = norm["products"]
    print(f"Normalized products: {len(sheet)}")

    cats = fetch_categories()
    cats_by_slug = {c["slug"]: c for c in cats}
    print(f"Live categories: {len(cats)}")

    live = fetch_all_products()
    print(f"Live products: {len(live)}")

    used: set[int] = set()
    matched: list[dict] = []
    new_items: list[dict] = []
    ambiguous: list[dict] = []

    for sp in sheet:
        # Price anomalies always go to ambiguous — do not auto-apply
        if sp.get("needs_review"):
            live_p, score, bucket = best_match(sp, live, used)
            ambiguous.append(
                {
                    "sheet_row": sp["sheet_row"],
                    "sheet_name": sp["name"],
                    "sheet_price": sp["price"],
                    "suggested_price": sp.get("suggested_price"),
                    "live_id": live_p["id"] if live_p else None,
                    "live_name": live_p["name"] if live_p else None,
                    "live_price": live_unit_price(live_p) if live_p else None,
                    "score": round(score, 3),
                    "reason": sp.get("review_reason") or "needs_review",
                }
            )
            if live_p:
                used.add(int(live_p["id"]))
            continue

        live_p, score, bucket = best_match(sp, live, used)

        if bucket == "ambiguous":
            ambiguous.append(
                {
                    "sheet_row": sp["sheet_row"],
                    "sheet_name": sp["name"],
                    "sheet_price": sp["price"],
                    "live_id": live_p["id"] if live_p else None,
                    "live_name": live_p["name"] if live_p else None,
                    "live_price": live_unit_price(live_p) if live_p else None,
                    "score": round(score, 3),
                    "reason": f"fuzzy_match_{score:.3f}_below_auto_threshold",
                }
            )
            # Do not mark used — leave live product available for better exact match
            continue

        if live_p and bucket == "exact":
            used.add(int(live_p["id"]))
            old_price = live_unit_price(live_p)
            new_price = sp["price"]
            changed = False
            if sp["sold_out"]:
                changed = "sold" not in (live_p.get("availability") or "").lower()
            elif new_price is not None:
                changed = abs(old_price - float(new_price)) >= 1
            matched.append(
                {
                    "sheet_row": sp["sheet_row"],
                    "sheet_name": sp["name"],
                    "live_id": live_p["id"],
                    "live_slug": live_p.get("slug"),
                    "live_name": live_p["name"],
                    "old_price": old_price,
                    "new_price": new_price if not sp["sold_out"] else None,
                    "sold_out": sp["sold_out"],
                    "changed": "yes" if changed else "no",
                    "score": round(score, 3),
                    "category_slug": sp["category_slug"],
                    "category_id": (cats_by_slug.get(sp["category_slug"]) or {}).get("id"),
                }
            )
        else:
            cat = cats_by_slug.get(sp["category_slug"])
            new_items.append(
                {
                    "sheet_row": sp["sheet_row"],
                    "name": sp["name"],
                    "slug": sp["slug"],
                    "price": sp["price"],
                    "sold_out": sp["sold_out"],
                    "family": sp["family"],
                    "category_slug": sp["category_slug"],
                    "category_id": cat["id"] if cat else None,
                    "category_exists": bool(cat),
                    "warranty": sp["warranty"],
                    "hot": sp["hot"],
                    "best_fuzzy_score": round(score, 3),
                }
            )

    on_site_not_in_sheet = [
        {
            "id": p["id"],
            "name": p["name"],
            "slug": p.get("slug"),
            "price": live_unit_price(p),
            "category_slug": p.get("category_slug"),
        }
        for p in live
        if int(p["id"]) not in used
    ]

    summary = {
        "sheet_products": len(sheet),
        "live_products": len(live),
        "matched": len(matched),
        "matched_price_changed": sum(1 for m in matched if m["changed"] == "yes"),
        "matched_price_same": sum(1 for m in matched if m["changed"] == "no"),
        "new": len(new_items),
        "ambiguous": len(ambiguous),
        "on_site_not_in_sheet": len(on_site_not_in_sheet),
        "skipped_in_normalize": norm["counts"]["skipped"],
        "new_categories": norm.get("new_categories") or [],
    }

    return {
        "summary": summary,
        "matched": matched,
        "new": new_items,
        "ambiguous": ambiguous,
        "on_site_not_in_sheet": on_site_not_in_sheet,
        "normalize_skipped": norm.get("skipped") or [],
        "anomalies": norm.get("anomalies") or [],
    }


def write_reports(result: dict) -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    write_json(OUT_DIR / "dry-run.json", result)

    # CSV
    csv_path = REPORTS / "sync-dry-run.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["section", "sheet_row", "sheet_name", "live_id", "live_name", "old_price", "new_price", "changed", "score", "notes"])
        for m in result["matched"]:
            w.writerow(
                [
                    "MATCHED",
                    m["sheet_row"],
                    m["sheet_name"],
                    m["live_id"],
                    m["live_name"],
                    m["old_price"],
                    m["new_price"],
                    m["changed"],
                    m["score"],
                    "sold_out" if m["sold_out"] else "",
                ]
            )
        for n in result["new"]:
            w.writerow(
                [
                    "NEW",
                    n["sheet_row"],
                    n["name"],
                    "",
                    "",
                    "",
                    n["price"],
                    "create",
                    n["best_fuzzy_score"],
                    n["category_slug"],
                ]
            )
        for a in result["ambiguous"]:
            w.writerow(
                [
                    "AMBIGUOUS",
                    a["sheet_row"],
                    a["sheet_name"],
                    a.get("live_id") or "",
                    a.get("live_name") or "",
                    a.get("live_price") or "",
                    a.get("sheet_price") or "",
                    "review",
                    a.get("score") or "",
                    a.get("reason") or "",
                ]
            )
        for p in result["on_site_not_in_sheet"]:
            w.writerow(
                [
                    "ON_SITE_NOT_IN_SHEET",
                    "",
                    "",
                    p["id"],
                    p["name"],
                    p["price"],
                    "",
                    "keep",
                    "",
                    p.get("category_slug") or "",
                ]
            )

    # Markdown
    s = result["summary"]
    lines = [
        "# OSP price sync — dry run",
        "",
        "No catalog writes were performed.",
        "",
        "## Summary",
        "",
        f"| Metric | Count |",
        f"|--------|------:|",
        f"| Sheet products (normalized) | {s['sheet_products']} |",
        f"| Live products | {s['live_products']} |",
        f"| MATCHED | {s['matched']} |",
        f"| — price will change | {s['matched_price_changed']} |",
        f"| — price already correct | {s['matched_price_same']} |",
        f"| NEW (to create) | {s['new']} |",
        f"| AMBIGUOUS (no auto-apply) | {s['ambiguous']} |",
        f"| ON SITE BUT NOT IN SHEET (keep) | {s['on_site_not_in_sheet']} |",
        f"| Skipped in normalize | {s['skipped_in_normalize']} |",
        "",
        "## 1. MATCHED (price changes only shown first)",
        "",
        "| Live ID | Sheet name | Old | New | Changed |",
        "|--------:|------------|----:|----:|---------|",
    ]
    changed = [m for m in result["matched"] if m["changed"] == "yes"]
    unchanged = [m for m in result["matched"] if m["changed"] == "no"]
    for m in changed:
        lines.append(
            f"| {m['live_id']} | {m['sheet_name']} | {m['old_price']} | {m['new_price']} | yes |"
        )
    lines.append("")
    lines.append(f"_Plus {len(unchanged)} matched products already at sheet price._")
    lines.append("")
    lines.append("## 2. NEW")
    lines.append("")
    lines.append("| Sheet row | Name | Price | Category |")
    lines.append("|----------:|------|------:|----------|")
    for n in result["new"]:
        price = "sold out" if n["sold_out"] else n["price"]
        lines.append(f"| {n['sheet_row']} | {n['name']} | {price} | {n['category_slug']} |")
    lines.append("")
    lines.append("## 3. AMBIGUOUS")
    lines.append("")
    lines.append("| Sheet row | Sheet name | Sheet price | Live candidate | Score | Reason |")
    lines.append("|----------:|------------|------------:|----------------|------:|--------|")
    for a in result["ambiguous"]:
        lines.append(
            f"| {a['sheet_row']} | {a['sheet_name']} | {a.get('sheet_price')} | "
            f"{a.get('live_name') or '—'} | {a.get('score')} | {a.get('reason')} |"
        )
    lines.append("")
    lines.append("## 4. ON SITE BUT NOT IN SHEET")
    lines.append("")
    lines.append("Listed only — will **not** be deleted or hidden.")
    lines.append("")
    lines.append("| ID | Name | Price | Category |")
    lines.append("|---:|------|------:|----------|")
    for p in result["on_site_not_in_sheet"][:80]:
        lines.append(
            f"| {p['id']} | {p['name']} | {p['price']} | {p.get('category_slug') or ''} |"
        )
    if len(result["on_site_not_in_sheet"]) > 80:
        lines.append("")
        lines.append(f"_…and {len(result['on_site_not_in_sheet']) - 80} more (see CSV)._")
    lines.append("")
    lines.append("## Next step")
    lines.append("")
    lines.append("Reply to approve applying MATCHED price updates and creating NEW products.")
    lines.append("AMBIGUOUS rows stay untouched until you resolve them.")
    lines.append("")

    md_path = REPORTS / "sync-dry-run.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {csv_path}")
    print(f"Wrote {md_path}")


def main() -> None:
    result = run()
    write_reports(result)
    print("\n=== DRY-RUN SUMMARY (stop here) ===")
    for k, v in result["summary"].items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
