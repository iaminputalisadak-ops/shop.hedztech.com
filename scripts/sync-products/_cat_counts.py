import json
import urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
BASE = "https://shop.hedztech.com"


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


cats = {c["slug"]: c for c in get("/api/categories/index.php")["data"]}
for slug in ["bundle-keys", "windows", "windows-enterprise", "microsoft-365-office-365", "office-2024", "office-2021"]:
    c = cats[slug]
    prods = get(f"/api/products/index.php?category_id={c['id']}&limit=100")["data"]
    print(slug, len(prods))
    for p in prods[:3]:
        print(" ", p["id"], p["name"][:60])
        print("   ", p.get("image_url"))
