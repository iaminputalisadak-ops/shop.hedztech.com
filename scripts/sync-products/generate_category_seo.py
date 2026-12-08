#!/usr/bin/env python3
"""Generate unique category SEO strategies from live category + product data."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATS_FILE = ROOT / "live-categories.json"
PRODUCT_SEO = ROOT / "frontend" / "src" / "data" / "product-seo.json"
OUT_SRC = ROOT / "frontend" / "src" / "data" / "category-seo.json"
OUT_PUBLIC = ROOT / "frontend" / "public" / "category-seo.json"


def pick(seed: str, opts: list[str]) -> str:
    idx = int(hashlib.sha1(seed.encode("utf-8")).hexdigest()[:8], 16) % len(opts)
    return opts[idx]


def main() -> None:
    raw = json.loads(CATS_FILE.read_text(encoding="utf-8"))
    cats = raw.get("data") or raw
    seo = json.loads(PRODUCT_SEO.read_text(encoding="utf-8"))
    by_cat: dict[str, list] = {}
    for item in seo.get("byId", {}).values():
        by_cat.setdefault(item.get("category_slug") or "", []).append(item)

    out: dict[str, dict] = {}
    for c in cats:
        slug = c["slug"]
        name = c["name"]
        desc = (c.get("description") or "").strip()
        prods = by_cat.get(slug) or []
        n = len(prods)
        sample = ", ".join(p["name"] for p in prods[:3]) if prods else ""
        default_desc = "Genuine keys with WhatsApp delivery across Nepal."
        titles = [
            f"{name} License Keys in Nepal",
            f"Buy {name} Online – Nepal TechGuard",
            f"{name} Software Keys | NPR Pricing",
            f"{name} for Nepal Buyers",
            f"Genuine {name} Keys – Instant Delivery",
        ]
        title = pick(f"{slug}|t", titles)
        intros = [
            (
                f"Shop {name} digital license products at Nepal TechGuard. "
                f"{desc or default_desc} {n} listings in this category"
                + (f" including {sample}." if sample else ".")
            ),
            (
                f"This {name} category covers software license keys sold in NPR for customers "
                f"in Kathmandu and across Nepal. Browse {n} active products"
                + (f" such as {sample}." if sample else ".")
            ),
            (
                f"Looking for {name}? Compare genuine options, check live prices, "
                f"and order for digital delivery. {desc or default_desc}"
            ),
        ]
        intro = pick(f"{slug}|i", intros)
        meta = " ".join(intro.split())
        if len(meta) > 160:
            meta = meta[:157].rstrip() + "…"
        if len(meta) < 120:
            meta = (meta + f" Buy {name} keys in Nepal.")[:160]

        faqs = [
            {
                "q": f"What {name} products can I buy in Nepal?",
                "a": (
                    f"Nepal TechGuard lists {n} {name} products"
                    + (f", including {sample}" if sample else "")
                    + ". Open a product page for the live NPR price and delivery details."
                ),
            },
            {
                "q": f"How are {name} keys delivered?",
                "a": "After payment verification, digital license details are sent by WhatsApp, SMS and email.",
            },
            {
                "q": f"Are {name} licenses genuine?",
                "a": (
                    "We sell genuine license keys as described on each product page. "
                    "Read the product title carefully for edition, seats and term before checkout."
                ),
            },
        ]
        out[slug] = {
            "seoTitle": title,
            "metaDescription": meta,
            "h1": name,
            "intro": intro,
            "primaryKeyword": f"{name} license key Nepal",
            "faq": faqs,
            "productCount": n,
        }

    payload = {"count": len(out), "bySlug": out}
    for path in (OUT_SRC, OUT_PUBLIC):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Wrote {path}")
    print(f"categories={len(out)} with_products={sum(1 for v in out.values() if v['productCount'] > 0)}")


if __name__ == "__main__":
    main()
