#!/usr/bin/env python3
"""
Generate unique per-product SEO strategies for the live catalog.
Uses product attributes (category, license type, duration, PCs, year, price)
plus deterministic variation pools so titles/descriptions/FAQs are not
name-swapped templates.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, fetch_all_products, live_unit_price, normalize_key, write_json  # noqa: E402

OUT_PUBLIC = ROOT / "frontend" / "public" / "product-seo.json"
OUT_SRC = ROOT / "frontend" / "src" / "data" / "product-seo.json"
OUT_REPORT = ROOT / "reports" / "product-seo-inventory.md"
OUT_TABLE = ROOT / "reports" / "product-seo-table.csv"


def hpick(seed: str, options: list[str]) -> str:
    digest = hashlib.sha1(seed.encode("utf-8")).hexdigest()
    idx = int(digest[:8], 16) % len(options)
    return options[idx]


def extract_attrs(name: str, category_slug: str) -> dict:
    n = normalize_key(name)
    license_type = None
    for token in ("retail", "oem", "mak", "bind", "volume", "subscription", "edu", "enterprise"):
        if token in n:
            license_type = token
            break
    duration = None
    m = re.search(r"\b(\d+)\s*(month|months|year|years|day|days)\b", n)
    if m:
        duration = f"{m.group(1)} {m.group(2)}"
    elif "lifetime" in n or "lifelong" in n:
        duration = "lifetime"
    pcs = None
    m = re.search(r"\b(\d+)\s*(pc|pcs|users?|devices?|screens?)\b", n)
    if m:
        pcs = f"{m.group(1)} {m.group(2)}"
    year = None
    ys = re.findall(r"\b(20\d{2})\b", n)
    if ys:
        year = ys[-1]
    platform = None
    if "mac" in n and "mak" not in n:
        platform = "Mac"
    elif "win" in n or "windows" in n or "pc" in n:
        platform = "Windows"
    return {
        "license_type": license_type,
        "duration": duration,
        "pcs": pcs,
        "year": year,
        "platform": platform,
        "category_slug": category_slug or "",
        "norm": n,
    }


def intent_for(attrs: dict, price: float) -> str:
    if attrs["license_type"] in {"subscription"} or (attrs["duration"] and "month" in (attrs["duration"] or "")):
        return "commercial investigation"
    if price and price >= 20000:
        return "commercial investigation"
    return "transactional"


def primary_keyword(name: str, attrs: dict, cat: str) -> str:
    base = name
    # Prefer shorter commercial query
    short = re.sub(r"[🔥]+", "", name).strip()
    short = re.sub(r"\s+", " ", short)
    if len(short) > 48:
        # keep distinctive tokens
        parts = short.split()
        short = " ".join(parts[:8])
    options = [
        f"{short} price in Nepal",
        f"buy {short} Nepal",
        f"{short} license key Nepal",
        f"{short} Kathmandu",
    ]
    if attrs["license_type"]:
        options.append(f"{short} {attrs['license_type']} Nepal")
    if "windows" in (cat or "") or "windows" in attrs["norm"]:
        options.append(f"{short} activation key Nepal")
    if "office" in attrs["norm"] or "microsoft 365" in attrs["norm"]:
        options.append(f"{short} NPR Nepal")
    chosen = hpick(attrs["norm"] + "|pk", options)
    # Keep primary keywords product-distinct even when names are near-duplicates
    return chosen


def build_seo(p: dict) -> dict:
    name = p["name"]
    cat = p.get("category_slug") or ""
    cat_name = p.get("category_name") or "software"
    price = live_unit_price(p)
    attrs = extract_attrs(name, cat)
    seed = f"{p['id']}|{attrs['norm']}"
    intent = intent_for(attrs, price)
    pk = primary_keyword(name, attrs, cat)

    secondary = []
    for opt in [
        f"genuine {name} Nepal",
        f"{cat_name} license key Nepal",
        f"{name} WhatsApp delivery",
        f"{name} activation support Kathmandu",
    ]:
        if opt.lower() not in pk.lower():
            secondary.append(opt)
    if attrs["pcs"]:
        secondary.append(f"{name} {attrs['pcs']}")
    if attrs["year"]:
        secondary.append(f"{name} {attrs['year']} Nepal")
    secondary = secondary[:5]

    long_tail = []
    if attrs["license_type"] == "oem":
        long_tail.append(f"difference retail vs oem for {name}")
    if attrs["license_type"] == "mak":
        long_tail.append(f"{name} volume activation Nepal")
    if attrs["duration"]:
        long_tail.append(f"{name} {attrs['duration']} price NPR")
    long_tail.append(f"where to buy {name} in Kathmandu")
    long_tail = long_tail[:4]

    price_txt = f"Rs. {int(price):,}" if price and price > 0 else "competitive NPR pricing"

    # Unique title patterns (product title itself is NOT forced into every pattern the same way)
    title_opts = [
        f"{name} in Nepal – {price_txt}",
        f"{name} Key | Instant Delivery Nepal",
        f"Buy {name} Online in Kathmandu",
        f"{name} – Genuine License (NPR)",
        f"{cat_name}: {name} Price Nepal",
        f"{name} Activation Key for Nepal Users",
        f"Genuine {name} | Nepal TechGuard",
    ]
    if attrs["license_type"] == "retail":
        title_opts.append(f"{name} Retail License Nepal")
    if attrs["license_type"] == "oem":
        title_opts.append(f"{name} OEM Key Price Nepal")
    if attrs["pcs"]:
        title_opts.append(f"{name} ({attrs['pcs']}) Nepal Price")
    seo_title = hpick(seed + "|title", title_opts)
    if len(seo_title) > 60:
        seo_title = seo_title[:57].rstrip(" -|") + "…"

    # Unique meta descriptions — vary sentence structure
    who = hpick(
        seed + "|who",
        [
            "students and offices in Kathmandu",
            "Nepal PC buyers needing instant delivery",
            "IT shops and freelancers across Nepal",
            "home users activating software the same day",
            "businesses that prefer NPR payment options",
        ],
    )
    benefit = hpick(
        seed + "|benefit",
        [
            "WhatsApp, SMS and email delivery after payment",
            "activation guidance from Nepal TechGuard support",
            "clear license terms before you buy",
            "local payment options including eSewa and Khalti",
            "fast digital delivery without courier delays",
        ],
    )
    angle = hpick(
        seed + "|angle",
        [
            f"Looking for {name}? Listed at {price_txt} for {who}.",
            f"{name} is available online in Nepal at {price_txt}.",
            f"Order {name} from Nepal TechGuard — {price_txt}.",
            f"Get a genuine {name} key with {benefit}.",
            f"Shop {name} for {who}; current price {price_txt}.",
        ],
    )
    closer = hpick(
        seed + "|closer",
        [
            f"Includes {benefit}.",
            f"Built for {who}.",
            f"License notes: {attrs['license_type'] or 'as listed'}{(' · ' + attrs['duration']) if attrs['duration'] else ''}.",
            f"Pay in NPR and receive your key digitally.",
            f"Category: {cat_name}. Support available on WhatsApp.",
        ],
    )
    meta = f"{angle} {closer}".strip()
    meta = re.sub(r"\s+", " ", meta)
    if len(meta) > 160:
        meta = meta[:157].rstrip() + "…"
    if len(meta) < 120:
        meta = (meta + f" Genuine software license keys in Nepal.").strip()
        meta = meta[:160]

    h1 = hpick(
        seed + "|h1",
        [
            name,
            f"{name} – Buy in Nepal",
            f"Genuine {name}",
            f"{name} License Key",
        ],
    )

    # Unique intro paragraphs
    intro = hpick(
        seed + "|intro",
        [
            f"{name} is listed under {cat_name} at Nepal TechGuard for buyers in Nepal who want digital delivery after NPR payment. Current listed price: {price_txt}.",
            f"This page covers {name} for customers shopping software license keys in Kathmandu and across Nepal. Price shown: {price_txt}. Delivery is digital via WhatsApp, SMS and email.",
            f"Nepal TechGuard sells {name} as a digital license product in the {cat_name} category. Check the variant/price on this page ({price_txt}) before checkout.",
            f"If you need {name} with local support, this product page summarises pricing ({price_txt}), delivery method and activation help available from our Nepal team.",
        ],
    )
    if attrs["license_type"] or attrs["pcs"] or attrs["duration"]:
        bits = []
        if attrs["license_type"]:
            bits.append(f"license type noted as {attrs['license_type'].upper()}")
        if attrs["pcs"]:
            bits.append(f"device/user count {attrs['pcs']}")
        if attrs["duration"]:
            bits.append(f"term {attrs['duration']}")
        if attrs["platform"]:
            bits.append(f"platform focus {attrs['platform']}")
        intro += " Product naming indicates " + ", ".join(bits) + "."

    usps = []
    usps.append(f"Listed price {price_txt} in NPR")
    usps.append("Digital delivery after payment verification")
    usps.append("Activation support via WhatsApp")
    if attrs["license_type"]:
        usps.append(f"Sold as {attrs['license_type'].upper()} style listing per product title")
    if cat_name:
        usps.append(f"Filed under {cat_name}")
    # vary order
    if int(hashlib.sha1((seed + "|usp").encode()).hexdigest()[:2], 16) % 2:
        usps = list(reversed(usps))

    # Product-specific FAQs (not identical across catalog)
    faq_pool = []
    faq_pool.append(
        {
            "q": f"What is the price of {name} in Nepal?",
            "a": f"On Nepal TechGuard this listing is shown at {price_txt}. Prices can change with the OSP sheet, so confirm the amount on this page before paying.",
        }
    )
    faq_pool.append(
        {
            "q": f"How is {name} delivered?",
            "a": "After payment verification, digital products are delivered by WhatsApp, SMS and email. Keep your order number handy for support.",
        }
    )
    if attrs["license_type"] in {"retail", "oem", "mak"}:
        faq_pool.append(
            {
                "q": f"Is {name} listed as {attrs['license_type'].upper()}?",
                "a": f"The product title indicates a {attrs['license_type'].upper()} style license. If you need a different edition, compare related products in {cat_name} or message support before checkout.",
            }
        )
    if attrs["pcs"]:
        faq_pool.append(
            {
                "q": f"How many devices does {name} cover?",
                "a": f"The product name specifies {attrs['pcs']}. Use that as the guide; if your need differs, pick another variant or contact support.",
            }
        )
    if attrs["duration"]:
        faq_pool.append(
            {
                "q": f"How long does {name} last?",
                "a": f"The listing indicates {attrs['duration']}. Subscription-style items renew or expire based on that term; lifetime/lifelong wording means ongoing use as described in the title.",
            }
        )
    if "windows" in attrs["norm"]:
        faq_pool.append(
            {
                "q": f"Can I activate {name} on a PC in Nepal?",
                "a": "Yes — customers in Nepal commonly activate Windows keys online. If activation fails, send a screenshot on WhatsApp for replacement guidance under our refund policy.",
            }
        )
    if "office" in attrs["norm"] or "365" in attrs["norm"]:
        faq_pool.append(
            {
                "q": f"Does {name} include Word and Excel?",
                "a": "Office suite listings typically include the apps named for that edition. Read the product title carefully (Home, Pro Plus, Personal, Family, etc.) because app sets differ.",
            }
        )
    if price and price >= 50000:
        faq_pool.append(
            {
                "q": f"Why is {name} priced at {price_txt}?",
                "a": "Higher-priced Autodesk/suite or multi-seat listings reflect commercial/edu package scope in the title. Confirm the exact package name matches what you need before paying.",
            }
        )
    faq_pool.append(
        {
            "q": "What if the key does not activate?",
            "a": "Contact Nepal TechGuard with your order number and error screenshot. Eligible activation failures are handled with replacement or refund under the published Refund Policy.",
        }
    )
    # pick 4 unique FAQs deterministically
    faqs = []
    used = set()
    for i in range(len(faq_pool)):
        item = faq_pool[int(hashlib.sha1(f"{seed}|faq|{i}".encode()).hexdigest()[:8], 16) % len(faq_pool)]
        if item["q"] not in used:
            faqs.append(item)
            used.add(item["q"])
        if len(faqs) >= 4:
            break
    while len(faqs) < 3 and faq_pool:
        for item in faq_pool:
            if item["q"] not in used:
                faqs.append(item)
                used.add(item["q"])
            if len(faqs) >= 3:
                break

    who_for = hpick(
        seed + "|audience",
        [
            f"Buyers in Nepal who need {cat_name.lower()} quickly",
            f"Users comparing {cat_name.lower()} options by NPR price",
            f"Customers who prefer WhatsApp delivery of digital keys",
        ],
    )

    return {
        "id": p["id"],
        "slug": p.get("slug"),
        "name": name,
        "url": f"/product/{p['slug']}" if p.get("slug") else f"/product/{p['id']}",
        "category": cat_name,
        "category_slug": cat,
        "price": price,
        "primaryKeyword": pk,
        "secondaryKeywords": secondary,
        "longTailKeywords": long_tail,
        "searchIntent": intent,
        "seoTitle": seo_title,
        "metaDescription": meta,
        "h1": h1,
        "intro": intro,
        "uniqueSellingPoints": usps[:5],
        "whoFor": who_for,
        "faq": faqs,
        "relatedSearchTerms": list(dict.fromkeys([pk] + secondary[:3] + long_tail[:2])),
        "attributes": attrs,
    }


def main() -> None:
    products = fetch_all_products()
    print(f"Generating unique SEO for {len(products)} products...")
    by_slug = {}
    by_id = {}
    rows = []
    titles = set()
    metas = set()
    primary_keys = set()
    dup_titles = 0
    dup_metas = 0
    dup_primary = 0

    for p in products:
        seo = build_seo(p)
        pk = seo["primaryKeyword"]
        if pk in primary_keys:
            dup_primary += 1
            seo["primaryKeyword"] = f"{pk} ({p.get('slug') or p['id']})"
        primary_keys.add(seo["primaryKeyword"])
        # ensure unique titles/metas (never share SERP snippets)
        t = seo["seoTitle"]
        if t in titles:
            dup_titles += 1
            suffix = f" #{p['id']}"
            base = seo["seoTitle"]
            max_base = max(20, 60 - len(suffix))
            candidate = (base[:max_base].rstrip(" -|·") + suffix)
            # Extremely unlikely; keep id-first if still colliding
            n = 2
            while candidate in titles:
                suffix = f" #{p['id']}-{n}"
                max_base = max(20, 60 - len(suffix))
                candidate = base[:max_base].rstrip(" -|·") + suffix
                n += 1
            seo["seoTitle"] = candidate
        titles.add(seo["seoTitle"])

        m = seo["metaDescription"]
        if m in metas:
            dup_metas += 1
            suffix = f" #{p['id']}."
            base = seo["metaDescription"].rstrip(".")
            max_base = max(40, 160 - len(suffix))
            candidate = base[:max_base].rstrip() + suffix
            n = 2
            while candidate in metas:
                suffix = f" #{p['id']}-{n}."
                max_base = max(40, 160 - len(suffix))
                candidate = base[:max_base].rstrip() + suffix
                n += 1
            seo["metaDescription"] = candidate
        metas.add(seo["metaDescription"])

        by_id[str(p["id"])] = seo
        if p.get("slug"):
            by_slug[p["slug"]] = seo
        rows.append(seo)

    payload = {
        "generatedAt": __import__("datetime").datetime.utcnow().isoformat() + "Z",
        "count": len(rows),
        "uniqueTitles": len(titles),
        "uniqueMetaDescriptions": len(metas),
        "uniquePrimaryKeywords": len(primary_keys),
        "titleCollisionFixes": dup_titles,
        "metaCollisionFixes": dup_metas,
        "primaryKeywordCollisionFixes": dup_primary,
        "byId": by_id,
        "bySlug": by_slug,
    }
    OUT_PUBLIC.parent.mkdir(parents=True, exist_ok=True)
    OUT_SRC.parent.mkdir(parents=True, exist_ok=True)
    write_json(OUT_PUBLIC, payload)
    write_json(OUT_SRC, payload)

    # Markdown inventory + CSV table
    lines = [
        "# Product SEO inventory",
        "",
        f"- Products: **{len(rows)}**",
        f"- Unique titles: **{len(titles)}**",
        f"- Unique meta descriptions: **{len(metas)}**",
        "",
        "| ID | Product | Intent | Primary keyword | SEO title |",
        "|---:|---------|--------|-----------------|-----------|",
    ]
    import csv

    OUT_TABLE.parent.mkdir(parents=True, exist_ok=True)
    with OUT_TABLE.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "id",
                "url",
                "name",
                "primaryKeyword",
                "searchIntent",
                "seoTitle",
                "metaDescription",
                "indexable",
                "canonical",
                "schema",
                "status",
            ]
        )
        for seo in rows:
            lines.append(
                f"| {seo['id']} | {seo['name'][:40]} | {seo['searchIntent']} | {seo['primaryKeyword'][:40]} | {seo['seoTitle'][:50]} |"
            )
            w.writerow(
                [
                    seo["id"],
                    seo["url"],
                    seo["name"],
                    seo["primaryKeyword"],
                    seo["searchIntent"],
                    seo["seoTitle"],
                    seo["metaDescription"],
                    "yes",
                    f"https://shop.hedztech.com{seo['url']}",
                    "Product+Breadcrumb+FAQ",
                    "generated",
                ]
            )

    OUT_REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PUBLIC}")
    print(f"Wrote {OUT_SRC}")
    print(f"Wrote {OUT_REPORT}")
    print(f"Wrote {OUT_TABLE}")
    print(json.dumps({k: payload[k] for k in ("count", "uniqueTitles", "uniqueMetaDescriptions", "titleCollisionFixes", "metaCollisionFixes")}, indent=2))


if __name__ == "__main__":
    main()
