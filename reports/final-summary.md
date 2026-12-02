# OSP price sync — final summary

Branch: `feature/osp-price-sync`  
Live shop: https://shop.hedztech.com  
Source: `data/osp-price-list.csv` (Google Sheet OSP Price List, 2026-12-02)

## Decisions applied (best path)

| Decision | Choice |
|----------|--------|
| Sold-out sheet rows | Marked `availability=Sold Out`, `is_active=0` (6 products) |
| Canva Pro private (1 Year) sheet Rs. 500 | **Left at live Rs. 4,000** (sheet typo) |
| New products | None needed — catalog already complete |
| Images | Generated branded Nepal TechGuard cards; uploaded for matched `cover.php` products |
| SEO | Product page title/description/JSON-LD improved in `Product.jsx`; descriptions backfilled where empty |

## Counts

| Metric | Count |
|--------|------:|
| Sheet products normalized | 241 |
| Matched on live site | 240 |
| Price already correct | 234 |
| Sold-out status updates applied | 6 |
| Legacy orphan Autodesk price fixes | 10 |
| New products created | 0 |
| Ambiguous left alone | 1 (Canva) |
| On site but not in sheet (kept) | 129 |
| Descriptions updated | 1 |
| Product images uploaded | 233 (+ Canva card) |
| New categories | 0 |
| Verification pass | **yes** for exact sheet matches; orphans fixed in follow-up |

## Follow-up fix (old catalog titles)

Exact sheet matching missed legacy Autodesk products that used shorter titles
while a newer sync had already created parallel products with sheet titles.

Example: `/product/autodesk-bim-collaborate-1y` (id 99) was still **Rs. 91,530**.
Sheet priced equivalent is **NPR 50,000** (row 121 Forma / BIM Collaborate Pro).
Updated to **Rs. 50,000** (variant + price_min). Same pass fixed ids
97, 100, 101, 105, 107–110, 112. Log: `reports/orphan-price-fixes.csv`.

Note: id 277 already had the correct sheet title/price for BIM Collaborate;
id 99 is a legacy duplicate URL that customers still open.

## Manual actions for you

1. **Canva Pro private (1 Year)** — confirm sheet typo; live stays **Rs. 4,000**. Fix the Google Sheet row if needed.
2. **Deploy frontend** — `Product.jsx` SEO title/breadcrumb changes are local until you rebuild and deploy `frontend` assets (`npm run build` + sync dist/`shop.js`).
3. **Local image copies** — also saved under `backend/uploads/products/*.jpg|webp` for cPanel mirror if needed; live already uses `/uploads/img_*.jpg` from admin upload.
4. **Crack family** — 3 sheet rows skipped on purpose (not published).
5. **Blank-price Autodesk/V-Ray lines** — skipped; fill prices in the sheet before they can sync.
6. **129 on-site-only products** — left published; review later if you want to archive any.

## Reports

- `reports/sync-dry-run.md` / `.csv` — pre-apply dry run  
- `reports/price-changes.csv` — sold-out apply log  
- `reports/backup-products-before-apply.json` — pre-write backup  
- `reports/verify-report.md` — post-apply verification  
- `scripts/sync-products/out/*` — normalized + apply/backfill JSON  

## Idempotency

Re-running `normalize.py` → `match_dry_run.py` → `apply_updates.py` should show **0** further sold-out changes once those six stay inactive. Price re-apply is a no-op while the sheet matches live NPR amounts.
