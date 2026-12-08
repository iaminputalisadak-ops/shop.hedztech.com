# SEO validation report

- Products in SEO catalog: **367**
- Categories in SEO catalog: **35**
- Unique SEO titles: **367**
- Unique meta descriptions: **367**
- Unique product URLs: **367**
- Titles >65 chars: 0
- Metas <110 chars: 0
- Metas >165 chars: 0

## Search intent distribution

- transactional: 222
- commercial investigation: 145

## Primary-keyword overlap (cannibalization watch)

- None (all primary keywords unique)

## Issues

- None detected by automated checks

## Implemented technical SEO

- Canonical product URLs: `/product/{slug}`
- Soft-404 removed (dedicated NotFound page)
- Search results noindex
- Cart/checkout/payment noindex + robots disallow
- Product + Breadcrumb + FAQ JSON-LD (product-specific FAQs)
- Organization + WebSite schema on homepage / PHP shell
- Dynamic sitemap: `/backend/api/sitemap.php`
- Robots: `frontend/public/robots.txt` (note: live edge may still serve Cloudflare Content-Signals)
- Admin SEO override fields → `product_seo` table

