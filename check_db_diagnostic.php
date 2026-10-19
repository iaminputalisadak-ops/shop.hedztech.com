<?php
require_once __DIR__ . '/backend/config/database.php';

try {
    $pdo = getConnection();

    // Check if table exists
    $stmt = $pdo->query("SHOW TABLES LIKE 'admin_users'");
    $tableExists = $stmt->fetch();

    if (!$tableExists) {
        echo "ERROR: Table 'admin_users' does not exist in database '" . DB_NAME . "'.\n";
    } else {
        echo "SUCCESS: Table 'admin_users' exists.\n";

        // Check for users
        $stmt = $pdo->query("SELECT id, username, email FROM admin_users");
        $users = $stmt->fetchAll();

        if (empty($users)) {
            echo "WARNING: No users found in 'admin_users' table.\n";
        } else {
            echo "Found " . count($users) . " user(s):\n";
            foreach ($users as $user) {
                echo "- ID: {$user['id']}, Username: {$user['username']}, Email: {$user['email']}\n";
            }
        }
    }
} catch (Exception $e) {
    echo "CONNECTION ERROR: " . $e->getMessage() . "\n";
}
