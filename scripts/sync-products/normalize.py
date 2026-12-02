#!/usr/bin/env python3
"""STEP 1 — Normalize data/osp-price-list.csv into out/normalized.json."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    CSV_PATH,
    DURATION_PRODUCT_FAMILIES,
    OUT_DIR,
    PRICE_ANOMALIES,
    SECTION_FAMILIES,
    clean_name,
    expand_duration,
    is_duration_only,
    map_category_slug,
    normalize_key,
    parse_price,
    read_csv_rows,
    slugify,
    write_json,
)


def normalize_sheet(path: Path = CSV_PATH) -> dict:
    rows = read_csv_rows(path)
    products: list[dict] = []
    skipped: list[dict] = []
    anomalies: list[dict] = []
    seen: set[str] = set()
    family = ""
    family_product = ""
    new_categories: list[str] = []

    for i, row in enumerate(rows):
        while len(row) < 5:
            row.append("")
        col0, col1, col2, col3, col4 = [c.strip() for c in row[:5]]
        sheet_row = i + 1

        if not any([col0, col1, col2, col3, col4]):
            continue

        blob = f"{col0} {col1} {col2}".lower()
        if "original software" in blob:
            skipped.append({"sheet_row": sheet_row, "reason": "title_row", "raw": row[:5]})
            continue
        if col0.lower() == "digital family" and "digital products" in col1.lower():
            skipped.append({"sheet_row": sheet_row, "reason": "column_header", "raw": row[:5]})
            continue

        if col0:
            fam_key = clean_name(col0).lower()
            if fam_key == "crack" or fam_key.startswith("crack"):
                family = "__SKIP_CRACK__"
                family_product = ""
                skipped.append(
                    {
                        "sheet_row": sheet_row,
                        "reason": "crack_family_excluded",
                        "family": col0,
                        "raw": row[:5],
                    }
                )
                continue
            family = col0
            family_product = ""

        if family == "__SKIP_CRACK__":
            skipped.append(
                {
                    "sheet_row": sheet_row,
                    "reason": "crack_family_excluded",
                    "name": col1,
                    "raw": row[:5],
                }
            )
            continue

        name_raw = col1
        if not name_raw:
            skipped.append({"sheet_row": sheet_row, "reason": "empty_name", "raw": row[:5]})
            continue

        fam_key = clean_name(family).lower()
        if is_duration_only(name_raw):
            base = family_product or family
            if fam_key in SECTION_FAMILIES and not family_product:
                if fam_key in DURATION_PRODUCT_FAMILIES or "turnitin" in fam_key:
                    name = expand_duration(family, name_raw)
                else:
                    skipped.append(
                        {
                            "sheet_row": sheet_row,
                            "reason": "duration_without_product_base",
                            "family": family,
                            "raw": row[:5],
                        }
                    )
                    continue
            else:
                name = expand_duration(base, name_raw)
        else:
            name = clean_name(name_raw)
            family_product = name

        price, price_status = parse_price(col2)
        warranty = clean_name(col3)
        tag = clean_name(col4)
        hot = "hot" in " ".join(row).lower() or "🔥" in " ".join(row)

        # Incomplete Autodesk / V-Ray lines without price
        if price is None and price_status == "blank":
            skipped.append(
                {
                    "sheet_row": sheet_row,
                    "reason": "blank_price",
                    "family": clean_name(family),
                    "name": name,
                    "raw": row[:5],
                }
            )
            continue

        key = normalize_key(name)
        if key in seen:
            skipped.append(
                {
                    "sheet_row": sheet_row,
                    "reason": "duplicate_of_earlier_row",
                    "name": name,
                    "price": price,
                }
            )
            continue
        seen.add(key)

        category_slug, is_new_cat = map_category_slug(family)
        if is_new_cat and category_slug not in new_categories:
            new_categories.append(category_slug)

        anomaly_key = (fam_key, clean_name(name_raw).lower() if is_duration_only(name_raw) else key)
        # Also check duration-expanded form
        anomaly = None
        for (af, an), meta in PRICE_ANOMALIES.items():
            if fam_key == af and (an in key or an == clean_name(name_raw).lower()):
                anomaly = meta
                break

        record = {
            "sheet_row": sheet_row,
            "family": clean_name(family),
            "name": name,
            "slug": slugify(name),
            "norm": key,
            "price": price,
            "price_status": price_status,
            "sold_out": price_status == "sold_out",
            "warranty": warranty,
            "tag": tag,
            "hot": hot,
            "category_slug": category_slug,
            "attributes": {
                "edition": None,
                "duration": None,
                "platform": None,
                "license_type": None,
                "pcs_or_users": None,
            },
        }

        # Light attribute extraction for matching (not inventing specs)
        low = key
        for token in ("retail", "oem", "mak", "bind", "volume", "subscription"):
            if token in low:
                record["attributes"]["license_type"] = token
                break
        if "mac" in low and "mak" not in low:
            record["attributes"]["platform"] = "mac"
        elif "win" in low or "windows" in low or "pc" in low:
            record["attributes"]["platform"] = "win"
        m_dur = None
        import re

        m_dur = re.search(r"\b(\d+)\s*(month|months|year|years|day|days)\b", low)
        if m_dur:
            record["attributes"]["duration"] = f"{m_dur.group(1)} {m_dur.group(2)}"
        m_pc = re.search(r"\b(\d+)\s*(pc|pcs|users?|devices?)\b", low)
        if m_pc:
            record["attributes"]["pcs_or_users"] = f"{m_pc.group(1)} {m_pc.group(2)}"

        if anomaly and price is not None:
            record["needs_review"] = True
            record["review_reason"] = anomaly["reason"]
            record["suggested_price"] = anomaly.get("suggested_price")
            anomalies.append(
                {
                    "sheet_row": sheet_row,
                    "name": name,
                    "sheet_price": price,
                    "reason": anomaly["reason"],
                    "suggested_price": anomaly.get("suggested_price"),
                }
            )

        products.append(record)

    # Category inventory used
    categories_used = sorted({p["category_slug"] for p in products})

    return {
        "source": str(path.relative_to(path.parents[1]) if path.is_absolute() else path),
        "source_note": "Exported from Google Sheet OSP Price List (gid=0); identical to ref-products.csv",
        "column_assumptions": {
            "col0": "Digital Family / section header (carry-forward)",
            "col1": "Product name OR duration-only (1 Months / 1 Year) under a product family",
            "col2": "Selling Price NPR (or 'sold out')",
            "col3": "Warranty / activation note",
            "col4": "Optional tag (Hot Sale)",
        },
        "counts": {
            "csv_rows": len(rows),
            "products": len(products),
            "with_price": sum(1 for p in products if p["price"] is not None),
            "sold_out": sum(1 for p in products if p["sold_out"]),
            "skipped": len(skipped),
            "anomalies": len(anomalies),
            "categories_used": len(categories_used),
            "new_categories": len(new_categories),
        },
        "categories_used": categories_used,
        "new_categories": new_categories,
        "anomalies": anomalies,
        "skipped": skipped,
        "products": products,
    }


def main() -> None:
    if not CSV_PATH.exists():
        raise SystemExit(f"Missing CSV: {CSV_PATH}")
    data = normalize_sheet(CSV_PATH)
    out = OUT_DIR / "normalized.json"
    write_json(out, data)
    print(f"Wrote {out}")
    print(json_counts := data["counts"])
    for k, v in json_counts.items():
        print(f"  {k}: {v}")
    if data["anomalies"]:
        print("Anomalies flagged (not auto-corrected):")
        for a in data["anomalies"]:
            print(f"  - row {a['sheet_row']}: {a['name']} @ {a['sheet_price']} — {a['reason']}")
    if data["new_categories"]:
        print("New categories that would be created:", data["new_categories"])
    else:
        print("No new categories — all mapped to existing slugs.")


if __name__ == "__main__":
    main()
