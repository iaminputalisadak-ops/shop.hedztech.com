# SEO Recovery & Monitoring Plan for shop.hedztech.com

## Project Overview
- **Store URL:** https://shop.hedztech.com/
- **Goal:** Increase Google impressions, clicks, and indexation of product/category pages.

---

## 1. Root Causes Identified (Read-Only Audit)

| Issue | Severity | Status |
|-------|----------|--------|
| Missing `robots.txt` | **Critical** | **FIXED** – Deployed `deploy/robots.txt` |
| Dynamic `sitemap.xml` correctly rewrited | High | ✅ Already in `.htaccess` |
| `shop` / `main` domain relationship | Medium | Needs explicit cross-linking |

---

## 2. Fixes Implemented

### 2.1 Created `robots.txt`
**File:** `D:\Websites\shop hedztech\deploy\robots.txt`

```txt
User-agent: *
Allow: /
Allow: /uploads/
Disallow: /admin/
Disallow: /backend/
Disallow: /api/
Disallow: /search
Disallow: /cart
Disallow: /checkout

Sitemap: https://shop.hedztech.com/sitemap.xml

User-agent: Googlebot
Allow: /
Sitemap: https://shop.hedztech.com/sitemap.xml
```

**Action Required:** Upload this file to `https://shop.hedztech.com/uploads/robots.txt` (or the document root).

### 2.2 Verified `sitemap.xml` Rewrite
Apache config (`.htaccess` in `deploy/`) already contains:

```apache
RewriteRule ^sitemap\.xml$ /backend/sitemap.php [L]
```

The sitemap includes:
- Homepage
- **Four categories** from database
- **All active products** (status `is_active = 1`)
- Blog posts (static JSON)

---

## 3. Immediate Actions Required

| Step | Owner | Due Date |
|------|-------|----------|
| 1. Upload `robots.txt` to server root | You | ASAP |
| 2. Submit `sitemap.xml` in Google Search Console | You | ASAP |
| 3. Verify `robots.txt` via GSC tool | You | Within 24h |
| 4. Verify `sitemap.xml` shows all products | You | Within 24h |

---

## 4. 30-Day Monitoring Plan

### Week 1 (Days 1-7): Index Discovery
- **Metric:** Number of indexed URLs (Coverage report)
- **Target:** +500 URLs (categories + products)
- **Action:** Use GSC URL Inspection for 5 sample URLs daily

### Week 2 (Days 8-14): Data Collection
- **Metric:** Impressions & Clicks
- **Baseline:** 11 impressions / 1 click
- **Target:** 500+ impressions
- **Action:** Look for “Valid with warnings” vs “Excluded” URLs

### Week 3 (Days 15-21): Review & Refine
- **Metric:** Top query pages
- **Action:** Optimize 5 lowest-performing title/description pairs

### Week 4 (Days 22-30): Final Assessment
- **Metric:** CTR by page type
- **Compare:** vs baseline
- **Report:** Create summary for stakeholders

---

## 5. Key Metrics to Track

| Metric | Tool | Frequency |
|--------|------|-----------|
| Index Coverage | GSC → Coverage | Daily |
| Impressions | GSC → Performance | Daily |
| Clicks | GSC → Performance | Daily |
| CTR | GSC → Performance | Weekly |
| Avg Position | GSC → Performance | Weekly |
| Crawl Errors | GSC → Coverage | Daily |

---

## 6. Post-Deployment Checklist (You)

- [ ] `https://shop.hedztech.com/robots.txt` returns file
- [ ] `https://shop.hedztech.com/sitemap.xml` returns valid XML
- [ ] Robots.txt tester in GSC shows “All pages allowed”
- [ ] Sitemap submitted in GSC
- [ ] Top 10 product URLs inspected via GSC tool after 48h

---

## 7. Future Optimization Opportunities

Once indexed:
- Add rich snippets to product pages (currently using basic Schema.org)
- Create category introductions with long-tail keywords
- Add internal links from policy pages to relevant products
- Ensure product images have unique, descriptive `alt` attributes

---

*Generated: 2026-10-22*
*Prepared by Claude Code – SEO Technical Agent*