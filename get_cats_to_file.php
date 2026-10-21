<?php
require_once __DIR__ . '/backend/config/database.php';
$pdo = getConnection();
$stmt = $pdo->query("SELECT id, name, slug, image_url FROM categories");
$res = "";
while ($row = $stmt->fetch(PDO::FETCH_ASSOC)) {
    $res .= "ID: {$row['id']} | Name: {$row['name']} | Slug: {$row['slug']} | Image: {$row['image_url']}\n";
}
file_put_contents('categories_list.txt', $res);
