<?php
require_once __DIR__ . '/../cors.php';
require_once __DIR__ . '/../../config/database.php';

$id = (int) ($_GET['id'] ?? 0);
$slug = trim((string) ($_GET['slug'] ?? ''));
if (!$id && $slug === '') {
    http_response_code(400);
    echo json_encode(['success' => false, 'message' => 'Product ID or slug required']);
    exit;
}

$pdo = getConnection();
if ($id) {
    $stmt = $pdo->prepare('SELECT p.*, c.name AS category_name, c.slug AS category_slug
        FROM products p JOIN categories c ON c.id = p.category_id WHERE p.id = ? AND p.is_active = 1');
    $stmt->execute([$id]);
} else {
    $stmt = $pdo->prepare('SELECT p.*, c.name AS category_name, c.slug AS category_slug
        FROM products p JOIN categories c ON c.id = p.category_id WHERE p.slug = ? AND p.is_active = 1');
    $stmt->execute([$slug]);
}
$product = $stmt->fetch();

if (!$product) {
    http_response_code(404);
    echo json_encode(['success' => false, 'message' => 'Product not found']);
    exit;
}

$product['id'] = (int) $product['id'];
$product['category_id'] = (int) $product['category_id'];
$product['image_url'] = productImageUrl($product['image_url'] ?? null, (string) ($product['name'] ?? ''), (string) ($product['slug'] ?? ''));
$product['price_min'] = (float) $product['price_min'];
$product['price_max'] = (float) $product['price_max'];
$product['original_price'] = $product['original_price'] ? (float) $product['original_price'] : null;

$v = $pdo->prepare('SELECT id, name, price, original_price, sku FROM product_variants WHERE product_id = ? ORDER BY price ASC');
$v->execute([$product['id']]);
$product['variants'] = $v->fetchAll();
foreach ($product['variants'] as &$pv) {
    $pv['id'] = (int) $pv['id'];
    $pv['price'] = (float) $pv['price'];
    $pv['original_price'] = $pv['original_price'] ? (float) $pv['original_price'] : null;
}

// Optional product_seo override (manual SEO wins over generated catalog)
$product['seo'] = null;
try {
    $seoStmt = $pdo->prepare('SELECT seo_title, seo_description, og_title, og_description, og_image_url, canonical_url FROM product_seo WHERE product_id = ?');
    $seoStmt->execute([(int) $product['id']]);
    $seoRow = $seoStmt->fetch();
    if ($seoRow) {
        $product['seo'] = $seoRow;
        if (!empty($seoRow['seo_title'])) $product['seo_title'] = $seoRow['seo_title'];
        if (!empty($seoRow['seo_description'])) $product['seo_description'] = $seoRow['seo_description'];
        if (!empty($seoRow['og_title'])) $product['og_title'] = $seoRow['og_title'];
        if (!empty($seoRow['og_description'])) $product['og_description'] = $seoRow['og_description'];
        if (!empty($seoRow['og_image_url'])) $product['og_image_url'] = $seoRow['og_image_url'];
        if (!empty($seoRow['canonical_url'])) $product['canonical_url'] = $seoRow['canonical_url'];
    }
} catch (Throwable $e) {
    // Table may not exist yet on older installs — ignore.
}

echo json_encode(['success' => true, 'data' => $product]);
