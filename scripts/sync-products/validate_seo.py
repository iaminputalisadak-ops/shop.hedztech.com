#!/usr/bin/env python3
"""SEO quality-control checks against generated catalogs + key source files."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRODUCT_SEO = ROOT / "frontend" / "src" / "data" / "product-seo.json"
CATEGORY_SEO = ROOT / "frontend" / "src" / "data" / "category-seo.json"
OUT = ROOT / "reports" / "seo-validation-report.md"


def main() -> None:
    p = json.loads(PRODUCT_SEO.read_text(encoding="utf-8"))
    c = json.loads(CATEGORY_SEO.read_text(encoding="utf-8"))
    rows = list(p["byId"].values())
    titles = [r["seoTitle"] for r in rows]
    metas = [r["metaDescription"] for r in rows]
    h1s = [r["h1"] for r in rows]
    urls = [r["url"] for r in rows]
    intents = Counter(r["searchIntent"] for r in rows)
    pk = Counter(r["primaryKeyword"] for r in rows)

    issues = []
    if len(set(titles)) != len(titles):
        issues.append(f"Duplicate SEO titles: {len(titles) - len(set(titles))}")
    if len(set(metas)) != len(metas):
        issues.append(f"Duplicate meta descriptions: {len(metas) - len(set(metas))}")
    if len(set(urls)) != len(urls):
        issues.append(f"Duplicate product URLs: {len(urls) - len(set(urls))}")
    missing_title = sum(1 for t in titles if not t)
    missing_meta = sum(1 for m in metas if not m)
    missing_h1 = sum(1 for h in h1s if not h)
    if missing_title:
        issues.append(f"Missing titles: {missing_title}")
    if missing_meta:
        issues.append(f"Missing metas: {missing_meta}")
    if missing_h1:
        issues.append(f"Missing H1: {missing_h1}")

    short_meta = sum(1 for m in metas if len(m) < 110)
    long_meta = sum(1 for m in metas if len(m) > 165)
    long_title = sum(1 for t in titles if len(t) > 65)

    cannibal = [(k, v) for k, v in pk.most_common(20) if v > 1]

    # Source file presence checks
    required = [
        ROOT / "frontend" / "public" / "robots.txt",
        ROOT / "backend" / "api" / "sitemap.php",
        ROOT / "frontend" / "src" / "components" / "SEO.jsx",
        ROOT / "frontend" / "src" / "utils" / "productSeo.js",
        ROOT / "frontend" / "src" / "pages" / "NotFound.jsx",
        ROOT / "frontend" / "dist" / "index.php",
    ]
    for path in required:
        if not path.exists():
            issues.append(f"Missing required file: {path.relative_to(ROOT)}")

    robots = (ROOT / "frontend" / "public" / "robots.txt").read_text(encoding="utf-8")
    if "Sitemap:" not in robots:
        issues.append("robots.txt missing Sitemap directive")
    if "Disallow: /cart" not in robots:
        issues.append("robots.txt should disallow /cart")
    if "Disallow: /checkout" not in robots:
        issues.append("robots.txt should disallow /checkout")

    seo_jsx = (ROOT / "frontend" / "src" / "components" / "SEO.jsx").read_text(encoding="utf-8")
    if "normalizePageTitle" not in seo_jsx:
        issues.append("SEO.jsx missing smart title normalization")

    product_jsx = (ROOT / "frontend" / "src" / "pages" / "Product.jsx").read_text(encoding="utf-8")
    if "getProductSeo" not in product_jsx:
        issues.append("Product.jsx not wired to unique SEO catalog")
    if "/product/${product.id}/${product.slug}" in product_jsx:
        issues.append("Product.jsx still uses id/slug canonical path")

    lines = [
        "# SEO validation report",
        "",
        f"- Products in SEO catalog: **{len(rows)}**",
        f"- Categories in SEO catalog: **{c.get('count', len(c.get('bySlug', {})))}**",
        f"- Unique SEO titles: **{len(set(titles))}**",
        f"- Unique meta descriptions: **{len(set(metas))}**",
        f"- Unique product URLs: **{len(set(urls))}**",
        f"- Titles >65 chars: {long_title}",
        f"- Metas <110 chars: {short_meta}",
        f"- Metas >165 chars: {long_meta}",
        "",
        "## Search intent distribution",
        "",
    ]
    for k, v in intents.most_common():
        lines.append(f"- {k}: {v}")
    lines += ["", "## Primary-keyword overlap (cannibalization watch)", ""]
    if not cannibal:
        lines.append("- None (all primary keywords unique)")
    else:
        for k, v in cannibal[:15]:
            lines.append(f"- `{k}` → {v} products")
    lines += ["", "## Issues", ""]
    if not issues:
        lines.append("- None detected by automated checks")
    else:
        for i in issues:
            lines.append(f"- {i}")
    lines += [
        "",
        "## Implemented technical SEO",
        "",
        "- Canonical product URLs: `/product/{slug}`",
        "- Soft-404 removed (dedicated NotFound page)",
        "- Search results noindex",
        "- Cart/checkout/payment noindex + robots disallow",
        "- Product + Breadcrumb + FAQ JSON-LD (product-specific FAQs)",
        "- Organization + WebSite schema on homepage / PHP shell",
        "- Dynamic sitemap: `/backend/api/sitemap.php`",
        "- Robots: `frontend/public/robots.txt` (note: live edge may still serve Cloudflare Content-Signals)",
        "- Admin SEO override fields → `product_seo` table",
        "",
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(OUT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
