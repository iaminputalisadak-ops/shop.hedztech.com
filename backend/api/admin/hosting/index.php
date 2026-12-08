<?php
require_once __DIR__ . '/../../../config/database.php';
require_once __DIR__ . '/../../cors.php';
require_once __DIR__ . '/../check_auth.php';
require_once __DIR__ . '/../../hosting/defaults.php';

requireAdmin();

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';

if ($method === 'GET') {
    try {
        $pdo = getConnection();
        $config = loadHostingConfig($pdo);
    } catch (Throwable $e) {
        $config = hedztech_hosting_defaults();
    }

    echo json_encode(['success' => true, 'data' => $config]);
    exit;
}

if ($method === 'PUT') {
    $input = json_decode(file_get_contents('php://input'), true);
    if (!is_array($input) || !isset($input['plans']) || !is_array($input['plans'])) {
        respondJson(400, ['success' => false, 'message' => 'Invalid hosting config payload']);
    }

    try {
        $pdo = getConnection();
        $pdo->beginTransaction();

        $config = $input;
        saveHostingConfig($pdo, $config);
        syncHostingProducts($pdo, $config);
        saveHostingConfig($pdo, $config);

        $pdo->commit();
        echo json_encode(['success' => true, 'data' => $config]);
        exit;
    } catch (Throwable $e) {
        if (isset($pdo) && $pdo instanceof PDO && $pdo->inTransaction()) {
            $pdo->rollBack();
        }
        respondJson(500, ['success' => false, 'message' => 'Failed to save hosting config']);
    }
}

respondJson(405, ['success' => false, 'message' => 'Method not allowed']);

function respondJson(int $status, array $payload): void
{
    http_response_code($status);
    echo json_encode($payload);
    exit;
}

function loadHostingConfig(PDO $pdo): array
{
    $defaults = hedztech_hosting_defaults();
    $row = $pdo->query('SELECT settings_json FROM site_settings WHERE id = 1')->fetch(PDO::FETCH_ASSOC);
    if (!$row || empty($row['settings_json'])) {
        return $defaults;
    }

    $settings = json_decode($row['settings_json'], true);
    if (!is_array($settings)) {
        return $defaults;
    }

    $config = $settings['hosting_config'] ?? null;
    return is_array($config) ? $config : $defaults;
}

function loadSiteSettings(PDO $pdo): array
{
    $row = $pdo->query('SELECT settings_json FROM site_settings WHERE id = 1')->fetch(PDO::FETCH_ASSOC);
    if (!$row || empty($row['settings_json'])) {
        return [];
    }

    $settings = json_decode($row['settings_json'], true);
    return is_array($settings) ? $settings : [];
}

function saveHostingConfig(PDO $pdo, array $config): void
{
    $settings = loadSiteSettings($pdo);
    $settings['hosting_config'] = $config;
    $json = json_encode($settings);

    $stmt = $pdo->prepare(
        'INSERT INTO site_settings (id, settings_json) VALUES (1, ?)
         ON DUPLICATE KEY UPDATE settings_json = ?'
    );
    $stmt->execute([$json, $json]);
}

function ensureHostingCategory(PDO $pdo): int
{
    $select = $pdo->prepare('SELECT id FROM categories WHERE slug = ? LIMIT 1');
    $select->execute(['hosting']);
    $existingId = $select->fetchColumn();
    if ($existingId) {
        $pdo->prepare('UPDATE categories SET name = ?, description = ? WHERE id = ?')->execute([
            'Hosting',
            'Hosting plans',
            (int) $existingId,
        ]);
        return (int) $existingId;
    }

    $sortOrder = (int) $pdo->query('SELECT COALESCE(MAX(sort_order), 0) + 1 FROM categories')->fetchColumn();
    $insert = $pdo->prepare(
        'INSERT INTO categories (name, slug, description, image_url, sort_order) VALUES (?, ?, ?, ?, ?)'
    );
    $insert->execute(['Hosting', 'hosting', 'Hosting plans', null, $sortOrder]);

    return (int) $pdo->lastInsertId();
}

function syncHostingProducts(PDO $pdo, array &$config): void
{
    $categoryId = ensureHostingCategory($pdo);
    $periodMap = [];
    $enabledSkus = [];

    foreach (($config['periods'] ?? []) as $period) {
        if (!is_array($period) || empty($period['id'])) {
            continue;
        }
        $periodId = (string) $period['id'];
        $periodMap[$periodId] = [
            'label' => trim((string) ($period['label'] ?? ucfirst($periodId))),
            'enabled' => !empty($period['enabled']),
        ];
    }

    if (!isset($config['plans']) || !is_array($config['plans'])) {
        return;
    }

    foreach ($config['plans'] as &$plan) {
        if (!is_array($plan) || empty($plan['id'])) {
            continue;
        }

        $planId = (string) $plan['id'];
        $planName = trim((string) ($plan['name'] ?? $planId));
        $planEnabled = !empty($plan['enabled']);
        $blurb = trim((string) ($plan['blurb'] ?? ''));
        $features = [];

        foreach (($plan['features'] ?? []) as $feature) {
            $feature = trim((string) $feature);
            if ($feature !== '') {
                $features[] = $feature;
            }
        }

        if (!isset($plan['pricing']) || !is_array($plan['pricing'])) {
            $plan['pricing'] = [];
        }

        foreach ($plan['pricing'] as $periodId => &$pricing) {
            if (!is_array($pricing)) {
                $pricing = [];
            }

            $periodId = (string) $periodId;
            $period = $periodMap[$periodId] ?? [
                'label' => ucfirst($periodId),
                'enabled' => false,
            ];
            $sku = 'hosting-' . $planId . '-' . $periodId;
            $price = isset($pricing['pay_today']) ? (float) $pricing['pay_today'] : 0.0;
            $active = $planEnabled && !empty($period['enabled']);

            if ($active) {
                $enabledSkus[] = $sku;
                [$productId, $variantId] = upsertHostingProduct(
                    $pdo,
                    $categoryId,
                    $sku,
                    $planName,
                    $period['label'],
                    $blurb,
                    $features,
                    $price
                );
            } else {
                [$productId, $variantId] = deactivateHostingProduct($pdo, $sku);
            }

            $pricing['product_id'] = $productId;
            $pricing['variant_id'] = $variantId;
        }
        unset($pricing);
    }
    unset($plan);

    deactivateMissingHostingProducts($pdo, $enabledSkus);
}

function upsertHostingProduct(
    PDO $pdo,
    int $categoryId,
    string $sku,
    string $planName,
    string $periodLabel,
    string $blurb,
    array $features,
    float $price
): array {
    $productName = trim($planName . ' (' . $periodLabel . ')');
    $description = implode("\n", $features);
    $slug = $sku;
    $imageUrl = null;
    $productId = findHostingProductId($pdo, $sku, $slug);

    if ($productId > 0) {
        updateHostingProduct(
            $pdo,
            $productId,
            $categoryId,
            $productName,
            $slug,
            $blurb,
            $description,
            $imageUrl,
            $price,
            $sku
        );
    } else {
        $productId = insertHostingProduct(
            $pdo,
            $categoryId,
            $productName,
            $slug,
            $blurb,
            $description,
            $imageUrl,
            $price,
            $sku
        );
    }

    $variantId = upsertHostingVariant($pdo, $productId, $periodLabel, $price, $sku);
    return [$productId, $variantId];
}

function upsertHostingVariant(PDO $pdo, int $productId, string $periodLabel, float $price, string $sku): int
{
    $select = $pdo->prepare('SELECT id FROM product_variants WHERE product_id = ? ORDER BY id ASC LIMIT 1');
    $select->execute([$productId]);
    $variantId = (int) ($select->fetchColumn() ?: 0);

    if ($variantId > 0) {
        $update = $pdo->prepare(
            'UPDATE product_variants SET name = ?, price = ?, original_price = ?, stock = ?, sku = ? WHERE id = ? AND product_id = ?'
        );
        $update->execute([$periodLabel, $price, null, 999, $sku, $variantId, $productId]);
        deleteExtraVariants($pdo, $productId, $variantId);
        return $variantId;
    }

    $insert = $pdo->prepare(
        'INSERT INTO product_variants (product_id, name, price, original_price, stock, sku) VALUES (?, ?, ?, ?, ?, ?)'
    );
    $insert->execute([$productId, $periodLabel, $price, null, 999, $sku]);
    $variantId = (int) $pdo->lastInsertId();
    deleteExtraVariants($pdo, $productId, $variantId);
    return $variantId;
}

function deactivateHostingProduct(PDO $pdo, string $sku): array
{
    $productId = findHostingProductId($pdo, $sku, $sku);

    if ($productId <= 0) {
        return [null, null];
    }

    $pdo->prepare('UPDATE products SET is_active = 0 WHERE id = ?')->execute([$productId]);

    $variantLookup = $pdo->prepare('SELECT id FROM product_variants WHERE product_id = ? ORDER BY id ASC LIMIT 1');
    $variantLookup->execute([$productId]);
    $variantId = $variantLookup->fetchColumn();

    return [$productId, $variantId !== false ? (int) $variantId : null];
}

function findHostingProductId(PDO $pdo, string $sku, string $slug): int
{
    try {
        $lookup = $pdo->prepare('SELECT id FROM products WHERE sku = ? LIMIT 1');
        $lookup->execute([$sku]);
        $productId = (int) ($lookup->fetchColumn() ?: 0);
        if ($productId > 0) {
            return $productId;
        }
    } catch (PDOException $e) {
        if (!isUnknownColumnException($e)) {
            throw $e;
        }
    }

    $lookup = $pdo->prepare('SELECT id FROM products WHERE slug = ? LIMIT 1');
    $lookup->execute([$slug]);
    return (int) ($lookup->fetchColumn() ?: 0);
}

function updateHostingProduct(
    PDO $pdo,
    int $productId,
    int $categoryId,
    string $productName,
    string $slug,
    string $blurb,
    string $description,
    ?string $imageUrl,
    float $price,
    string $sku
): void {
    try {
        $update = $pdo->prepare(
            'UPDATE products
             SET category_id = ?, name = ?, slug = ?, short_description = ?, description = ?,
                 image_url = ?, price_min = ?, price_max = ?, availability = ?, is_active = ?, status = ?, sku = ?
             WHERE id = ?'
        );
        $update->execute([
            $categoryId,
            $productName,
            $slug,
            $blurb !== '' ? $blurb : null,
            $description !== '' ? $description : null,
            $imageUrl,
            $price,
            $price,
            'In Stock',
            1,
            'published',
            $sku,
            $productId,
        ]);
    } catch (PDOException $e) {
        if (!isUnknownColumnException($e)) {
            throw $e;
        }

        $update = $pdo->prepare(
            'UPDATE products
             SET category_id = ?, name = ?, slug = ?, short_description = ?, description = ?,
                 image_url = ?, price_min = ?, price_max = ?, is_featured = ?, is_active = ?
             WHERE id = ?'
        );
        $update->execute([
            $categoryId,
            $productName,
            $slug,
            $blurb !== '' ? $blurb : null,
            $description !== '' ? $description : null,
            $imageUrl,
            $price,
            $price,
            0,
            1,
            $productId,
        ]);
    }
}

function insertHostingProduct(
    PDO $pdo,
    int $categoryId,
    string $productName,
    string $slug,
    string $blurb,
    string $description,
    ?string $imageUrl,
    float $price,
    string $sku
): int {
    try {
        $insert = $pdo->prepare(
            'INSERT INTO products
             (category_id, name, slug, short_description, description, image_url, price_min, price_max, availability, is_active, status, sku)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'
        );
        $insert->execute([
            $categoryId,
            $productName,
            $slug,
            $blurb !== '' ? $blurb : null,
            $description !== '' ? $description : null,
            $imageUrl,
            $price,
            $price,
            'In Stock',
            1,
            'published',
            $sku,
        ]);
    } catch (PDOException $e) {
        if (!isUnknownColumnException($e)) {
            throw $e;
        }

        $insert = $pdo->prepare(
            'INSERT INTO products
             (category_id, name, slug, short_description, description, image_url, price_min, price_max, is_featured, is_active)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'
        );
        $insert->execute([
            $categoryId,
            $productName,
            $slug,
            $blurb !== '' ? $blurb : null,
            $description !== '' ? $description : null,
            $imageUrl,
            $price,
            $price,
            0,
            1,
        ]);
    }

    return (int) $pdo->lastInsertId();
}

function deleteExtraVariants(PDO $pdo, int $productId, int $variantId): void
{
    $pdo->prepare('DELETE FROM product_variants WHERE product_id = ? AND id != ?')->execute([$productId, $variantId]);
}

function deactivateMissingHostingProducts(PDO $pdo, array $enabledSkus): void
{
    $enabledSkus = array_values(array_unique(array_filter(array_map('strval', $enabledSkus))));

    try {
        deactivateMissingHostingProductsUsingSkuAndSlug($pdo, $enabledSkus);
    } catch (PDOException $e) {
        if (!isUnknownColumnException($e)) {
            throw $e;
        }

        deactivateMissingHostingProductsUsingSlugOnly($pdo, $enabledSkus);
    }
}

function deactivateMissingHostingProductsUsingSkuAndSlug(PDO $pdo, array $enabledSkus): void
{
    if (!$enabledSkus) {
        $stmt = $pdo->prepare('UPDATE products SET is_active = 0 WHERE sku LIKE ? OR slug LIKE ?');
        $stmt->execute(['hosting-%', 'hosting-%']);
        return;
    }

    $placeholders = implode(', ', array_fill(0, count($enabledSkus), '?'));
    $sql = sprintf(
        'UPDATE products
         SET is_active = 0
         WHERE (sku LIKE ? OR slug LIKE ?)
           AND COALESCE(sku, \'\') NOT IN (%1$s)
           AND COALESCE(slug, \'\') NOT IN (%1$s)',
        $placeholders
    );

    $params = array_merge(['hosting-%', 'hosting-%'], $enabledSkus, $enabledSkus);
    $stmt = $pdo->prepare($sql);
    $stmt->execute($params);
}

function deactivateMissingHostingProductsUsingSlugOnly(PDO $pdo, array $enabledSkus): void
{
    if (!$enabledSkus) {
        $stmt = $pdo->prepare('UPDATE products SET is_active = 0 WHERE slug LIKE ?');
        $stmt->execute(['hosting-%']);
        return;
    }

    $placeholders = implode(', ', array_fill(0, count($enabledSkus), '?'));
    $sql = sprintf(
        'UPDATE products
         SET is_active = 0
         WHERE slug LIKE ?
           AND slug NOT IN (%s)',
        $placeholders
    );

    $params = array_merge(['hosting-%'], $enabledSkus);
    $stmt = $pdo->prepare($sql);
    $stmt->execute($params);
}

function isUnknownColumnException(PDOException $e): bool
{
    return strpos($e->getMessage(), 'Unknown column') !== false;
}
