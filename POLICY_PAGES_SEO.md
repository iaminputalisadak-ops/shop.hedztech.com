#!/usr/bin/env python3
"""
Parse product list (tab-separated) and generate SQL INSERT statements.
Usage: python parse_products.py input.txt > output.sql
Input format (tab-separated):
  Category  Product Name  Price(NPR)  Warranty  Notes
"""
import sys, re

CAT_MAP = {
    "Windows": "windows",
    "Windows Bundle Keys": "bundle-keys",
    "Win Enterprise": "windows-enterprise",
    "Office 365": "microsoft-365-office-365",
    "VMware": "vmware-virtualization",
    "Power BI": "power-bi",
    "Office 2024": "office-2024",
    "Office 2021": "office-2021",
    "Office 2019": "office-2019",
    "Office 2016": "office-2016-2013-2010",
    "Office 2013 2010": "office-2016-2013-2010",
    "Project": "project",
    "Visio": "visio",
    "Visual": "utility-software",
    "Access": "access",
    "word Excel Powerpoint Outlook": "ms-office",
    "Server": "server-sql",
    "Autodesk": "design-architecture-software",
    "Parallel Desktop": "parallel-desktop",
    "Norton": "antivirus-security",
    "McAfee": "antivirus-security",
    "Youtube": "streaming-subscriptions",
    "Gemini": "ai-others",
    "chatgpt": "ai-others",
    "Perplexity pro": "ai-others",
    "Grammarly": "grammarly",
    "DAZN": "streaming-subscriptions",
    "Netflix": "streaming-subscriptions",
    "Spotify": "streaming-subscriptions",
    "Archicad": "design-architecture-software",
    "Adobe": "adobe-products",
    "Nitro": "nitro",
    "CorelDRAW Key": "coreldraw",
    "Corona": "creative-video-tools",
    "Sketchup": "design-architecture-software",
    "V Ray": "creative-video-tools",
    "Camtasia": "creative-video-tools",
    "LinkedIn": "utility-software",
    "CCleaner": "utility-software",
    "Macrorit": "utility-software",
    "Aomei": "utility-software",
    "IBM SPSS": "utility-software",
    "Designer softwares": "design-architecture-software",
    "InVideo": "invideo",
    "Figma": "design-architecture-software",
    "Capcut Pro": "creative-video-tools",
    "Canva": "canva",
    "Quickbook key": "accounting-software",
    "Crack": "other",
}

def slugify(name):
    s = name.lower().strip()
    s = re.sub(r'[^a-z0-9]+', '-', s)
    s = s.strip('-')
    return s[:100]

def parse_price(p):
    p = p.replace('NPR', '').replace(',', '').replace('sold out', '').strip()
    try:
        return float(p)
    except:
        return 0

def main():
    if len(sys.argv) < 2:
        print("Usage: python parse_products.py input.txt", file=sys.stderr)
        sys.exit(1)
    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        lines = f.readlines()

    current_cat = None
    products = []
    for line in lines:
        line = line.rstrip('\n')
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split('\t')]
        if parts[0] in CAT_MAP:
            current_cat = parts[0]
            continue
        if len(parts) >= 3 and parts[1] and current_cat:
            name = parts[1]
            price = parse_price(parts[2]) if len(parts) > 2 else 0
            warranty = parts[3] if len(parts) > 3 else ''
            if name and price > 0:
                slug = slugify(name)
                price_plus = price + 500
                products.append({
                    'cat': current_cat,
                    'slug': CAT_MAP.get(current_cat, 'other'),
                    'name': name,
                    'slug_name': slug,
                    'price': price_plus,
                    'warranty': warranty,
                })

    print("USE nepal_techguard;")
    print("SET @img = '/Nepal-TechGuard/backend/uploads/windows-10-enterprise-ltsc-2021.png';")
    print()
    by_cat = {}
    for p in products:
        by_cat.setdefault(p['slug'], []).append(p)

    for cat_slug, prods in by_cat.items():
        print(f"-- {cat_slug} ({len(prods)} products)")
        vals = []
        for p in prods:
            short = (p['warranty'] + ' warranty') if p['warranty'] else 'License key'
            name_esc = p['name'].replace("'", "''")
            short_esc = short.replace("'", "''")
            v = f"((SELECT id FROM categories WHERE slug='{cat_slug}' LIMIT 1), '{name_esc}', '{p['slug_name']}', '{short_esc}', {p['price']}, {p['price']}, @img, 'Generic', 'Nepal', 0, 1)"
            vals.append(v)
        print("INSERT INTO products (category_id, name, slug, short_description, price_min, price_max, image_url, brand_name, region, is_featured, is_active) VALUES")
        print(",\n".join(vals) + ";")
        print()

    print("-- Add default variants for new products")
    print("INSERT INTO product_variants (product_id, name, price, stock)")
    print("SELECT p.id, 'Default', p.price_min, 0 FROM products p WHERE p.image_url = @img AND NOT EXISTS (SELECT 1 FROM product_variants pv WHERE pv.product_id = p.id);")
    print()
    print(f"-- Total products to add: {len(products)}")

if __name__ == '__main__':
    main()
PY
Set-Content -Path "D:\Websites\shop hedztech\scripts\parse_products.py" -Value $script -Encoding utf8
Write-Output "created"