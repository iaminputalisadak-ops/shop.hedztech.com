# Plan: Add WhatsApp Icon and Admin-Configurable WhatsApp Link

## Overview
Implement a configurable WhatsApp button on the public storefront and allow the admin to manage the WhatsApp link from the Admin Settings panel. Settings will be read from the existing `site_settings` system (public + admin APIs).

## Current State
- Public settings API: `backend/api/settings/index.php` returns `site_settings.settings_json`. Default settings include `contact_phone`, but no `whatsapp_url`/`whatsapp_link`.
- Admin settings update API: `backend/api/admin/settings/update.php` merges and saves `settings_json` (merges partial updates; supports `contact_*`, `social_links`, `policy_links`, `info_links`, `company_name`, `copyright_*`, `payment_methods`, `page_contents` etc.). Need to add support for WhatsApp field.
- Admin UI: `frontend/src/admin/AdminSettings.jsx` has forms for contact, social links, policies, info links, etc. No WhatsApp input.
- Storefront layout: `frontend/src/layouts/StoreLayout.jsx` renders header/footer. Needs a WhatsApp floating/icon button (accessible, opens WhatsApp link in new tab).
- Branding: HEDZTech Shop uses #1EB6F0 accent.

## Goals
1. Add WhatsApp link to settings (backend + frontend).
2. Add WhatsApp icon/button to storefront (visible and accessible).
3. Allow admin to update WhatsApp link from Admin Settings.
4. Preserve existing behavior and settings structure.

## Design

### Backend
1. **Public API** (`backend/api/settings/index.php`)
- Add default `whatsapp_url` (string). Suggest default empty string or placeholder like `https://wa.me/` or full number. Use empty string safe default.
- Example in `getDefaultSettings()`: `'whatsapp_url' => ''` (or existing contact can inform default; better add explicit).

2. **Admin API** (`backend/api/admin/settings/update.php`)
- Update `updateSettings()` to accept and persist `whatsapp_url`. Check if key exists in `$_POST` (or JSON body) and merge into `$merged`.
- Sanitize as URL/string (trim). Keep consistent with other fields.

3. **Settings schema**: Extend `settings_json` with `whatsapp_url` (string). Backward compatible (missing key returns undefined on frontend; we’ll handle fallback).

### Frontend - Admin
1. **AdminSettings.jsx**
- Add state field: `whatsappUrl` (from settings).
- Load into form state when settings fetched.
- Add input field in Settings form (Contact/Social section or dedicated section). Label: "WhatsApp URL" or "WhatsApp Link". Help text: e.g. `https://wa.me/1234567890` or full link.
- Include in payload on save: send `whatsapp_url` to admin settings update endpoint.
- Handle validation (optional URL format; allow empty to disable).

### Frontend - Storefront
1. **StoreLayout.jsx** (and possibly other layouts if needed)
- Fetch settings via `/api/settings/index.php` (already pattern in app? StoreLayout likely consumes settings or can fetch). Check existing usage: StoreLayout shows footer with contact/social; may read settings. If not fetched, fetch on mount.
- Add WhatsApp floating button/icon. Placement: bottom-right (common), accessible, with aria-label "Chat on WhatsApp".
- Link: use `settings.whatsapp_url` if valid non-empty; otherwise don’t render (or hide). Open in new tab (`target="_blank" rel="noopener noreferrer"`).
- Icon: use SVG (WhatsApp) matching brand style (#25D366 official or themed). Keep consistent with existing icons.
- Styling: add CSS in `frontend/src/index.css` or scoped classes. Use accent if themed, but WhatsApp green is recognizable.
- Mobile-friendly, z-index above content.

2. **Styles** (`frontend/src/index.css`)
- Add `.whatsapp-float` styles (position fixed, bottom-6 right-6, z-50, etc.). Include hover/focus states.

## Data Model
Settings JSON additions:
```json
{
  "whatsapp_url": "https://wa.me/9779800000000"
}
```

## Implementation Steps
1. Backend: Update `settings/index.php` defaults (add whatsapp_url).
2. Backend: Update `admin/settings/update.php` to persist whatsapp_url.
3. Frontend Admin: Add whatsapp_url field to AdminSettings form/state/save.
4. Frontend Store: Add WhatsApp button in StoreLayout, fetch settings, render conditionally.
5. Frontend Styles: Add WhatsApp float styles.
6. Build frontend (`npm run build` in frontend) and sync built assets to `backend/uploads/assets/` and `backend/api/index.php` (per existing workflow in repo).
7. Test: admin can save WhatsApp link; storefront shows icon linking correctly.

## Validation
- [ ] Public `/api/settings` returns whatsapp_url (default empty).
- [ ] Admin save updates whatsapp_url in DB.
- [ ] Storefront hides WhatsApp when empty; shows when set.
- [ ] Link opens correctly in new tab.
- [ ] No console errors; responsive on mobile/desktop.
- [ ] Existing settings unchanged.

## Risks
- Backward compatibility: missing key handled gracefully.
- URL format: allow any string saved by admin (flexible).

## Open Questions
1. Placement: fixed bottom-right vs in header/contact? Default bottom-right floating button (common UX).
2. Default value: empty string (hide until configured). OK?
3. Label in admin: "WhatsApp URL" (clear). OK?

## Affected Files
- `backend/api/settings/index.php` (defaults)
- `backend/api/admin/settings/update.php` (persist)
- `frontend/src/admin/AdminSettings.jsx` (UI)
- `frontend/src/layouts/StoreLayout.jsx` (UI)
- `frontend/src/index.css` (styles)
- Rebuild + sync assets (frontend build output)

This plan is implementation-ready.
