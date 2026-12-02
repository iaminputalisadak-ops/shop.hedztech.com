#!/usr/bin/env python3
"""Verify sheet coverage, retry failed price updates, set cover images, refresh sitemap."""
from __future__ import annotations

import csv
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote

ROOT = Path(r"D:\Websites\shop hedztech")
CSV_PATH = ROOT / "ref-products.csv"
BASE = "https://shop.hedztech.com"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
TOKEN = "sheet-sync-token-20261202"


def api_get(path: str):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def api_json(method: str, path: str, payload: dict):
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BASE + path,
        data=body,
        method=method,
        headers={
            "User-Agent": UA,
            "Content-Type": "application/json",
            "Authorization": f"Bearer {TOKEN}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")
        try:
            data = json.loads(raw)
        except Exception:
            data = {"message": raw[:400]}
        return e.code, data


def clean_name(name: str) -> str:
    name = (name or "").strip().replace("🔥", "").replace("Hot Sale", "")
    return re.sub(r"\s+", " ", name).strip(" ,")


def parse_price(raw: str):
    s = (raw or "").strip()
    if not s:
        return None, False
    if "sold out" in s.lower():
        return None, True
    s = re.sub(r"(?i)npr\s*", "", s).replace(",", "").replace(" ", "")
    m = re.search(r"(\d+(?:\.\d+)?)", s)
    return (float(m.group(1)), False) if m else (None, False)


def normalize_key(name: str) -> str:
    s = clean_name(name).lower()
    s = s.replace("enrerprise", "enterprise").replace("mac key", "mak key")
    s = s.replace("office 365", "microsoft 365")
    s = s.replace("professional plus", "pro plus")
    s = re.sub(r"windows\s*10\s*/\s*11", "windows 10 11", s)
    s = re.sub(r"windows\s*11\s*/\s*10", "windows 10 11", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def fetch_all():
    rows = []
    off = 0
    while True:
        data = api_get(f"/api/products/index.php?limit=100&offset={off}")
        chunk = data.get("data") or []
        rows.extend(chunk)
        if len(chunk) < 100:
            break
        off += 100
    return rows


def cover_url(name: str, slug: str) -> str:
    return f"{BASE}/backend/cover.php?title={quote(name)}&slug={quote(slug or 'product')}"


def main():
    # Deploy fixed update.php first
    print("Uploading fixed update.php...")
    import ftplib, io
    cfg = json.load(open(ROOT / "deploy" / "ftp-config.json", encoding="utf-8"))
    ftp = ftplib.FTP_TLS()
    ftp.connect(cfg["host"], cfg.get("port", 21), timeout=30)
    ftp.login(cfg["username"], cfg["password"])
    ftp.prot_p()
    data = open(ROOT / "backend" / "api" / "admin" / "products" / "update.php", "rb").read()
    ftp.storbinary("STOR /backend/admin/products/update.php", io.BytesIO(data))
    # also nested copy if present
    try:
        ftp.storbinary("STOR /backend/api/admin/products/update.php", io.BytesIO(data))
    except Exception:
        pass
    ftp.quit()
    print("update.php uploaded")

    live = fetch_all()
    by_norm = {}
    for p in live:
        by_norm.setdefault(normalize_key(p["name"]), []).append(p)
    print("live", len(live))

    # Retry key sheet price updates from sync report
    report = json.loads((ROOT / "sync-report.json").read_text(encoding="utf-8"))
    retried = 0
    for u in report.get("updates") or []:
        sheet_name = u["sheet_name"]
        sheet_price = u["sheet_price"]
        if sheet_price is None:
            continue
        key = normalize_key(sheet_name)
        candidates = by_norm.get(key) or []
        # also try live_name key
        if not candidates:
            candidates = by_norm.get(normalize_key(u["live_name"])) or []
        for p in candidates:
            if abs(float(p.get("price_min") or 0) - float(sheet_price)) < 1:
                continue
            payload = {
                "id": p["id"],
                "name": sheet_name,
                "price_min": sheet_price,
                "price_max": sheet_price,
                "variants": [{"name": "Standard", "price": sheet_price, "stock": 100}],
            }
            if p.get("image_url") and "cover.php" not in (p.get("image_url") or ""):
                payload["image_url"] = p["image_url"]
            else:
                payload["image_url"] = cover_url(sheet_name, p.get("slug") or "")
            code, resp = api_json("PUT", "/api/admin/products/update.php", payload)
            print("retry", p["id"], sheet_name[:40], sheet_price, code, resp.get("success"))
            retried += 1
            time.sleep(0.05)
    print("retried", retried)

    # Ensure every active product has a usable image_url (cover fallback is fine)
    live = fetch_all()
    fixed_img = 0
    for p in live:
        img = p.get("image_url") or ""
        if img and "cover.php" not in img and "/uploads/" in img:
            continue
        if img and "cover.php" in img:
            continue
        # empty image → set cover
        payload = {
            "id": p["id"],
            "image_url": cover_url(p["name"], p.get("slug") or "product"),
        }
        code, resp = api_json("PUT", "/api/admin/products/update.php", payload)
        if code == 200 and resp.get("success"):
            fixed_img += 1
        time.sleep(0.03)
    print("images set", fixed_img)

    # Coverage check vs sheet names (rough)
    live = fetch_all()
    live_norms = {normalize_key(p["name"]) for p in live}
    # parse sheet names quickly
    from importlib.util import spec_from_file_location, module_from_spec
    spec = spec_from_file_location("sync", ROOT / "scripts" / "sync-sheet-products.py")
    m = module_from_spec(spec)
    spec.loader.exec_module(m)
    sheet = m.parse_sheet(CSV_PATH)
    missing = [s for s in sheet if s["norm"] not in live_norms]
    # also allow soft containment
    soft_missing = []
    for s in missing:
        if any(s["norm"] in ln or ln in s["norm"] for ln in live_norms if abs(len(ln) - len(s["norm"])) < 20):
            continue
        soft_missing.append(s["name"])
    print("sheet", len(sheet), "exact missing", len(missing), "soft missing", len(soft_missing))
    print("soft missing sample:", soft_missing[:15])

    # Refresh sitemap
    req = urllib.request.Request(BASE + "/backend/sitemap.php", headers={"User-Agent": UA})
    xml = urllib.request.urlopen(req, timeout=60).read()
    print("sitemap urls", xml.count(b"<url>"), "bytes", len(xml))
    cfg = json.load(open(ROOT / "deploy" / "ftp-config.json", encoding="utf-8"))
    ftp = ftplib.FTP_TLS()
    ftp.connect(cfg["host"], cfg.get("port", 21), timeout=30)
    ftp.login(cfg["username"], cfg["password"])
    ftp.prot_p()
    ftp.storbinary("STOR /sitemap.xml", io.BytesIO(xml))
    ftp.quit()
    print("sitemap uploaded")

    out = {
        "live_total": len(live),
        "sheet_total": len(sheet),
        "exact_missing": len(missing),
        "soft_missing": soft_missing[:40],
        "images_fixed": fixed_img,
        "retried": retried,
    }
    (ROOT / "sync-verify.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False)[:1500])


if __name__ == "__main__":
    main()
