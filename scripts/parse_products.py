import sys, re

CAT_MAP = {
    'Windows': 'windows', 'Windows Bundle Keys': 'bundle-keys',
    'Win Enterprise': 'windows-enterprise', 'Office 365': 'microsoft-365-office-365',
    'VMware': 'vmware-virtualization', 'Power BI': 'power-bi',
    'Office 2024': 'office-2024', 'Office 2021': 'office-2021',
    'Office 2019': 'office-2019', 'Office 2016': 'office-2016-2013-2010',
    'Office 2013 2010': 'office-2016-2013-2010', 'Project': 'project',
    'Visio': 'visio', 'Visual': 'utility-software', 'Access': 'access',
    'word Excel Powerpoint Outlook': 'ms-office', 'Server': 'server-sql',
    'Autodesk': 'design-architecture-software', 'Parallel Desktop': 'parallel-desktop',
    'Norton': 'antivirus-security', 'McAfee': 'antivirus-security',
    'Youtube': 'streaming-subscriptions', 'Gemini': 'ai-others',
    'chatgpt': 'ai-others', 'Perplexity pro': 'ai-others',
    'Grammarly': 'grammarly', 'DAZN': 'streaming-subscriptions',
    'Netflix': 'streaming-subscriptions', 'Spotify': 'streaming-subscriptions',
    'Archicad': 'design-architecture-software', 'Adobe': 'adobe-products',
    'Nitro': 'nitro', 'CorelDRAW Key': 'coreldraw',
    'Corona': 'creative-video-tools', 'Sketchup': 'design-architecture-software',
    'V Ray': 'creative-video-tools', 'Camtasia': 'creative-video-tools',
    'LinkedIn': 'utility-software', 'CCleaner': 'utility-software',
    'Macrorit': 'utility-software', 'Aomei': 'utility-software',
    'IBM SPSS': 'utility-software', 'Designer softwares': 'design-architecture-software',
    'InVideo': 'invideo', 'Figma': 'design-architecture-software',
    'Capcut Pro': 'creative-video-tools', 'Canva': 'canva',
    'Quickbook key': 'accounting-software', 'Crack': 'other',
}

def slugify(name):
    s = name.lower().strip()
    s = re.sub(r'[^a-z0-9]+', '-', s)
    return s.strip('-')[:100]

def parse_price(p):
    p = p.replace('NPR', '').replace(',', '').replace('sold out', '').strip()
    try:
        return float(p)
    except:
        return 0

def main():
    if len(sys.argv) < 2:
        print('Usage: python parse_products.py input.txt', file=sys.stderr)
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
        if parts and parts[0] in CAT_MAP:
            current_cat = parts[0]
            continue
        if len(parts) >= 3 and parts[1] and current_cat:
            name = parts[1]
            price = parse_price(parts[2]) if len(parts) > 2 else 0
            warranty = parts[3] if len(parts) > 3 else ''
            if name and price > 0:
                products.append((current_cat, CAT_MAP.get(current_cat, 'other'), name, slugify(name), price + 500, warranty))
    print('USE nepal_techguard;')
    print("SET @img = '/Nepal-TechGuard/backend/uploads/windows-10-enterprise-ltsc-2021.png';")
    print()
    by_cat = {}
    for p in products:
        by_cat.setdefault(p[1], []).append(p)
    for cat_slug, prods in by_cat.items():
        print('-- ' + cat_slug + ' (' + str(len(prods)) + ' products)')
        vals = []
        for p in prods:
            short = (p[5] + ' warranty') if p[5] else 'License key'
            name_esc = p[2].replace(chr(39), chr(39)+chr(39))
            short_esc = short.replace(chr(39), chr(39)+chr(39))
            v = "((SELECT id FROM categories WHERE slug='" + cat_slug + "' LIMIT 1), '" + name_esc + "', '" + p[3] + "', '" + short_esc + "', " + str(p[4]) + ", " + str(p[4]) + ", @img, 'Generic', 'Nepal', 0, 1)"
            vals.append(v)
        print('INSERT INTO products (category_id, name, slug, short_description, price_min, price_max, image_url, brand_name, region, is_featured, is_active) VALUES')
        print(',\n'.join(vals) + ';')
        print()
    print('-- Add default variants')
    print("INSERT INTO product_variants (product_id, name, price, stock)")
    print("SELECT p.id, 'Default', p.price_min, 0 FROM products p WHERE p.image_url = @img AND NOT EXISTS (SELECT 1 FROM product_variants pv WHERE pv.product_id = p.id);")
    print()
    print('-- Total: ' + str(len(products)))

if __name__ == '__main__':
    main()
