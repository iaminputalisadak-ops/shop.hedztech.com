"""Shared helpers for OSP price-list sync."""
from __future__ import annotations

import csv
import json
import re
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = ROOT / "data" / "osp-price-list.csv"
OUT_DIR = Path(__file__).resolve().parent / "out"
REPORTS = ROOT / "reports"
LIVE_BASE = "https://shop.hedztech.com"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
)

# Sheet family header -> existing category slug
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

SECTION_FAMILIES = {
    "windows",
    "win enterprise",
    "office 365",
    "office 2024",
    "office 2021",
    "office 2019",
    "server",
    "youtube",
    "vmware",
    "power bi",
    "autodesk",
    "project",
    "access",
    "word excel powerpoint outlook",
    "designer softwares",
    "parallel desktop",
    "norton",
    "mcafee",
    "perplexity pro",
    "grammarly",
    "dazn",
    "netflix",
    "spotify",
    "archicad",
    "adobe",
    "nitro",
    "coreldraw key",
    "corona",
    "sketchup",
    "v ray",
    "camtasia",
    "linkedin",
    "ccleaner",
    "macrorit",
    "aomei",
    "ibm spss",
    "invideo",
    "figma",
    "quickbook key",
    "ai chatgpt",
    "ai gemini",
    "canva",
}

DURATION_PRODUCT_FAMILIES = {
    "canva pro shared",
    "canva pro private",
    "gamma ai plus shared",
    "gamma ai plus private",
    "write human basic private",
    "capcut pro shared",
    "capcut pro",
}

DURATION_RE = re.compile(r"^\s*(\d+)\s*(Months?|Month|Year|Years|Days?)\s*$", re.I)

# Known sheet anomalies — do not auto-correct price; flag for review
PRICE_ANOMALIES = {
    # Canva Pro private 1 Year listed as NPR 500 while shared 1 Year is 4000
    ("canva pro private", "1 year"): {
        "reason": "Sheet lists NPR 500 for Canva Pro private 1 Year; shared 1 Year is NPR 4000 — likely typo",
        "suggested_price": 4000,
    },
}


def api_get(path: str):
    req = urllib.request.Request(LIVE_BASE + path, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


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
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def extract_qty_tokens(norm: str) -> set[str]:
    toks: set[str] = set()
    for m in re.finditer(r"\b(\d+)\s*(pc|pcs|users?|devices?|months?|years?|tb|gb)\b", norm):
        toks.add(f"{m.group(1)}{m.group(2)[0]}")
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


def parse_price(raw: str) -> tuple[int | None, str]:
    """Return (integer NPR price or None, status). Keeps sheet value exact (no margin)."""
    s = (raw or "").strip()
    if not s:
        return None, "blank"
    low = s.lower()
    if "sold out" in low:
        return None, "sold_out"
    if "contact" in low or low in {"n/a", "na", "-"}:
        return None, "contact"
    cleaned = re.sub(r"(?i)\b(npr|rs\.?|rupees?)\b", "", s)
    cleaned = cleaned.replace(",", "").replace(" ", "")
    m = re.search(r"(\d+(?:\.\d+)?)", cleaned)
    if not m:
        return None, "unparseable"
    value = float(m.group(1))
    return int(round(value)), "ok"


def map_category_slug(family: str) -> tuple[str, bool]:
    """Return (slug, is_new). is_new True only when falling back to inventing a slug."""
    key = clean_name(family).lower()
    if key.startswith("turnitin"):
        return "other", False
    if key in FAMILY_CATEGORY:
        return FAMILY_CATEGORY[key], False
    for k, v in FAMILY_CATEGORY.items():
        if k in key or key in k:
            return v, False
    return "other", False


def live_unit_price(product: dict) -> float:
    variants = product.get("variants") or []
    if variants:
        try:
            return float(variants[0].get("price") or 0)
        except (TypeError, ValueError):
            pass
    try:
        return float(product.get("price_min") or 0)
    except (TypeError, ValueError):
        return 0.0


def fetch_categories() -> list[dict]:
    return api_get("/api/categories/index.php").get("data") or []


def fetch_all_products() -> list[dict]:
    all_rows: list[dict] = []
    offset = 0
    while True:
        data = api_get(f"/api/products/index.php?limit=100&offset={offset}")
        rows = data.get("data") or []
        all_rows.extend(rows)
        if len(rows) < 100:
            break
        offset += 100
    return all_rows


def best_match(
    sheet_prod: dict, live: list[dict], used_ids: set[int]
) -> tuple[dict | None, float, str]:
    """Return (product, score, bucket) where bucket is exact|fuzzy|none."""
    sn = sheet_prod["norm"]
    sq = extract_qty_tokens(sn)
    ss = sheet_prod.get("slug") or ""

    # Exact slug match first
    for p in live:
        if p["id"] in used_ids:
            continue
        if ss and (p.get("slug") or "") == ss:
            return p, 1.0, "exact"

    best = None
    best_score = 0.0
    for p in live:
        if p["id"] in used_ids:
            continue
        ln = normalize_key(p["name"])
        if sn == ln:
            return p, 1.0, "exact"

        sy, ly = extract_years(sn), extract_years(ln)
        if sy and ly and sy != ly:
            continue
        lq = extract_qty_tokens(ln)
        if sq and lq and sq != lq:
            nums_s = {t for t in sq if t and t[0].isdigit()}
            nums_l = {t for t in lq if t and t[0].isdigit()}
            if nums_s and nums_l and nums_s != nums_l:
                continue

        score = SequenceMatcher(None, sn, ln).ratio()
        st, lt = set(sn.split()), set(ln.split())
        if st and lt:
            jacc = len(st & lt) / len(st | lt)
            score = max(score, jacc)
            coverage = len(st & lt) / len(st)
            if coverage < 0.7:
                score *= 0.7
        if sn in ln or ln in sn:
            shorter, longer = (sn, ln) if len(sn) <= len(ln) else (ln, sn)
            if len(shorter) / max(len(longer), 1) >= 0.7:
                score = max(score, 0.93)
        if score > best_score:
            best_score = score
            best = p

    if best_score >= 0.94:
        return best, best_score, "exact"
    if best_score >= 0.80:
        return best, best_score, "ambiguous"
    return None, best_score, "none"


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def read_csv_rows(path: Path) -> list[list[str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))
