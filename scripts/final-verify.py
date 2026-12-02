#!/usr/bin/env python3
import json, re, urllib.request
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

ROOT = Path(r"D:\Websites\shop hedztech")
BASE = "https://shop.hedztech.com"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def fetch_all():
    rows = []
    off = 0
    while True:
        chunk = get(f"/api/products/index.php?limit=100&offset={off}").get("data") or []
        rows.extend(chunk)
        if len(chunk) < 100:
            break
        off += 100
    return rows


spec = spec_from_file_location("sync", ROOT / "scripts" / "sync-sheet-products.py")
m = module_from_spec(spec)
spec.loader.exec_module(m)
sheet = m.parse_sheet(ROOT / "ref-products.csv")
live = fetch_all()
by_norm = {}
for p in live:
    by_norm.setdefault(m.normalize_key(p["name"]), []).append(p)

matched_price_ok = 0
matched_price_diff = []
missing = []
with_image = 0
without_image = 0

for s in sheet:
    if s["sold_out"]:
        # sold-out may be listed with 0 price
        cands = by_norm.get(s["norm"]) or []
        if not cands:
            # try containment
            cands = [p for n, ps in by_norm.items() for p in ps if s["norm"][:30] in n or n[:30] in s["norm"]]
        if cands:
            matched_price_ok += 1
        else:
            missing.append(s["name"] + " [sold out]")
        continue
    cands = by_norm.get(s["norm"]) or []
    if not cands:
        # soft
        cands = []
        for n, ps in by_norm.items():
            if s["norm"] == n or (len(s["norm"]) > 20 and (s["norm"] in n or n in s["norm"])):
                cands.extend(ps)
    if not cands:
        missing.append(s["name"])
        continue
    p = cands[0]
    live_price = float(p.get("price_min") or 0)
    if abs(live_price - float(s["price"])) < 1:
        matched_price_ok += 1
    else:
        matched_price_diff.append((s["name"], s["price"], live_price, p["id"]))
    img = p.get("image_url") or ""
    if img:
        with_image += 1
    else:
        without_image += 1

# image URL health sample
import urllib.error
ok_img = 0
bad_img = 0
for p in live[:30]:
    img = p.get("image_url") or ""
    if not img:
        bad_img += 1
        continue
    try:
        req = urllib.request.Request(img, headers={"User-Agent": UA}, method="HEAD")
        with urllib.request.urlopen(req, timeout=20) as r:
            ctype = r.headers.get("Content-Type", "")
            if "image" in ctype or "octet" in ctype or r.status == 200:
                ok_img += 1
            else:
                bad_img += 1
    except Exception:
        # GET fallback
        try:
            req = urllib.request.Request(img, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20) as r:
                ctype = r.headers.get("Content-Type", "")
                ok_img += 1 if ("image" in ctype or r.status == 200) else 0
                bad_img += 0 if "image" in ctype else 1
        except Exception:
            bad_img += 1

# refresh sitemap
xml = urllib.request.urlopen(urllib.request.Request(BASE + "/backend/sitemap.php", headers={"User-Agent": UA}), timeout=60).read()
print("LIVE_PRODUCTS", len(live))
print("SHEET_PRODUCTS", len(sheet))
print("PRICE_OK", matched_price_ok)
print("PRICE_DIFF", len(matched_price_diff))
print("MISSING", len(missing))
print("MISSING_LIST", missing[:20])
print("PRICE_DIFF_SAMPLE", matched_price_diff[:10])
print("IMG_WITH", with_image, "IMG_WITHOUT", without_image)
print("IMG_SAMPLE_OK", ok_img, "BAD", bad_img)
print("SITEMAP_URLS", xml.count(b"<url>"))

# upload sitemap
import ftplib, io
cfg = json.load(open(ROOT / "deploy" / "ftp-config.json", encoding="utf-8"))
ftp = ftplib.FTP_TLS()
ftp.connect(cfg["host"], cfg.get("port", 21), timeout=30)
ftp.login(cfg["username"], cfg["password"])
ftp.prot_p()
ftp.storbinary("STOR /sitemap.xml", io.BytesIO(xml))
ftp.quit()
print("SITEMAP_UPLOADED")
