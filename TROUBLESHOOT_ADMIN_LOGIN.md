# Troubleshooting Guide: Admin Panel Login Issues

## Quick Check (Current State)
- Database: admin user exists (username=admin, email=admin@pcwnepal.com)
- Password hash: matches "password" (verified with password_verify)
- API: /api/auth/login.php returns success with token when tested locally

Credentials: username=admin, password=password

## Common Issues & Fixes

### 1. Wrong Credentials
- Double-check username/password - case-sensitive
- Try: admin / password
- If changed, reset via script: php scripts/set-admin-password.php

### 2. Backend Not Running
- Dev: cd backend && php -S localhost:8000 router.php
- XAMPP: ensure Apache is running

### 3. Frontend API URL Mismatch
Check frontend/.env: for dev with proxy, leave empty; for XAMPP set VITE_API_URL accordingly

### 4. CORS/Network Issues
Open DevTools (F12) -> Network tab when logging in. Check /api/auth/login.php status/response.

### 5. Clear Cache/Token
Clear localStorage (Application -> Local Storage) or try incognito mode

### 6. Database Config
Check backend/config/database.php for DB host/user/pass

### 7. Reset Password
cd backend; php ../scripts/set-admin-password.php admin password

## Test API Directly
cd backend; php -S localhost:8000 router.php
curl -X POST http://localhost:8000/api/auth/login.php -d "username=admin&password=password"

## Test Frontend
cd frontend; npm run dev; open http://localhost:5173/admin
