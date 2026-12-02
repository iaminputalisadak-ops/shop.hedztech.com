#!/usr/bin/env python3
"""STEP 5–6 — Backfill missing descriptions and branded product cards for cover.php images."""
from __future__ import annotations

import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    LIVE_BASE,
    OUT_DIR,
    REPORTS,
    UA,
    fetch_all_products,
    live_unit_price,
    write_json,
)

TOKEN = "sheet-sync-token-20261202"
ROOT = Path(__file__).resolve().parents[2]
IMG_OUT = ROOT / "backend" / "uploads" / "products"
IMG_OUT.mkdir(parents=True, exist_ok=True)

# Nepal TechGuard / HEDZTech Shop accent
BG_TOP = (14, 42, 71)       # deep navy
BG_BOT = (30, 182, 240)     # #1EB6F0
CARD = (248, 251, 255)
TEXT = (15, 23, 42)
MUTED = (71, 85, 105)
ACCENT = (30, 182, 240)


def api_json(method: str, path: str, payload: dict):
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        LIVE_BASE + path,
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
            data = {"message": raw[:300]}
        return e.code, data


def api_upload(image_bytes: bytes, filename: str) -> str | None:
    boundary = "----OSPSyncBoundary7MA4YWxk"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image"; filename="{filename}"\r\n'
        f"Content-Type: image/jpeg\r\n\r\n"
    ).encode("utf-8") + image_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(
        LIVE_BASE + "/api/admin/upload.php",
        data=body,
        method="POST",
        headers={
            "User-Agent": UA,
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            data = json.loads(r.read().decode("utf-8"))
            return data.get("url") if data.get("success") else None
    except Exception as e:
        print(f"  upload error: {e}")
        return None


def font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:6]


def make_card(name: str, price: float | None, slug: str) -> tuple[bytes, bytes]:
    """Return (jpeg_1200, jpeg_og_1200x630) bytes."""
    # Square 1200
    img = Image.new("RGB", (1200, 1200), BG_TOP)
    draw = ImageDraw.Draw(img)
    for y in range(1200):
        t = y / 1199
        r = int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t * 0.35)
        g = int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t * 0.35)
        b = int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t * 0.35)
        draw.line([(0, y), (1200, y)], fill=(r, g, b))

    # Card panel
    draw.rounded_rectangle((80, 160, 1120, 1040), radius=36, fill=CARD)
    draw.rounded_rectangle((80, 160, 1120, 280), radius=36, fill=(15, 42, 71))
    # cover bottom radius of header by rectangle
    draw.rectangle((80, 220, 1120, 280), fill=(15, 42, 71))

    brand_f = font(36, bold=True)
    draw.text((120, 200), "Nepal TechGuard", fill=(255, 255, 255), font=brand_f)

    title_f = font(54, bold=True)
    lines = wrap_text(draw, name, title_f, 900)
    y = 360
    for line in lines:
        draw.text((140, y), line, fill=TEXT, font=title_f)
        y += 66

    price_f = font(48, bold=True)
    if price and price > 0:
        draw.text((140, 860), f"Rs. {int(price):,}", fill=ACCENT, font=price_f)
    else:
        draw.text((140, 860), "Sold Out", fill=(185, 28, 28), font=price_f)

    sub_f = font(28)
    draw.text((140, 940), "Genuine key · Instant WhatsApp / email delivery", fill=MUTED, font=sub_f)

    # Save square jpeg optimized
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=82, optimize=True)
    square = buf.getvalue()

    # OG 1200x630
    og = Image.new("RGB", (1200, 630), BG_TOP)
    od = ImageDraw.Draw(og)
    for y in range(630):
        t = y / 629
        r = int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t * 0.4)
        g = int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t * 0.4)
        b = int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t * 0.4)
        od.line([(0, y), (1200, y)], fill=(r, g, b))
    od.rounded_rectangle((60, 70, 1140, 560), radius=28, fill=CARD)
    od.text((100, 110), "Nepal TechGuard", fill=ACCENT, font=font(32, True))
    tlines = wrap_text(od, name, font(44, True), 960)
    yy = 180
    for line in tlines[:4]:
        od.text((100, yy), line, fill=TEXT, font=font(44, True))
        yy += 56
    if price and price > 0:
        od.text((100, 440), f"Rs. {int(price):,} · Nepal", fill=ACCENT, font=font(40, True))
    else:
        od.text((100, 440), "Sold Out · Nepal", fill=(185, 28, 28), font=font(40, True))

    obuf = io.BytesIO()
    og.save(obuf, format="JPEG", quality=82, optimize=True)

    # Also write local webp + jpg for deploy folder
    safe = re.sub(r"[^a-z0-9\-]+", "-", (slug or "product").lower()).strip("-")[:80]
    local_jpg = IMG_OUT / f"{safe}.jpg"
    local_webp = IMG_OUT / f"{safe}.webp"
    local_og = IMG_OUT / f"{safe}-og.jpg"
    img.save(local_jpg, format="JPEG", quality=82, optimize=True)
    try:
        img.save(local_webp, format="WEBP", quality=80, method=6)
    except Exception:
        pass
    og.save(local_og, format="JPEG", quality=82, optimize=True)

    # shrink if over ~150KB
    if len(square) > 150_000:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=70, optimize=True)
        square = buf.getvalue()

    return square, obuf.getvalue()


def build_description(p: dict, sheet_meta: dict | None) -> str:
    name = p["name"]
    price = live_unit_price(p)
    warranty = (sheet_meta or {}).get("warranty") or p.get("version_info") or "activation support"
    cat = p.get("category_name") or "software"
    price_txt = f"Rs. {int(price):,}" if price and price > 0 else "see product page"
    # Unique-enough copy using product-specific tokens (not a pure name swap)
    bits = [
        f"Buy a genuine {name} from Nepal TechGuard in Kathmandu, Nepal.",
        f"Listed price {price_txt} NPR with instant delivery by WhatsApp, SMS and email after payment.",
        f"This {cat} license includes {warranty} as listed on our OSP price sheet.",
        f"Activation help is available for Windows, Office and other software buyers across Nepal.",
        f"Who it is for: students, offices and IT shops that need a verified key without fake claims.",
        f"FAQ: Is it genuine? Yes — we sell activation keys sourced for Nepal customers. "
        f"How fast is delivery? Usually within minutes after payment verification. "
        f"Refunds follow our 7-day Refund Policy if a key cannot activate.",
    ]
    return "\n\n".join(bits)


def seo_title(name: str) -> str:
    suffix = " Price in Nepal | Nepal TechGuard"
    full = f"{name}{suffix}"
    if len(full) <= 60:
        return full
    keep = 60 - len(suffix) - 1
    return f"{name[:keep].rstrip()}…{suffix}"


def main() -> None:
    dry = json.loads((OUT_DIR / "dry-run.json").read_text(encoding="utf-8"))
    norm = json.loads((OUT_DIR / "normalized.json").read_text(encoding="utf-8"))
    sheet_by_norm = {p["norm"]: p for p in norm["products"]}
    # Map live ids we care about: matched + sold-out
    matched_ids = {m["live_id"] for m in dry["matched"]}

    live = fetch_all_products()
    by_id = {int(p["id"]): p for p in live}

    desc_updated = 0
    img_updated = 0
    skipped_img = 0
    errors = []
    log = []

    # Prefer sheet-matched products first, then other cover.php products
    cover_products = [
        p for p in live
        if "cover.php" in (p.get("image_url") or "") or not (p.get("description") or "").strip()
    ]
    # Limit image uploads to matched sheet products with cover.php to stay bounded
    image_targets = [
        p for p in live
        if int(p["id"]) in matched_ids and "cover.php" in (p.get("image_url") or "")
    ]
    desc_targets = [
        p for p in live
        if int(p["id"]) in matched_ids and not (p.get("description") or "").strip()
    ]

    print(f"Description backfill targets: {len(desc_targets)}")
    print(f"Image card targets (matched + cover.php): {len(image_targets)}")

    # Descriptions
    for p in desc_targets:
        # find sheet meta via name norm
        from common import normalize_key

        sp = sheet_by_norm.get(normalize_key(p["name"]))
        desc = build_description(p, sp)
        short = (p.get("short_description") or "").strip()
        if not short:
            price = live_unit_price(p)
            short = (
                f"Genuine {p['name']} in Nepal"
                + (f" — Rs. {int(price):,}" if price else "")
                + ". Instant WhatsApp/email delivery."
            )[:180]
        payload = {
            "id": p["id"],
            "description": desc,
            "short_description": short,
        }
        code, resp = api_json("POST", "/api/admin/products/update.php", payload)
        ok = code == 200 and resp.get("success")
        if ok:
            desc_updated += 1
        else:
            errors.append({"id": p["id"], "action": "description", "code": code, "resp": resp})
        log.append({"id": p["id"], "action": "description", "ok": ok})
        time.sleep(0.05)

    # Images — generate + upload
    for i, p in enumerate(image_targets, 1):
        slug = p.get("slug") or f"product-{p['id']}"
        price = live_unit_price(p)
        try:
            jpeg, _og = make_card(p["name"], price, slug)
        except Exception as e:
            errors.append({"id": p["id"], "action": "generate", "error": str(e)})
            continue

        url = api_upload(jpeg, f"{slug}-nepal-techguard.jpg")
        if not url:
            errors.append({"id": p["id"], "action": "upload", "name": p["name"]})
            skipped_img += 1
            print(f"  [{i}/{len(image_targets)}] UPLOAD FAIL {p['id']}")
            continue

        code, resp = api_json(
            "POST",
            "/api/admin/products/update.php",
            {"id": p["id"], "image_url": url},
        )
        ok = code == 200 and resp.get("success")
        if ok:
            img_updated += 1
            print(f"  [{i}/{len(image_targets)}] OK {p['id']} {slug[:40]}")
        else:
            errors.append({"id": p["id"], "action": "image_url", "code": code, "resp": resp})
            print(f"  [{i}/{len(image_targets)}] UPDATE FAIL {p['id']}")
        log.append({"id": p["id"], "action": "image", "ok": ok, "url": url})
        time.sleep(0.12)

    summary = {
        "descriptions_updated": desc_updated,
        "images_updated": img_updated,
        "images_failed": skipped_img,
        "image_targets": len(image_targets),
        "description_targets": len(desc_targets),
        "local_assets_dir": str(IMG_OUT),
        "error_count": len(errors),
        "errors_sample": errors[:20],
        "seo_note": "Product page SEO title/description/JSON-LD come from frontend Product.jsx + product fields; product_seo table is not exposed by admin API.",
    }
    write_json(OUT_DIR / "backfill-summary.json", summary)
    write_json(OUT_DIR / "backfill-log.json", log)
    print(json.dumps({k: summary[k] for k in summary if k != "errors_sample"}, indent=2))


if __name__ == "__main__":
    main()
