# Nepal TechGuard — Complete SEO Implementation Report

Site: https://shop.hedztech.com/  
Generated: 2026-12-02

## Summary

| Metric | Value |
|--------|------:|
| Products found | **367** |
| Categories found | **35** |
| Unique SEO titles | **367** |
| Unique meta descriptions | **367** |
| Unique product URLs | **367** |
| Build | **passed** (`vite build`, exit 0) |

## Product URL list

Canonical form (matches sitemap + PHP SEO shell):

`https://shop.hedztech.com/product/{slug}`

Full inventory CSV: `reports/product-seo-table.csv`  
Markdown inventory: `reports/product-seo-inventory.md`

## Product SEO implementation status

| Layer | Status |
|-------|--------|
| Unique per-product SEO catalog | Done — `frontend/public/product-seo.json` |
| React product page wiring | Done — `Product.jsx` + `getProductSeo()` |
| PHP crawlable shell titles/metas/FAQ | Done — `frontend/dist/index.php` |
| Manual admin SEO overrides | Done — `product_seo` table + Admin product form |
| Category unique SEO | Done — `frontend/public/category-seo.json` |
| Homepage Organization/WebSite schema | Already present; SearchAction target fixed to `/?search=` |

## Sitemap & robots

| Resource | Location |
|----------|----------|
| Dynamic XML sitemap | `/backend/api/sitemap.php` (also referenced as `/sitemap.xml`) |
| robots.txt (repo) | `frontend/public/robots.txt`, `deploy/robots.txt` |

**Note:** Live edge currently returns Cloudflare Content-Signals robots. Repo robots.txt is ready to deploy; confirm Cloudflare does not override after upload.

Robots allow: home, categories, products, blog, assets, uploads, cover.php, sitemap.  
Robots disallow: admin, cart, checkout, payment, search/sort/filter query patterns.

## Structured data implemented

- **Organization** (site-wide PHP shell + homepage)
- **WebSite** + SearchAction (`/?search={search_term_string}`)
- **Product** (name, image, description, sku, brand if present, offers NPR, availability; aggregateRating only when real rating+reviews exist)
- **BreadcrumbList** (Home → Category → Product)
- **FAQPage** (product-specific FAQs from catalog; not one shared FAQ for all products)
- **ItemList** on category pages

## Canonical strategy

- Products: `https://shop.hedztech.com/product/{slug}`
- Legacy `/product/{id}/{slug}` and `/product/{id}` **301 →** `/product/{slug}` (PHP shell) / client replace (React)
- Categories: `/category/{slug}`
- Search `/?search=` : **noindex**
- Cart / checkout / payment / admin : **noindex** + robots disallow

## Internal linking strategy

- Product → parent category breadcrumb + related same-category products (excludes self)
- Category → all products in category + category FAQ
- Homepage → categories + featured products (existing) with slug-only product URLs
- Soft-404 removed: unknown routes show **NotFound** (noindex) instead of silent homepage redirect

## Major technical SEO fixes

1. Canonical URL mismatch (React used `/product/id/slug`, sitemap used `/product/slug`) — aligned  
2. Double brand suffix in titles — `normalizePageTitle()`  
3. Identical product FAQs across catalog — replaced with unique per-product FAQs  
4. Soft 404 (`*` → `/`) — replaced with NotFound page  
5. Search results indexable — now noindex  
6. Unused `product_seo` table — wired for admin overrides + public API merge  
7. PHP shell now reads `product-seo.json` / `category-seo.json` for crawlable unique meta  

## Performance improvements

- Product SEO catalog loaded via **runtime fetch** (`/product-seo.json`), not bundled into `shop.js` (avoids ~2MB JS inflation)
- Product hero image: `loading="eager"` + `fetchPriority="high"`; related/category images lazy + width/height
- Remaining: `shop.js` still ~2.7MB (pre-existing SPA + 3D/framer stack) — further code-splitting recommended as a follow-up

## Remaining SEO issues / follow-ups

1. Confirm live `robots.txt` after Cloudflare (may still serve Content-Signals)  
2. Ensure `product_seo` table exists on production (`database/migrate_cms.sql`)  
3. Deploy `product-seo.json`, `category-seo.json`, updated `index.php`, `shop.js`, `shop.css`, robots  
4. Submit sitemap in Google Search Console (not claimed as done here)  
5. Thin/empty product descriptions (~116 historically) — SEO intros mitigate, but enriching DB descriptions still helps  
6. Bundle size / code-splitting for Core Web Vitals LCP/INP  
7. Near-duplicate Turnitin / Adobe / OEM variants — primary keywords differentiated by slug; monitor cannibalization in GSC  

## Content map (examples)

| Product focus | Primary intent | Supporting content idea | Links to |
|---------------|----------------|-------------------------|----------|
| Windows 11 Pro Retail | transactional | “How to activate Windows 11 Pro key in Nepal” | Windows category + product |
| Office 2021 / 2024 Pro Plus | commercial investigation | “Office 2021 vs Microsoft 365 in Nepal” | Office categories |
| Autodesk / Construction Cloud | commercial investigation | “Autodesk license types for Nepal students & firms” | Design & Architecture |
| Antivirus suites | transactional | “Choosing antivirus license length in Nepal” | Antivirus category |
| Canva / CapCut / AI tools | transactional | “Shared vs private Canva Pro in Nepal” | Canva / AI categories |

## Files changed (key)

- `frontend/src/components/SEO.jsx`
- `frontend/src/pages/Product.jsx`
- `frontend/src/pages/Category.jsx`
- `frontend/src/pages/Home.jsx`
- `frontend/src/pages/NotFound.jsx`
- `frontend/src/App.jsx`
- `frontend/src/utils/productUrl.js`
- `frontend/src/utils/productSeo.js`
- `frontend/src/admin/AdminProductForm.jsx`
- `frontend/public/product-seo.json`
- `frontend/public/category-seo.json`
- `frontend/public/robots.txt`
- `frontend/dist/index.php`
- `backend/api/products/single.php`
- `backend/api/admin/products/single.php`
- `backend/api/admin/products/update.php`
- `scripts/sync-products/generate_product_seo.py`
- `scripts/sync-products/generate_category_seo.py`
- `scripts/sync-products/validate_seo.py`
- `reports/*`

## Tests performed

- Generated SEO for all 367 live products  
- Validated unique titles/metas/URLs (`validate_seo.py`) — **no automated issues**  
- `npm run build` — **success** (shop.js 2,791 kB / gzip 743 kB; product-seo.json served separately)

## Product-by-product SEO table

See `reports/product-seo-table.csv` (all 367 rows):

`id, url, name, primaryKeyword, searchIntent, seoTitle, metaDescription, indexable, canonical, schema, status`
