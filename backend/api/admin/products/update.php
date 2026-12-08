<?php
require_once __DIR__ . '/../../../config/database.php';
require_once __DIR__ . '/../../cors.php';
require_once __DIR__ . '/../check_auth.php';

requireAdmin();

$input = json_decode(file_get_contents('php://input'), true) ?? [];
$id = (int) ($input['id'] ?? $_GET['id'] ?? 0);
if (!$id) {
    http_response_code(400);
    echo json_encode(['success' => false, 'message' => 'Product ID required']);
    exit;
}

$category_id = isset($input['category_id']) ? (int) $input['category_id'] : null;
$name = array_key_exists('name', $input) ? trim($input['name']) : null;
$slug = array_key_exists('slug', $input) ? trim($input['slug']) : null;
$short_description = array_key_exists('short_description', $input) ? trim($input['short_description']) : null;
$description = array_key_exists('description', $input) ? trim($input['description']) : null;
$image_url = array_key_exists('image_url', $input) ? trim($input['image_url']) : null;
$price_min = array_key_exists('price_min', $input) ? (float) $input['price_min'] : null;
$price_max = array_key_exists('price_max', $input) ? (float) $input['price_max'] : null;
$original_price = array_key_exists('original_price', $input) ? ($input['original_price'] === '' || $input['original_price'] === null ? null : (float) $input['original_price']) : null;
$discount_percent = array_key_exists('discount_percent', $input) ? (int) $input['discount_percent'] : null;
$rating = array_key_exists('rating', $input) ? (float) $input['rating'] : null;
$review_count = array_key_exists('review_count', $input) ? (int) $input['review_count'] : null;
$is_featured = array_key_exists('is_featured', $input) ? (int) (bool) $input['is_featured'] : null;
$is_active = array_key_exists('is_active', $input) ? (int) (bool) $input['is_active'] : null;
$is_bestseller = array_key_exists('is_bestseller', $input) ? (int) (bool) $input['is_bestseller'] : null;
$is_new_arrival = array_key_exists('is_new_arrival', $input) ? (int) (bool) $input['is_new_arrival'] : null;
$status = array_key_exists('status', $input) ? trim((string) $input['status']) : null;
$sku = array_key_exists('sku', $input) ? trim((string) $input['sku']) : null;
$tags = array_key_exists('tags', $input) ? ($input['tags'] ?? null) : null;
$attributes = array_key_exists('attributes', $input) ? ($input['attributes'] ?? null) : null;
$brand_name = array_key_exists('brand_name', $input) ? trim($input['brand_name']) : null;
$region = array_key_exists('region', $input) ? trim($input['region']) : null;
$sold_count = array_key_exists('sold_count', $input) ? (int) $input['sold_count'] : null;
$availability = array_key_exists('availability', $input) ? trim($input['availability']) : null;
$version_info = array_key_exists('version_info', $input) ? trim($input['version_info']) : null;
$variants = $input['variants'] ?? null;
$images = $input['images'] ?? null;

$pdo = getConnection();
$stmt = $pdo->prepare('SELECT id FROM products WHERE id = ?');
$stmt->execute([$id]);
if (!$stmt->fetch()) {
    http_response_code(404);
    echo json_encode(['success' => false, 'message' => 'Product not found']);
    exit;
}

$updates = [];
$params = [];
$allowed = [
    'category_id' => $category_id, 'name' => $name, 'slug' => $slug,
    'short_description' => $short_description, 'description' => $description,
    'image_url' => $image_url, 'price_min' => $price_min, 'price_max' => $price_max,
    'original_price' => $original_price, 'discount_percent' => $discount_percent,
    'rating' => $rating, 'review_count' => $review_count,
    'brand_name' => $brand_name, 'region' => $region, 'sold_count' => $sold_count,
    'availability' => $availability, 'version_info' => $version_info,
    'is_featured' => $is_featured, 'is_bestseller' => $is_bestseller, 'is_new_arrival' => $is_new_arrival,
    'is_active' => $is_active, 'status' => $status,
    'sku' => $sku,
    'tags' => $tags ? json_encode($tags) : null,
    'attributes' => $attributes ? json_encode($attributes) : null,
];
foreach ($allowed as $col => $val) {
    if ($val !== null) {
        $updates[] = "`$col` = ?";
        $params[] = $val;
    }
}
if (!empty($updates)) {
    $params[] = $id;
    $sql = 'UPDATE products SET ' . implode(', ', $updates) . ' WHERE id = ?';
    $pdo->prepare($sql)->execute($params);
}

if (is_array($variants)) {
    try {
        // Do not DELETE variants referenced by order_items (FK). Update in place,
        // and only insert when the product has no variants yet.
        $existing = $pdo->prepare('SELECT id, name FROM product_variants WHERE product_id = ? ORDER BY id ASC');
        $existing->execute([$id]);
        $rows = $existing->fetchAll() ?: [];

        foreach ($variants as $idx => $v) {
            $vname = trim($v['name'] ?? '');
            $vprice = isset($v['price']) ? (float) $v['price'] : 0;
            $vorig = isset($v['original_price']) && $v['original_price'] !== '' ? (float) $v['original_price'] : null;
            $vstock = (int) ($v['stock'] ?? 0);
            $vsku = trim($v['sku'] ?? '');
            if ($vname === '' && $vprice <= 0) {
                continue;
            }
            $vname = $vname !== '' ? $vname : 'Standard';

            if (isset($rows[$idx])) {
                $vid = (int) $rows[$idx]['id'];
                try {
                    $upd = $pdo->prepare('UPDATE product_variants SET name = ?, price = ?, original_price = ?, stock = ?, sku = ? WHERE id = ? AND product_id = ?');
                    $upd->execute([$vname, $vprice, $vorig, $vstock, $vsku !== '' ? $vsku : null, $vid, $id]);
                } catch (Throwable $e) {
                    $upd = $pdo->prepare('UPDATE product_variants SET name = ?, price = ? WHERE id = ? AND product_id = ?');
                    $upd->execute([$vname, $vprice, $vid, $id]);
                }
            } else {
                try {
                    $ins = $pdo->prepare('INSERT INTO product_variants (product_id, name, price, original_price, stock, sku) VALUES (?, ?, ?, ?, ?, ?)');
                    $ins->execute([$id, $vname, $vprice, $vorig, $vstock, $vsku !== '' ? $vsku : null]);
                } catch (Throwable $e) {
                    $ins = $pdo->prepare('INSERT INTO product_variants (product_id, name, price) VALUES (?, ?, ?)');
                    $ins->execute([$id, $vname, $vprice]);
                }
            }
        }

        // If sheet/API sends fewer variants than DB has, update leftover rows to the first price
        // so cards never show stale amounts. Keep rows for order history FK safety.
        if ($rows && $variants) {
            $first = $variants[0];
            $fprice = isset($first['price']) ? (float) $first['price'] : 0;
            for ($i = count($variants); $i < count($rows); $i++) {
                $vid = (int) $rows[$i]['id'];
                try {
                    $pdo->prepare('UPDATE product_variants SET price = ? WHERE id = ? AND product_id = ?')->execute([$fprice, $vid, $id]);
                } catch (Throwable $e) {
                }
            }
        }
    } catch (Throwable $e) {
        http_response_code(500);
        echo json_encode(['success' => false, 'message' => 'Variant update failed: ' . $e->getMessage()]);
        exit;
    }
}

if (is_array($images)) {
    $pdo->prepare('DELETE FROM product_images WHERE product_id = ?')->execute([$id]);
    foreach ($images as $idx => $img) {
        $url = trim($img['image_url'] ?? $img['url'] ?? '');
        if (!$url) continue;
        $isMain = ($idx === 0) ? 1 : 0;
        $ins = $pdo->prepare('INSERT INTO product_images (product_id, image_url, is_main, sort_order) VALUES (?, ?, ?, ?)');
        $ins->execute([$id, $url, $isMain, $idx]);
    }
}

// Manual SEO fields (product_seo) — optional; safe if table missing
if (array_key_exists('seo', $input) && is_array($input['seo'])) {
    $seo = $input['seo'];
    $seoTitle = trim((string) ($seo['seo_title'] ?? ''));
    $seoDesc = trim((string) ($seo['seo_description'] ?? ''));
    $ogTitle = trim((string) ($seo['og_title'] ?? ''));
    $ogDesc = trim((string) ($seo['og_description'] ?? ''));
    $ogImage = trim((string) ($seo['og_image_url'] ?? ''));
    $canonical = trim((string) ($seo['canonical_url'] ?? ''));
    try {
        $upsert = $pdo->prepare(
            'INSERT INTO product_seo (product_id, seo_title, seo_description, og_title, og_description, og_image_url, canonical_url)
             VALUES (?, ?, ?, ?, ?, ?, ?)
             ON DUPLICATE KEY UPDATE
               seo_title = VALUES(seo_title),
               seo_description = VALUES(seo_description),
               og_title = VALUES(og_title),
               og_description = VALUES(og_description),
               og_image_url = VALUES(og_image_url),
               canonical_url = VALUES(canonical_url)'
        );
        $upsert->execute([
            $id,
            $seoTitle !== '' ? $seoTitle : null,
            $seoDesc !== '' ? $seoDesc : null,
            $ogTitle !== '' ? $ogTitle : null,
            $ogDesc !== '' ? $ogDesc : null,
            $ogImage !== '' ? $ogImage : null,
            $canonical !== '' ? $canonical : null,
        ]);
    } catch (Throwable $e) {
        // Ignore missing table on older installs
    }
}

echo json_encode(['success' => true, 'data' => ['id' => $id]]);
