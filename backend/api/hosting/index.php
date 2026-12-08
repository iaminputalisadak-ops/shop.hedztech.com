<?php
require_once __DIR__ . '/../cors.php';
require_once __DIR__ . '/../../../config/database.php';
require_once __DIR__ . '/defaults.php';

header('Content-Type: application/json; charset=utf-8');

$config = hedztech_hosting_defaults();
try {
    $pdo = getConnection();
    $row = $pdo->query('SELECT settings_json FROM site_settings WHERE id = 1')->fetch(PDO::FETCH_ASSOC);
    if ($row && !empty($row['settings_json'])) {
        $settings = json_decode($row['settings_json'], true) ?: [];
        if (!empty($settings['hosting_config']) && is_array($settings['hosting_config'])) {
            $config = $settings['hosting_config'];
        }
    }
} catch (Throwable $e) {
    // keep defaults
}

echo json_encode(['success' => true, 'data' => $config]);