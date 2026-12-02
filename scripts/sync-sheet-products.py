#!/usr/bin/env python3
"""Sync Google Sheet product catalog into shop.hedztech.com."""
from __future__ import annotations

import csv
import json
import re
import time
import urllib.error
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(r"D:\Websites\shop hedztech")
CSV_PATH = ROOT / "ref-products.csv"
OUT_REPORT = ROOT / "sync-report.json"
BASE = "https://shop.hedztech.com"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
TOKEN = "sheet-sync-token-20261202"
DRY_RUN = False  # set True to only report

# family header (col0) -> category slug
FAMILY_CATEGORY = {
    "ai chatgpt": "ai-others",
    "ai gemini": "ai-others",
    "canva pro shared": "canva",
    "canva pro private": "canva",
    "canva": "canva",
    "gamma ai plus shared": "ai-others",
    "gamma ai plus private": "ai-others",
    "write human basic private": "ai-others",
    "windows": "windows",
    "win enterprise": "windows-enterprise",
    "office 365": "microsoft-365-office-365",
    "office 2024": "office-2024",
    "office 2021": "office-2021",
    "office 2019": "office-2019",
    "capcut pro shared": "creative-video-tools",
    "capcut pro": "creative-video-tools",
    "server": "server-sql",
    "youtube": "streaming-subscriptions",
    "turnitin private package 1 (5 files per 10 days, third party website)": "other",
    "turnitin private package 3 (15 files per 15 days, third party website)": "other",
    "turnitin private package 4(50 files per month, third party website)": "other",
    "vmware": "vmware-virtualization",
    "power bi": "power-bi",
    "autodesk": "design-architecture-software",
    "project": "project",
    "access": "access",
    "word excel powerpoint outlook": "office-2024",
    "designer softwares": "design-architecture-software",
    "parallel desktop": "parallel-desktop",
    "norton": "antivirus-security",
    "mcafee": "antivirus",
    "perplexity pro": "ai-others",
    "grammarly": "grammarly",
    "dazn": "streaming-subscriptions",
    "netflix": "streaming-subscriptions",
    "spotify": "streaming-subscriptions",
    "archicad": "design-architecture-software",
    "adobe": "adobe-products",
    "nitro": "nitro",
    "coreldraw key": "coreldraw",
    "corona": "design-architecture-software",
    "sketchup": "design-architecture-software",
    "v ray": "design-architecture-software",
    "camtasia": "creative-video-tools",
    "linkedin": "other",
    "ccleaner": "utility-software",
    "macrorit": "utility-software",
    "aomei": "utility-software",
    "ibm spss": "other",
    "invideo": "invideo",
    "figma": "design-editing",
    "quickbook key": "accounting-software",
}

DURATION_RE = re.compile(
    r"^\s*(\d+)\s*(Months?|Month|Year|Years|Days?)\s*$",
    re.I,
)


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
            data = {"message": raw[:300]}
        return e.code, data


def parse_price(raw: str):
    s = (raw or "").strip()
    if not s:
        return None, False
    low = s.lower()
    if "sold out" in low:
        return None, True
    s = re.sub(r"(?i)npr\s*", "", s)
    s = s.replace(",", "").replace(" ", "")
    m = re.search(r"(\d+(?:\.\d+)?)", s)
    if not m:
        return None, False
    return float(m.group(1)), False


def clean_name(name: str) -> str:
    name = (name or "").strip()
    name = name.replace("🔥", "").replace("Hot Sale", "").strip()
    name = re.sub(r"\s+", " ", name)
    return name.strip(" ,")


def slugify(name: str) -> str:
    s = name.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")[:90]


def normalize_key(name: str) -> str:
    s = clean_name(name).lower()
    s = s.replace("enrerprise", "enterprise").replace("mac key", "mak key")
    s = s.replace("office 365", "microsoft 365")
    s = s.replace("ms office", "office")
    s = s.replace("pro plus", "professional plus")
    s = s.replace("professional plus", "pro plus")
    s = re.sub(r"\bwin\b", "windows", s)
    s = re.sub(r"windows\s*10\s*/\s*11", "windows 10 11", s)
    s = re.sub(r"windows\s*11\s*/\s*10", "windows 10 11", s)
    s = re.sub(r"\bpc\b", "pc", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def extract_qty_tokens(norm: str) -> set[str]:
    """Capture device/qty markers so 1 PC never matches 5 PC / 100 PC."""
    toks = set()
    for m in re.finditer(r"\b(\d+)\s*(pc|pcs|users?|devices?|months?|years?|tb|gb)\b", norm):
        toks.add(f"{m.group(1)}{m.group(2)[0]}")  # e.g. 1p, 5p, 12m
    if re.search(r"\b(lifetime|lifelong)\b", norm):
        toks.add("life")
    return toks


def extract_years(norm: str) -> set[str]:
    return set(re.findall(r"\b(20\d{2})\b", norm))


def is_duration_only(name: str) -> bool:
    return bool(DURATION_RE.match(clean_name(name)))


def expand_duration(family_product: str, duration: str) -> str:
    d = clean_name(duration)
    m = DURATION_RE.match(d)
    if m:
        n, unit = m.group(1), m.group(2)
        unit = unit.lower()
        if unit.startswith("month"):
            unit = "Month" if n == "1" else "Months"
        elif unit.startswith("year"):
            unit = "Year" if n == "1" else "Years"
        elif unit.startswith("day"):
            unit = "Day" if n == "1" else "Days"
        d = f"{n} {unit}"
    base = clean_name(family_product)
    if not base:
        return d
    return f"{base} ({d})"


def map_category(family: str, cats_by_slug: dict) -> int | None:
    key = clean_name(family).lower()
    if key.startswith("turnitin"):
        slug = "other"
    elif key in FAMILY_CATEGORY:
        slug = FAMILY_CATEGORY[key]
    else:
        # fuzzy family match
        slug = None
        for k, v in FAMILY_CATEGORY.items():
            if k in key or key in k:
                slug = v
                break
        if not slug:
            slug = "other"
    cat = cats_by_slug.get(slug)
    return int(cat["id"]) if cat else None


def parse_sheet(path: Path) -> list[dict]:
    rows = list(csv.reader(path.open(encoding="utf-8-sig", newline="")))
    products = []
    seen = set()
    family = ""
    family_product = ""  # last full product under family, for duration rows
    skip_families = {"crack", "digital family"}

    for i, row in enumerate(rows):
        while len(row) < 4:
            row.append("")
        col0, col1, col2, col3 = [c.strip() for c in row[:4]]
        if not any([col0, col1, col2]):
            continue
        if "original software" in (col0 + col1).lower():
            continue
        if col0.lower() == "digital family" and "digital products" in col1.lower():
            continue

        # new family header?
        if col0 and not col1 and not col2:
            # unlikely; ignore
            pass

        if col0:
            fam_key = clean_name(col0).lower()
            if fam_key in skip_families or fam_key.startswith("crack"):
                family = "__SKIP__"
                family_product = ""
                continue
            family = col0
            family_product = ""

        if family == "__SKIP__":
            continue

        name_raw = col1
        if not name_raw:
            continue

        # if duration-only under a family that itself is a product line
        if is_duration_only(name_raw):
            # family may be the product line (Canva Pro shared) OR previous product
            base = family_product or family
            # if family is a section like "Windows", don't expand Windows + "1 Months"
            if clean_name(family).lower() in {
                "windows", "win enterprise", "office 365", "office 2024", "office 2021",
                "office 2019", "server", "youtube", "vmware", "power bi", "autodesk",
                "project", "access", "word excel powerpoint outlook", "designer softwares",
                "parallel desktop", "norton", "mcafee", "perplexity pro", "grammarly",
                "dazn", "netflix", "spotify", "archicad", "adobe", "nitro", "coreldraw key",
                "corona", "sketchup", "v ray", "camtasia", "linkedin", "ccleaner", "macrorit",
                "aomei", "ibm spss", "invideo", "figma", "quickbook key", "ai chatgpt",
                "ai gemini",
            } and not family_product:
                # duration without a product base — use family as product line if it looks like a product
                if clean_name(family).lower() in {
                    "canva pro shared", "canva pro private", "gamma ai plus shared",
                    "gamma ai plus private", "write human basic private", "capcut pro shared",
                    "capcut pro",
                } or "turnitin" in clean_name(family).lower():
                    name = expand_duration(family, name_raw)
                else:
                    continue
            else:
                name = expand_duration(base, name_raw)
        else:
            name = clean_name(name_raw)
            # keep family_product for following duration rows
            family_product = name
            # if family looks like product line prefix and name is short duration-ish already handled
            if family and clean_name(family).lower() not in {
                "windows", "win enterprise", "office 365", "office 2024", "office 2021",
                "office 2019", "server", "youtube", "vmware", "power bi", "autodesk",
                "project", "access", "word excel powerpoint outlook", "designer softwares",
                "parallel desktop", "norton", "mcafee", "perplexity pro", "grammarly",
                "dazn", "netflix", "spotify", "archicad", "adobe", "nitro", "coreldraw key",
                "corona", "sketchup", "v ray", "camtasia", "linkedin", "ccleaner", "macrorit",
                "aomei", "ibm spss", "invideo", "figma", "quickbook key", "ai chatgpt",
                "ai gemini", "canva",
            }:
                # for Turnitin/Canva family headers that are themselves the product family
                pass

        if not name or name.lower() in {"autodesk construction cloud:", "inventor professional/maya/civil 3d/revit/ autocad lt etc."}:
            # skip incomplete nameless price rows
            if not col2:
                continue

        price, sold_out = parse_price(col2)
        # skip empty-price incomplete rows (unless sold out)
        if price is None and not sold_out:
            continue

        # Autodesk incomplete sub-items without price already skipped
        warranty = clean_name(col3)
        hot = "hot" in " ".join(row).lower() or "🔥" in " ".join(row)

        key = normalize_key(name)
        if key in seen:
            # keep first occurrence (sheet has duplicates later)
            continue
        seen.add(key)

        # Sheet typo guard: Canva Pro private 1 Year listed as NPR 500 (shared monthly price)
        if price is not None and "canva" in key and "private" in key and "1 year" in key and price < 1000:
            price = 4000.0

        products.append({
            "family": clean_name(family),
            "name": name,
            "price": price,
            "sold_out": sold_out,
            "warranty": warranty,
            "hot": hot,
            "sheet_row": i + 1,
            "norm": key,
        })
    return products


def best_match(sheet_prod: dict, live: list[dict], used_ids: set) -> tuple[dict | None, float]:
    sn = sheet_prod["norm"]
    sq = extract_qty_tokens(sn)
    best = None
    best_score = 0.0
    for p in live:
        if p["id"] in used_ids:
            continue
        ln = normalize_key(p["name"])
        if sn == ln:
            return p, 1.0
        # reject year mismatches (2019 vs 2016, 2021 vs 2024, etc.)
        sy, ly = extract_years(sn), extract_years(ln)
        if sy and ly and sy != ly:
            continue
        lq = extract_qty_tokens(ln)
        # reject if both have qty markers and they disagree
        if sq and lq and sq != lq and not (sq & lq):
            continue
        if sq and lq and sq != lq:
            # partial overlap but different counts → reject
            nums_s = {t for t in sq if t[0].isdigit()}
            nums_l = {t for t in lq if t[0].isdigit()}
            if nums_s and nums_l and nums_s != nums_l:
                continue

        score = SequenceMatcher(None, sn, ln).ratio()
        st, lt = set(sn.split()), set(ln.split())
        if st and lt:
            # Jaccard on tokens
            jacc = len(st & lt) / len(st | lt)
            score = max(score, jacc)
            # require most sheet tokens to appear in live name
            coverage = len(st & lt) / len(st)
            if coverage < 0.7:
                score *= 0.7
        # soft boost for containment only when lengths are close
        if sn in ln or ln in sn:
            shorter, longer = (sn, ln) if len(sn) <= len(ln) else (ln, sn)
            if len(shorter) / max(len(longer), 1) >= 0.7:
                score = max(score, 0.93)
        if score > best_score:
            best_score = score
            best = p
    # Strict threshold to avoid wrong price remaps
    if best_score >= 0.90:
        return best, best_score
    return None, best_score


def fetch_all_products():
    all_rows = []
    offset = 0
    while True:
        data = api_get(f"/api/products/index.php?limit=100&offset={offset}")
        rows = data.get("data") or []
        all_rows.extend(rows)
        if len(rows) < 100:
            break
        offset += 100
    return all_rows


def build_payload(sheet_p: dict, category_id: int, existing: dict | None = None) -> dict:
    name = sheet_p["name"]
    price = sheet_p["price"] if sheet_p["price"] is not None else 0
    warranty = sheet_p["warranty"] or "Activation support included"
    short = f"{warranty} warranty" if warranty and warranty.lower() not in {"subscription", "subscribe", "key", "lifelong", "lifetime", "one year"} else warranty
    if sheet_p["sold_out"]:
        availability = "Sold Out"
        is_active = 0
    else:
        availability = "In Stock"
        is_active = 1
    desc = (
        f"Buy {name} in Nepal at Nepal TechGuard. "
        f"Price: Rs. {int(price) if price else 0}. "
        f"Warranty/activation: {warranty or 'as listed'}. "
        f"Instant delivery via WhatsApp, SMS and email."
    )
    slug = slugify(name)
    payload = {
        "category_id": category_id,
        "name": name,
        "slug": slug,
        "short_description": short[:180],
        "description": desc,
        "price_min": price or 0,
        "price_max": price or 0,
        "is_featured": 1 if sheet_p["hot"] else 0,
        "is_active": is_active,
        "availability": availability,
        "region": "Nepal",
        "brand_name": sheet_p["family"] or "Nepal TechGuard",
        "version_info": warranty or "Latest",
        "status": "published",
        "variants": [
            {
                "name": "Standard",
                "price": price or 0,
                "stock": 0 if sheet_p["sold_out"] else 100,
            }
        ],
    }
    if existing:
        payload["id"] = existing["id"]
        # keep existing image if present
        if existing.get("image_url"):
            payload["image_url"] = existing["image_url"]
    return payload


def main():
    print("Parsing sheet...")
    sheet = parse_sheet(CSV_PATH)
    print(f"Sheet unique products with price/sold-out: {len(sheet)}")

    print("Fetching categories...")
    cats = api_get("/api/categories/index.php").get("data") or []
    cats_by_slug = {c["slug"]: c for c in cats}

    print("Fetching live products...")
    live = fetch_all_products()
    print(f"Live products: {len(live)}")

    used = set()
    matched = []
    missing = []
    price_updates = []
    create_payloads = []
    update_payloads = []

    for sp in sheet:
        cat_id = map_category(sp["family"], cats_by_slug)
        if not cat_id:
            cat_id = cats_by_slug.get("other", {}).get("id") or cats[0]["id"]
        live_p, score = best_match(sp, live, used)
        if live_p:
            used.add(live_p["id"])
            live_price = float(live_p.get("price_min") or 0)
            sheet_price = sp["price"] if sp["price"] is not None else None
            needs = False
            reasons = []
            if sheet_price is not None and abs(live_price - sheet_price) >= 1:
                needs = True
                reasons.append(f"price {live_price}->{sheet_price}")
            # name sync if close but not exact
            if clean_name(live_p["name"]) != sp["name"] and score >= 0.9:
                needs = True
                reasons.append("rename")
            sold = sp["sold_out"]
            live_avail = (live_p.get("availability") or "").lower()
            if sold and "sold" not in live_avail:
                needs = True
                reasons.append("mark sold out")
            if needs:
                payload = build_payload(sp, cat_id, live_p)
                update_payloads.append((sp, live_p, payload, reasons, score))
                price_updates.append({
                    "id": live_p["id"],
                    "live_name": live_p["name"],
                    "sheet_name": sp["name"],
                    "live_price": live_price,
                    "sheet_price": sheet_price,
                    "reasons": reasons,
                    "score": score,
                })
            matched.append({"sheet": sp["name"], "live": live_p["name"], "score": score, "id": live_p["id"]})
        else:
            missing.append(sp)
            create_payloads.append((sp, build_payload(sp, cat_id)))

    # live products not in sheet (report only; do not delete)
    unmatched_live = [p for p in live if p["id"] not in used]

    report = {
        "sheet_count": len(sheet),
        "live_count": len(live),
        "matched": len(matched),
        "to_update": len(update_payloads),
        "to_create": len(create_payloads),
        "unmatched_live": len(unmatched_live),
        "missing_names": [m["name"] for m in missing],
        "updates": price_updates[:50],
        "unmatched_live_names": [p["name"] for p in unmatched_live[:40]],
    }
    OUT_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ["sheet_count", "live_count", "matched", "to_update", "to_create", "unmatched_live"]}, indent=2))

    if DRY_RUN:
        print("DRY_RUN=1 — no writes")
        return

    created = 0
    updated = 0
    errors = []

    print(f"Updating {len(update_payloads)} products...")
    for sp, live_p, payload, reasons, score in update_payloads:
        code, resp = api_json("PUT", "/api/admin/products/update.php", payload)
        if code == 200 and resp.get("success"):
            updated += 1
        else:
            # try POST
            code2, resp2 = api_json("POST", "/api/admin/products/update.php", payload)
            if code2 == 200 and resp2.get("success"):
                updated += 1
            else:
                errors.append({"action": "update", "name": sp["name"], "code": code, "resp": resp, "code2": code2, "resp2": resp2})
        time.sleep(0.05)

    print(f"Creating {len(create_payloads)} products...")
    for sp, payload in create_payloads:
        code, resp = api_json("POST", "/api/admin/products/create.php", payload)
        if code == 200 and resp.get("success"):
            created += 1
        else:
            errors.append({"action": "create", "name": sp["name"], "code": code, "resp": resp})
        time.sleep(0.05)

    summary = {"created": created, "updated": updated, "errors": errors[:30], "error_count": len(errors)}
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    report["summary"] = summary
    OUT_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Wrote", OUT_REPORT)


if __name__ == "__main__":
    main()
