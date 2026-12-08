# Web Hosting Plans — Design Spec

**Date:** 2026-12-08  
**Site:** shop.hedztech.com  
**Status:** Approved

## Goal

Sell cloud hosting on the shop via a dedicated `/hosting` page with period toggle and plan cards (matching the provided pricing UI), NPR pricing, cart checkout **and** WhatsApp inquiry. All plan names, blurbs, prices, features, CTAs, FAQ, and hero copy are editable in the admin panel so content can change without code deploys.

## Non-goals

- Automatic cPanel/WHM provisioning or WHMCS
- Domain registration / DNS tools
- Live currency conversion (NPR amounts = same numbers as the source INR screenshots)
- Reseller panel UI (plans may be labeled Cloud; fulfillment stays manual)

## Public UX — `/hosting`

### Structure

1. **Hero** — brand-forward title + one short supporting sentence + “See plans” scroll CTA  
2. **Billing toggle** — Monthly | Annually | Triennially (default: Annually)  
3. **Three plan cards** — Arambh Cloud | Uttam Cloud (Most Popular) | Utkarsha Cloud  
4. **Per card**
   - Name + short blurb (from image copy)
   - Price for selected period: `Rs. {display_per_mo} /mo`
   - For annual/triennial: `Pay Rs. {pay_today} today` + renew note
   - Feature list (checkmarks) — exact items from source images
   - Primary CTA: **Order Now** / **Get Started** (Uttam) → add matching product to cart  
   - Secondary: **WhatsApp** → prefilled message with plan + billing period  
5. **FAQ** — short SEO block (activation time, cPanel, renewals, support) — admin-editable  
6. Store nav + footer unchanged; add **Hosting** link in main nav / footer

### Default plan content (seed)

| Plan | Blurb | Sites | Featured |
|------|-------|-------|----------|
| Arambh Cloud | Best for bloggers, new to cloud hosting, and anyone hosting a single site. | 1 Website | No |
| Uttam Cloud | Single cPanel package that lets you host multiple websites in one plan. | 5 Websites | Yes — “Most Popular”; CTA “Get Started” |
| Utkarsha Cloud | Powerful hosting package for a high-traffic single website. | Unlimited Websites | No |

**Shared features (all plans, from image):**

- {N} Website(s) / Unlimited Websites (plan-specific first line)
- Unlimited SSD Storage (FUP)
- Unlimited Bandwidth (FUP)
- Unlimited Email Accounts
- Free SSL Certificate
- Daily backups
- 24/7 Email & Ticket Support

**Default NPR pricing (same numbers as screenshots):**

| Plan | Monthly | Annually pay today (shown /mo) | Triennially pay today (shown /mo) |
|------|---------|--------------------------------|-------------------------------------|
| Arambh | 350 | 2,499 (209/mo) | 3,200 (108/mo) |
| Uttam | 750 | 5,199 (434/mo) | 6,999 (295/mo) |
| Utkarsha | 1,400 | 6,399 (534/mo) | 12,999 (562/mo) |

Monthly renew note: `Renews at Rs. {price} /mo`.  
Annual/triennial: `Renews at same price on {computed end date}` or admin-editable renew text.

### Buy flows

- **Order Now** — cart line item = selected plan × period; price charged = `pay_today` for that period; checkout uses existing shop flow; fulfillment manual after payment.  
- **WhatsApp** — opens configured `whatsapp_url` with message like: `Hi, I want to order {Plan} ({Period}) — Rs. {pay_today}`.  
- No auto-provisioning.

## Admin — full editability

### New admin section: **Hosting** (`/admin/hosting`)

Sidebar link next to Pages/Settings. Single editor for the hosting storefront so admins never need code changes for catalog content.

**Editable fields:**

| Area | What admin can change |
|------|------------------------|
| Page hero | Title, subtitle, CTA label |
| Billing periods | Labels, which periods are enabled, default period |
| Plans | Add / edit / reorder / hide plans; name; slug; blurb; badge (“Most Popular”); CTA label; sort order |
| Features | Free-form list per plan (add/remove/reorder lines) |
| Pricing | Per plan × period: `display_per_mo`, `pay_today`, renew note template |
| FAQ | Question / answer pairs (add/edit/delete/reorder) |
| SEO | Page title, meta description, canonical path |
| Visibility | Publish / unpublish hosting page |

**Save behavior:**

1. Persist hosting config JSON (see Data model).  
2. Sync shop products: ensure a **Hosting** category exists; upsert one product per enabled plan×period (SKU like `hosting-arambh-annually`) with name, price = `pay_today`, description listing features, active flag.  
3. Soft-disable products for hidden plans/periods so cart cannot buy stale SKUs.  
4. Public `/hosting` reads the same config (not hardcoded React constants).

Admins can still open synced products under **Products** for stock/images/SEO fine-tuning; Hosting admin is the source of truth for plan matrix + pricing page.

### Permissions

Same admin auth as existing panel (`admin_token`). No new roles.

## Data model

Store in `site_settings` (or dedicated `hosting_settings` row) as JSON, e.g. key `hosting_config`:

```json
{
  "published": true,
  "hero": { "title": "...", "subtitle": "...", "cta": "See plans" },
  "seo": { "title": "...", "description": "..." },
  "default_period": "annually",
  "periods": [
    { "id": "monthly", "label": "Monthly", "enabled": true },
    { "id": "annually", "label": "Annually", "enabled": true },
    { "id": "triennially", "label": "Triannually", "enabled": true }
  ],
  "plans": [
    {
      "id": "arambh",
      "name": "Arambh Cloud",
      "blurb": "...",
      "badge": null,
      "cta_label": "Order Now",
      "sort": 1,
      "enabled": true,
      "features": [
        "1 Website",
        "Unlimited SSD Storage (FUP)",
        "Unlimited Bandwidth (FUP)",
        "Unlimited Email Accounts",
        "Free SSL Certificate",
        "Daily backups",
        "24/7 Email & Ticket Support"
      ],
      "pricing": {
        "monthly": { "display_per_mo": 350, "pay_today": 350, "renew_note": "Renews at Rs. 350 /mo" },
        "annually": { "display_per_mo": 209, "pay_today": 2499, "renew_note": "Renews at same price" },
        "triennially": { "display_per_mo": 108, "pay_today": 3200, "renew_note": "Renews at same price" }
      }
    }
  ],
  "faqs": [
    { "q": "...", "a": "..." }
  ]
}
```

Public API: `GET /api/hosting` (or settings subset) returns this config.  
Admin API: `GET/PUT /api/admin/hosting` — auth required; PUT validates + saves + syncs products.

## Technical integration (existing stack)

- **Frontend:** Vite/React route `/hosting` under `StoreLayout`; admin route `/admin/hosting`.  
- **Nav:** Hosting link in store header/footer (and optionally homepage teaser — phase 2).  
- **Cart:** reuse existing add-to-cart by product id from synced SKUs.  
- **WhatsApp:** reuse `ProductWhatsAppButton` / `whatsapp_url` from site settings.  
- **SEO:** page meta + optional FAQ JSON-LD from admin FAQ list; include `/hosting` in sitemap.  
- **Deploy:** normal `npm run deploy:cpanel` after build; seed config once via migration/API seed.

## Visual direction

Match the provided dark pricing-card reference for the pricing block (toggle + three cards, popular highlight), while staying consistent with existing shop chrome (header/footer/fonts/tokens). Do not invent a separate purple/glow theme; use site accent tokens. Mobile: stacked cards, sticky or top toggle.

## Acceptance criteria

1. `/hosting` shows three plans with image features and NPR prices; period toggle updates displayed and pay-today amounts.  
2. Order Now adds the correct plan×period product at `pay_today` NPR.  
3. WhatsApp opens with plan + period prefilled.  
4. Admin Hosting screen can edit hero, periods, plans, features, prices, FAQ, SEO and save without code changes.  
5. Saving syncs/disables Hosting products so cart stays in sync.  
6. Unpublished hosting page returns a friendly unavailable state (or redirect) for public visitors; admin can still edit.  
7. Seed defaults match the tables in this spec on first install.

## Out of scope / later

- Homepage hosting teaser strip  
- Compare-table view  
- Auto renew reminders / invoices  
- Multi-currency
