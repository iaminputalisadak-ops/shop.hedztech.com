import re
path = r'D:\Websites\shop hedztech\database\seed_all_products.sql'
with open(path, encoding='utf-8', errors='ignore') as f:
    s = f.read()
m = re.findall(r'\(\(SELECT id FROM categories', s)
print(len(m))
