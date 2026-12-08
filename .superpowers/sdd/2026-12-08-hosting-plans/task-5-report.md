Status: completed

Implemented:
- Added `frontend/src/admin/AdminHosting.jsx` with controlled sections for published state, SEO, hero, billing periods, plans, pricing, FAQs, save flow, and `/hosting` link.
- Added admin route in `frontend/src/App.jsx`.
- Added Hosting link in `frontend/src/layouts/AdminLayout.jsx`.
- Re-exported `AdminHosting` from `frontend/src/admin/index.js`.

Verification:
- `npm run build` in `frontend` passed.

Notes:
- Live save/product sync was not verified against a running admin + MySQL environment in this session.
- The UI is built to load defaults from `adminHosting.get()` and show the required first-save sync note.

Review fix round 1:
- Frontend GET failure no longer falls back to local defaults for editing; the editor keeps `config` empty, shows the load error, disables Save, and exposes Reload until a successful GET.
- Plan removal now soft-disables plans in `AdminHosting` instead of deleting them from the config array, so server sync can deactivate orphaned products.
- Existing period IDs are now read-only; new periods can be added, derive an ID from their label if needed, and lock after a successful save.
- Backend hosting sync now deactivates any `hosting-*` product not present in the current enabled SKU set, covering removed plans and removed pricing periods.

Round 1 verification:
- `php -l backend/api/admin/hosting/index.php` passed.
- `npm run build` in `frontend` passed.
