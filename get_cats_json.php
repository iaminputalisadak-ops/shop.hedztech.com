require_once 'backend/config/database.php';
\ = getConnection();
\ = \->query('SELECT id, name, slug FROM categories');
\ = \->fetchAll(PDO::FETCH_ASSOC);
echo json_encode(\);
