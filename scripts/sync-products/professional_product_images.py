#!/usr/bin/env python3
"""
Generate professional product images:
AI packaging base photo + clean title/price label overlay, then upload to live shop.
"""
from __future__ import annotations

import io
import json
import re
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))

from backfill_seo_images import api_json, api_upload  # noqa: E402
from common import OUT_DIR, fetch_all_products, live_unit_price, write_json  # noqa: E402

ASSETS = Path(__file__).resolve().parent / "assets"
SIZE = 1200

BASE_MAP = {
    "windows": "base-windows-box.jpg",
    "bundle-keys": "base-windows-box.jpg",
    "windows-enterprise": "base-windows-box.jpg",
    "microsoft-365-office-365": "base-office-box.jpg",
    "office-2024": "base-office-box.jpg",
    "office-2021": "base-office-box.jpg",
    "office-2019": "base-office-box.jpg",
    "office-2016-2013-2010": "base-office-box.jpg",
    "ms-office": "base-office-box.jpg",
    "project": "base-office-box.jpg",
    "visio": "base-office-box.jpg",
    "access": "base-office-box.jpg",
    "antivirus-security": "base-security-box.jpg",
    "antivirus": "base-security-box.jpg",
    "adobe-products": "base-creative-box.jpg",
    "design-editing": "base-creative-box.jpg",
    "creative-video-tools": "base-creative-box.jpg",
    "canva": "base-creative-box.jpg",
    "coreldraw": "base-creative-box.jpg",
    "invideo": "base-creative-box.jpg",
    "design-architecture-software": "base-cad-box.jpg",
    "server-sql": "base-cad-box.jpg",
    "vmware-virtualization": "base-cad-box.jpg",
    "parallel-desktop": "base-cad-box.jpg",
    "power-bi": "base-cad-box.jpg",
}


def font(size: int, bold: bool = False):
    paths = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, max_w: int, max_lines: int = 3) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) >= max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines and len(" ".join(words)) > len(" ".join(lines)):
        lines[-1] = lines[-1].rstrip(" .,") + "…"
    return lines


def pick_base(category_slug: str, name: str) -> Path:
    slug = (category_slug or "").lower()
    low = (name or "").lower()
    if slug in BASE_MAP:
        return ASSETS / BASE_MAP[slug]
    if any(k in low for k in ("windows", "win 10", "win 11")):
        return ASSETS / "base-windows-box.jpg"
    if any(k in low for k in ("office", "microsoft 365", "excel", "word", "outlook", "project", "visio")):
        return ASSETS / "base-office-box.jpg"
    if any(k in low for k in ("norton", "mcafee", "antivirus", "kaspersky", "quick heal")):
        return ASSETS / "base-security-box.jpg"
    if any(k in low for k in ("adobe", "photoshop", "illustrator", "premiere", "canva", "corel")):
        return ASSETS / "base-creative-box.jpg"
    if any(k in low for k in ("autodesk", "autocad", "revit", "solidworks", "sketchup", "v-ray", "vray", "archicad")):
        return ASSETS / "base-cad-box.jpg"
    return ASSETS / "base-generic-box.jpg"


def short_title(name: str) -> str:
    s = re.sub(r"[🔥]+", "", name or "").strip()
    s = re.sub(r"\s+", " ", s)
    # Prefer readable length for card
    if len(s) <= 64:
        return s
    return s[:61].rstrip(" -,/") + "…"


def make_professional_card(name: str, price: float | None, category_slug: str = "") -> bytes:
    base_path = pick_base(category_slug, name)
    if not base_path.exists():
        raise FileNotFoundError(base_path)

    img = Image.open(base_path).convert("RGB")
    img = img.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    # Slight polish
    img = ImageEnhance.Contrast(img).enhance(1.05)
    img = ImageEnhance.Color(img).enhance(1.04)

    overlay = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Soft vignette bottom for readability
    for y in range(720, SIZE):
        a = int(210 * ((y - 720) / (SIZE - 720)) ** 1.35)
        od.line([(0, y), (SIZE, y)], fill=(8, 16, 28, min(a, 210)))

    # Glass label panel
    panel = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle((56, 780, SIZE - 56, SIZE - 56), radius=28, fill=(255, 255, 255, 228))
    # Accent bar
    pd.rounded_rectangle((56, 780, 72, SIZE - 56), radius=12, fill=(30, 182, 240, 255))
    overlay = Image.alpha_composite(overlay, panel)

    # Brand chip
    pd2 = ImageDraw.Draw(overlay)
    pd2.rounded_rectangle((88, 802, 390, 846), radius=14, fill=(15, 42, 71, 255))
    brand_f = font(22, True)
    pd2.text((104, 808), "Nepal TechGuard", fill=(255, 255, 255, 255), font=brand_f)

    title = short_title(name)
    title_f = font(42, True)
    lines = wrap(pd2, title, title_f, SIZE - 180, max_lines=3)
    y = 868
    for line in lines:
        pd2.text((96, y), line, fill=(15, 23, 42, 255), font=title_f)
        y += 50

    # Price + delivery row
    price_f = font(34, True)
    meta_f = font(22, False)
    if price and price > 0:
        price_txt = f"Rs. {int(price):,}"
        pd2.text((96, SIZE - 118), price_txt, fill=(14, 116, 144, 255), font=price_f)
    else:
        pd2.text((96, SIZE - 118), "License key", fill=(71, 85, 105, 255), font=price_f)
    pd2.text((96, SIZE - 78), "Genuine key · Instant delivery in Nepal", fill=(71, 85, 105, 255), font=meta_f)

    out = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    # Tiny sharpen
    out = out.filter(ImageFilter.UnsharpMask(radius=1.2, percent=110, threshold=2))

    buf = io.BytesIO()
    quality = 85
    out.save(buf, format="JPEG", quality=quality, optimize=True)
    data = buf.getvalue()
    while len(data) > 180_000 and quality > 60:
        quality -= 5
        buf = io.BytesIO()
        out.save(buf, format="JPEG", quality=quality, optimize=True)
        data = buf.getvalue()
    return data


def main() -> None:
    # Priority categories first, then the rest
    priority = {
        "bundle-keys",
        "windows",
        "windows-enterprise",
        "microsoft-365-office-365",
        "office-2024",
        "office-2021",
        "office-2019",
        "office-2016-2013-2010",
    }
    live = fetch_all_products()
    live.sort(key=lambda p: (0 if (p.get("category_slug") or "") in priority else 1, p["id"]))

    print(f"Generating professional images for {len(live)} products...")
    updated = 0
    errors = []
    log = []

    for i, p in enumerate(live, 1):
        slug = p.get("slug") or f"product-{p['id']}"
        cat = p.get("category_slug") or ""
        price = live_unit_price(p)
        try:
            jpeg = make_professional_card(p["name"], price, cat)
        except Exception as e:
            errors.append({"id": p["id"], "stage": "generate", "error": str(e)})
            print(f"[{i}/{len(live)}] GEN FAIL {p['id']} {e}")
            continue

        url = api_upload(jpeg, f"{slug}-pro.jpg")
        if not url:
            errors.append({"id": p["id"], "stage": "upload"})
            print(f"[{i}/{len(live)}] UPLOAD FAIL {p['id']}")
            continue

        code, resp = api_json(
            "POST",
            "/api/admin/products/update.php",
            {"id": p["id"], "image_url": url},
        )
        ok = code == 200 and resp.get("success")
        if ok:
            updated += 1
            if i <= 30 or i % 25 == 0 or cat in priority:
                print(f"[{i}/{len(live)}] OK {p['id']} [{cat}] {p['name'][:48]}")
        else:
            errors.append({"id": p["id"], "stage": "update", "code": code, "resp": resp})
            print(f"[{i}/{len(live)}] UPDATE FAIL {p['id']}")
        log.append({"id": p["id"], "ok": ok, "url": url, "category": cat, "name": p["name"]})
        time.sleep(0.08)

    summary = {"updated": updated, "total": len(live), "error_count": len(errors), "errors": errors[:20]}
    write_json(OUT_DIR / "professional-images-summary.json", {"summary": summary, "log": log})
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
