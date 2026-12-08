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
