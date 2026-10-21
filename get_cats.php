<?php
require_once __DIR__ . '/backend/config/database.php';
$pdo = getConnection();
$stmt = $pdo->query("SELECT id, name, slug, image_url FROM categories");
while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
    echo "ID: {$row['id']} | Name: {$row['name']} | Slug: {$row['slug']} | Image: {$row['image_url']}\n";
}
