# Web Hosting Plans Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship a `/hosting` storefront page (Arambh / Uttam / Utkarsha Cloud, Monthly|Annually|Triannually, NPR same numbers as the source images) with cart + WhatsApp CTAs, fully editable via `/admin/hosting`.

**Architecture:** Persist `hosting_config` JSON inside `site_settings.settings_json`. Public `GET /api/hosting` returns the config (defaults if missing). Admin `GET/PUT /api/admin/hosting` edits it and syncs a Hosting category + one product per plan×period (SKU `hosting-{planId}-{periodId}`) so Order Now uses the existing cart. React pages render from API data only — no hardcoded prices in components.

**Tech Stack:** PHP APIs + MySQL `site_settings` / `categories` / `products` / `product_variants`; Vite React 18 store + admin; existing `CartContext`, `SEO`, WhatsApp helpers.

**Spec:** `docs/superpowers/specs/2026-12-08-hosting-plans-design.md`

## Global Constraints

- Currency label: **NPR** shown as `Rs.` — amounts identical to the provided screenshots (350 / 750 / 1400 monthly; annual & triennial pay-today as in spec tables).
- Period labels: **Monthly | Annually | Triannually** (match image spelling Triannually).
- Plan names/blurbs/features: exact copy from the images / approved spec seed.
- Fulfillment: manual only — no cPanel provisioning.
- Buy paths: cart checkout **and** WhatsApp inquiry.
- Everything on the pricing page must be admin-editable (hero, periods, plans, features, prices, FAQ, SEO, published flag).
- No new purple/glow theme; use existing shop CSS variables; pricing block may use a dark card treatment like the reference.
- Project has **no automated test runner** — each task ends with explicit curl/UI verification instead of inventing a framework.

---

## File map

| File | Responsibility |
|------|----------------|
| `backend/api/hosting/defaults.php` | Canonical seed `hosting_config` array (image data) |
| `backend/api/hosting/index.php` | Public GET config |
| `backend/api/admin/hosting/index.php` | Admin GET + PUT; save + product sync |
| `frontend/src/api.js` | `hosting` + `adminHosting` clients |
| `frontend/src/pages/Hosting.jsx` | Public `/hosting` page |
| `frontend/src/styles/hosting.css` (or section in main CSS) | Pricing toggle + cards |
| `frontend/src/admin/AdminHosting.jsx` | Admin editor |
| `frontend/src/utils/whatsapp.js` | `hostingWhatsAppUrl(...)` |
| `frontend/src/App.jsx` | Routes |
| `frontend/src/layouts/StoreLayout.jsx` | Nav + footer Hosting link |
| `frontend/src/layouts/AdminLayout.jsx` | Sidebar Hosting link |
| `backend/api/sitemap.php` | Add `/hosting` URL |
| `frontend/src/admin/index.js` | Export if used |

---

### Task 1: Seed defaults + public hosting API

**Files:**
- Create: `backend/api/hosting/defaults.php`
- Create: `backend/api/hosting/index.php`

**Interfaces:**
- Produces: `hedztech_hosting_defaults(): array` — full `hosting_config` matching the approved spec tables
- Produces: `GET /api/hosting/index.php` → `{ success: true, data: hosting_config }`
- Consumes: `config/database.php`, `cors.php`, `site_settings.settings_json`

- [ ] **Step 1: Create defaults with exact image content**

Create `backend/api/hosting/defaults.php`:

```php
<?php
function hedztech_hosting_defaults(): array {
    $shared = [
        'Unlimited SSD Storage (FUP)',
        'Unlimited Bandwidth (FUP)',
        'Unlimited Email Accounts',
        'Free SSL Certificate',
        'Daily backups',
        '24/7 Email & Ticket Support',
    ];
    return [
        'published' => true,
        'hero' => [
            'title' => 'Cloud Hosting',
            'subtitle' => 'cPanel cloud hosting for Nepal — pick a plan and go live.',
            'cta' => 'See plans',
        ],
        'seo' => [
            'title' => 'Cloud Hosting Nepal | HedzTech Shop',
            'description' => 'Arambh, Uttam and Utkarsha Cloud hosting with free SSL, daily backups and 24/7 support. NPR pricing.',
        ],
        'default_period' => 'annually',
        'periods' => [
            ['id' => 'monthly', 'label' => 'Monthly', 'enabled' => true],
            ['id' => 'annually', 'label' => 'Annually', 'enabled' => true],
            ['id' => 'triennially', 'label' => 'Triannually', 'enabled' => true],
        ],
        'plans' => [
            [
                'id' => 'arambh',
                'name' => 'Arambh Cloud',
                'blurb' => 'Best for bloggers, new to cloud hosting, and anyone hosting a single site.',
                'badge' => null,
                'cta_label' => 'Order Now',
                'sort' => 1,
                'enabled' => true,
                'features' => array_merge(['1 Website'], $shared),
                'pricing' => [
                    'monthly' => ['display_per_mo' => 350, 'pay_today' => 350, 'renew_note' => 'Renews at Rs. 350 /mo', 'product_id' => null, 'variant_id' => null],
                    'annually' => ['display_per_mo' => 209, 'pay_today' => 2499, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                    'triennially' => ['display_per_mo' => 108, 'pay_today' => 3200, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                ],
            ],
            [
                'id' => 'uttam',
                'name' => 'Uttam Cloud',
                'blurb' => 'Single cPanel package that lets you host multiple websites in one plan.',
                'badge' => 'Most Popular',
                'cta_label' => 'Get Started',
                'sort' => 2,
                'enabled' => true,
                'features' => array_merge(['5 Websites'], $shared),
                'pricing' => [
                    'monthly' => ['display_per_mo' => 750, 'pay_today' => 750, 'renew_note' => 'Renews at Rs. 750 /mo', 'product_id' => null, 'variant_id' => null],
                    'annually' => ['display_per_mo' => 434, 'pay_today' => 5199, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                    'triennially' => ['display_per_mo' => 295, 'pay_today' => 6999, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                ],
            ],
            [
                'id' => 'utkarsha',
                'name' => 'Utkarsha Cloud',
                'blurb' => 'Powerful hosting package for a high-traffic single website.',
                'badge' => null,
                'cta_label' => 'Order Now',
                'sort' => 3,
                'enabled' => true,
                'features' => array_merge(['Unlimited Websites'], $shared),
                'pricing' => [
                    'monthly' => ['display_per_mo' => 1400, 'pay_today' => 1400, 'renew_note' => 'Renews at Rs. 1,400 /mo', 'product_id' => null, 'variant_id' => null],
                    'annually' => ['display_per_mo' => 534, 'pay_today' => 6399, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                    'triennially' => ['display_per_mo' => 562, 'pay_today' => 12999, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                ],
            ],
        ],
        'faqs' => [
            ['q' => 'How fast is activation?', 'a' => 'After payment confirmation we activate your cPanel hosting, usually within one business day.'],
            ['q' => 'Do plans include cPanel?', 'a' => 'Yes. Every Cloud plan includes a cPanel control panel for files, email, SSL and domains.'],
            ['q' => 'What does FUP mean?', 'a' => 'Fair Usage Policy — storage and bandwidth are generous for normal sites; abusive use may be limited.'],
            ['q' => 'How do renewals work?', 'a' => 'Your plan renews at the stated renew price for the same billing period unless you change or cancel.'],
        ],
    ];
}
```

- [ ] **Step 2: Create public GET endpoint**

Create `backend/api/hosting/index.php`:

```php
<?php
require_once __DIR__ . '/../../cors.php';
require_once __DIR__ . '/../../../config/database.php';
require_once __DIR__ . '/defaults.php';

header('Content-Type: application/json; charset=utf-8');

$config = hedztech_hosting_defaults();
try {
    $pdo = getConnection();
    $row = $pdo->query('SELECT settings_json FROM site_settings WHERE id = 1')->fetch(PDO::FETCH_ASSOC);
    if ($row && !empty($row['settings_json'])) {
        $settings = json_decode($row['settings_json'], true) ?: [];
        if (!empty($settings['hosting_config']) && is_array($settings['hosting_config'])) {
            $config = $settings['hosting_config'];
        }
    }
} catch (Throwable $e) {
    // keep defaults
}

echo json_encode(['success' => true, 'data' => $config]);
```

- [ ] **Step 3: Verify public API**

Run (against local PHP or live `/api`):

```bash
curl -s "http://localhost/.../api/hosting/index.php" | head -c 500
```

Expected: JSON with `success: true`, plans named Arambh/Uttam/Utkarsha, Uttam `badge` = `Most Popular`, monthly Arambh `pay_today` = 350.

- [ ] **Step 4: Commit**

```bash
git add backend/api/hosting/defaults.php backend/api/hosting/index.php
git commit -m "feat(hosting): add public hosting config API with image seed defaults"
```

---

### Task 2: Admin hosting API + product sync

**Files:**
- Create: `backend/api/admin/hosting/index.php`

**Interfaces:**
- Consumes: `hedztech_hosting_defaults()`, `requireAdmin()`, product/category tables
- Produces: `GET` → `{ success, data: hosting_config }`; `PUT` body = hosting_config → saves to `settings_json.hosting_config`, syncs products, returns updated config with `product_id`/`variant_id` filled
- SKU format: `hosting-{planId}-{periodId}` (e.g. `hosting-uttam-annually`)
- Category: name `Hosting`, slug `hosting`

- [ ] **Step 1: Implement GET/PUT with sync**

Create `backend/api/admin/hosting/index.php` that:

1. `requireAdmin()`
2. On GET: load `hosting_config` from `site_settings` or defaults
3. On PUT:
   - Decode JSON body; reject if not array / missing `plans`
   - Merge/save into `site_settings.settings_json` under key `hosting_config`
   - Call sync helper:
     - Ensure category `hosting` exists (create if missing)
     - For each enabled plan × enabled period: upsert product by `sku = hosting-{id}-{period}`
       - `name` = `"{Plan name} ({Period label})"`
       - `price_min` = `price_max` = `pay_today`
       - `short_description` = blurb
       - `description` = features joined by newlines
       - `is_active` = 1, `availability` = `in_stock`
       - One variant: name = period label, price = pay_today, sku = same SKU, stock = 999
     - For disabled plan/period: set matching product `is_active = 0` if exists
     - Write back `product_id` + `variant_id` into each pricing cell
   - Save updated config again with IDs
   - Return `{ success: true, data: $config }`

Use patterns from `backend/api/admin/products/create.php` and `backend/api/admin/categories/create.php` for INSERT/UPDATE. Look up existing product with:

```sql
SELECT id FROM products WHERE sku = ? LIMIT 1
```

Then update columns + ensure one variant (update first variant or insert).

Also seed `hosting_config` into settings on first successful admin GET if missing (optional but recommended so public and admin stay aligned after first open).

- [ ] **Step 2: Verify admin API (needs admin token)**

```bash
# Login first to get token, then:
curl -s -H "Authorization: Bearer TOKEN" "http://localhost/.../api/admin/hosting/index.php"
curl -s -X PUT -H "Authorization: Bearer TOKEN" -H "Content-Type: application/json" \
  --data @hosting-config.json \
  "http://localhost/.../api/admin/hosting/index.php"
```

Expected: GET returns config; PUT returns config with non-null `product_id` on pricing cells; Hosting category and 9 products exist in admin Products list.

- [ ] **Step 3: Commit**

```bash
git add backend/api/admin/hosting/index.php
git commit -m "feat(hosting): admin API saves config and syncs Hosting products"
```

---

### Task 3: Frontend API clients + WhatsApp helper

**Files:**
- Modify: `frontend/src/api.js`
- Modify: `frontend/src/utils/whatsapp.js`

**Interfaces:**
- Produces: `hosting.get()` → public GET
- Produces: `adminHosting.get()` / `adminHosting.update(config)`
- Produces: `hostingWhatsAppUrl({ planName, periodLabel, payToday, pageUrl }, whatsappUrl)` → wa.me link

- [ ] **Step 1: Add API exports**

In `frontend/src/api.js` after `settings` block:

```javascript
export const hosting = {
  get: () => api.get('hosting/index.php'),
};

export const adminHosting = {
  get: () => api.get('admin/hosting/index.php'),
  update: (data) => api.put('admin/hosting/index.php', data),
};
```

- [ ] **Step 2: Add hosting WhatsApp helper**

Append to `frontend/src/utils/whatsapp.js`:

```javascript
export function hostingWhatsAppUrl({ planName, periodLabel, payToday, pageUrl }, whatsappUrl) {
  const price = Number(payToday) > 0
    ? ` — Rs. ${Number(payToday).toLocaleString('en-NP')}`
    : '';
  const link = pageUrl || (typeof window !== 'undefined' ? `${window.location.origin}/hosting` : 'https://shop.hedztech.com/hosting');
  const text = `Hi, I want to order ${planName} (${periodLabel})${price}\n${link}`;
  return `${whatsappBaseUrl(whatsappUrl)}?text=${encodeURIComponent(text)}`;
}
```

- [ ] **Step 3: Verify in browser console after build/dev**

Open `/hosting` once Task 4 exists, or temporarily call `hosting.get()` from a throwaway log. Expected: `success` + three plans.

- [ ] **Step 4: Commit**

```bash
git add frontend/src/api.js frontend/src/utils/whatsapp.js
git commit -m "feat(hosting): add API clients and WhatsApp deep-link helper"
```

---

### Task 4: Public `/hosting` page + styles

**Files:**
- Create: `frontend/src/pages/Hosting.jsx`
- Create: `frontend/src/styles/hosting.css` (import from page or main CSS entry)
- Modify: `frontend/src/App.jsx` — add route
- Modify: `frontend/src/layouts/StoreLayout.jsx` — nav + footer link
- Modify: `backend/api/sitemap.php` — add `/hosting`

**Interfaces:**
- Consumes: `hosting.get()`, `useCart().addItem`, `hostingWhatsAppUrl`, `useSettings().whatsapp_url`, `<SEO />`
- Order Now: `addItem({ productId, variantId, productName, variantName, imageUrl: null, unitPrice: pay_today, quantity: 1 })` then `navigate('/checkout')` (match Product.jsx pattern)
- If `published === false`: show short “Hosting coming soon” message (still 200 page)

- [ ] **Step 1: Build Hosting.jsx**

Structure:
1. Load config on mount via `hosting.get()`
2. State `period` initialized to `config.default_period` or first enabled period
3. Hero from `config.hero` with CTA scrolling to `#hosting-plans`
4. Toggle buttons for enabled periods
5. Three (or N) cards from enabled plans sorted by `sort`
6. Featured plan (`badge`) gets highlight class + badge text
7. Show `Rs. {display_per_mo} /mo`; if period !== monthly also show `Pay Rs. {pay_today} today` and `renew_note`
8. Feature list with checkmarks
9. Primary button uses `cta_label`; secondary WhatsApp link
10. FAQ accordion/list + FAQPage JSON-LD via `<SEO jsonLd={...} />`

Guard Order Now: if `product_id` missing, show toast/alert: “Plans not synced yet — open Admin → Hosting and Save once.”

- [ ] **Step 2: Style pricing block**

Match reference: dark pricing section, centered toggle, three cards, popular card border/emphasis, mobile stack. Use existing `--` tokens for accents; do not introduce purple glow.

- [ ] **Step 3: Wire routes and nav**

In `App.jsx` under StoreLayout children:

```jsx
<Route path="hosting" element={<Hosting />} />
```

In `StoreLayout.jsx` header nav (near Blogs/Contact) and optionally `QUICK_LINKS` / ensure footer can include Hosting — add hardcoded `<Link to="/hosting">Hosting</Link>` in header-nav-links.

In `sitemap.php` `$urls` array add:

```php
['loc' => $base . '/hosting', 'priority' => '0.8', 'freq' => 'weekly', 'lastmod' => $today],
```

- [ ] **Step 4: Verify UI**

Manual checklist:
- `/hosting` loads; default period Annually
- Toggle Monthly → Arambh shows Rs. 350/mo; Annually → Rs. 209/mo + Pay Rs. 2,499 today
- Uttam shows Most Popular + Get Started
- Features match image list
- WhatsApp opens with plan + period text
- After admin sync (Task 5): Order Now adds cart line at pay_today and reaches checkout

- [ ] **Step 5: Commit**

```bash
git add frontend/src/pages/Hosting.jsx frontend/src/styles/hosting.css frontend/src/App.jsx frontend/src/layouts/StoreLayout.jsx backend/api/sitemap.php
git commit -m "feat(hosting): public hosting page with period toggle and plan cards"
```

---

### Task 5: Admin Hosting editor

**Files:**
- Create: `frontend/src/admin/AdminHosting.jsx`
- Modify: `frontend/src/App.jsx` — admin route
- Modify: `frontend/src/layouts/AdminLayout.jsx` — sidebar link
- Modify: `frontend/src/admin/index.js` if it re-exports admin pages

**Interfaces:**
- Consumes: `adminHosting.get()`, `adminHosting.update(config)`
- On first Save: syncs 9 products; subsequent saves update prices/features

- [ ] **Step 1: Build AdminHosting.jsx**

Sections in one scrollable form:
1. Published checkbox + SEO title/description
2. Hero title / subtitle / CTA
3. Default period select + period enable toggles / labels
4. Plans: for each plan — enabled, name, id (readonly after create or editable carefully), blurb, badge, cta_label, sort, features textarea (one line per feature), pricing grid (display_per_mo, pay_today, renew_note per period)
5. FAQ list with add/remove
6. Save button → PUT → show success + note “Products synced to Hosting category”
7. “Add plan” button appending a blank plan template
8. Link: “View /hosting” opens storefront

Keep UX practical (like AdminPages): controlled inputs, single Save. No need for drag-and-drop reorder beyond numeric `sort` field.

- [ ] **Step 2: Register admin route + nav**

```jsx
// App.jsx
<Route path="hosting" element={<AdminHosting />} />

// AdminLayout.jsx — after Pages
<Link to="/admin/hosting" style={linkStyle}>Hosting</Link>
```

- [ ] **Step 3: Verify admin end-to-end**

1. Login `/admin/login`
2. Open Hosting — see seeded plans
3. Change Arambh monthly pay_today to 351, Save
4. Confirm product `hosting-arambh-monthly` price updated in Products
5. Reload `/hosting` — shows Rs. 351 (or display_per_mo if you only changed pay_today — change display too)
6. Revert to 350 and Save
7. Order Now on Annually Uttam → cart shows Rs. 5,199

- [ ] **Step 4: Commit**

```bash
git add frontend/src/admin/AdminHosting.jsx frontend/src/App.jsx frontend/src/layouts/AdminLayout.jsx frontend/src/admin/index.js
git commit -m "feat(hosting): admin panel to edit plans, prices, features, and sync products"
```

---

### Task 6: Seed sync + polish polish + deploy readiness

**Files:**
- Possibly: one-shot note in deploy README or ensure first Admin Save documents the sync
- Modify: `frontend/src/pages/Hosting.jsx` if polish needed
- Optional: add Hosting to `info_links` via admin settings once (manual or seed in defaults of site settings — do **not** overwrite live footer blindly)

- [ ] **Step 1: First-save bootstrap**

On admin GET, if `hosting_config` missing: return defaults. Document in AdminHosting empty-state: “Click Save once to create Hosting products for checkout.”

Optionally auto-sync on first admin GET (implement only if PUT sync is solid) — prefer explicit Save to avoid surprise product creation.

- [ ] **Step 2: Full acceptance pass (from spec)**

1. `/hosting` shows three plans + image features + NPR prices; toggle works  
2. Order Now → correct plan×period at `pay_today`  
3. WhatsApp prefilled  
4. Admin edits persist without code changes  
5. Save syncs/disables products  
6. `published: false` shows unavailable state  
7. Seed defaults match image tables  

- [ ] **Step 3: Build**

```bash
cd frontend && npm run build
```

Expected: build succeeds; hosting assets in `dist`.

- [ ] **Step 4: Commit**

```bash
git add -A
git commit -m "feat(hosting): finalize hosting sales page and admin editor"
```

Deploy only when user asks (`npm run deploy:cpanel`).

---

## Spec coverage checklist

| Spec requirement | Task |
|------------------|------|
| `/hosting` page with toggle + 3 cards | Task 4 |
| Exact features + NPR prices from images | Task 1 seed + Task 4 render |
| Order Now → cart | Task 2 sync + Task 4 addItem |
| WhatsApp inquiry | Task 3 + Task 4 |
| Admin edit all fields | Task 5 |
| Save syncs products | Task 2 |
| Unpublish behavior | Task 4 |
| Sitemap + SEO | Task 4 |
| Nav link | Task 4 / 5 |

## Placeholder / consistency notes

- Period id `triennially`, label `Triannually` (image spelling) — keep consistent in defaults, admin, and UI.
- Product SKUs always `hosting-{planId}-{periodId}`.
- Do not hardcode plan arrays in React; always load from API.
