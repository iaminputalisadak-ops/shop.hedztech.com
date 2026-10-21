<?php
/**
 * Public API - Get site settings (no auth required)
 */
require_once __DIR__ . '/../cors.php';
require_once __DIR__ . '/../../config/database.php';

try {
    $pdo = getConnection();
    $stmt = $pdo->query('SELECT settings_json FROM site_settings WHERE id = 1');
    $row = $stmt ? $stmt->fetch() : null;
    $settings = $row ? json_decode($row['settings_json'], true) : getDefaultSettings();
} catch (Throwable $e) {
    $settings = getDefaultSettings();
}
if (!is_array($settings)) {
    $settings = getDefaultSettings();
}
// Payment QR was uploaded on localhost (img_*.jpg) and the file never reached
// the live server. Point it at the live domain if the file exists there,
// otherwise blank it so the payment page shows "not set" instead of a broken img.
if (!empty($settings['payment_qr_image_url'])) {
    $qr = (string) $settings['payment_qr_image_url'];
    if (uploadFsPath($qr) !== '') {
        $settings['payment_qr_image_url'] = versionedImageUrl((string) rewriteMediaUrl($qr));
    } elseif (preg_match('#^https?://#', $qr) && strpos($qr, 'localhost') === false && strpos($qr, '127.0.0.1') === false) {
        // External hosted QR - keep as-is
    } else {
        $settings['payment_qr_image_url'] = '';
    }
}
echo json_encode(['success' => true, 'data' => $settings]);

function getDefaultSettings(): array {
    return [
        'contact_address' => 'Nepal TechGuard, Kathmandu, Nepal',
        'contact_phone' => '+977 9708962308',
        'contact_email' => 'support@nepaltechguard.com',
        'policy_links' => [
            ['label' => 'Refund Policy', 'url' => '/refund-policy'],
            ['label' => 'Privacy Policy', 'url' => '/privacy-policy'],
            ['label' => 'Terms of Use', 'url' => '/terms'],
            ['label' => 'Disclaimer', 'url' => '/disclaimer'],
        ],
        'info_links' => [
            ['label' => 'About us', 'url' => '/about'],
            ['label' => 'Contact us', 'url' => '/contact'],
            ['label' => 'My Account', 'url' => '/admin'],
            ['label' => 'Shop Page', 'url' => '/'],
            ['label' => 'Blog', 'url' => '/blog'],
        ],
        'social_links' => [
            ['platform' => 'facebook', 'label' => 'Facebook', 'url' => 'https://facebook.com'],
            ['platform' => 'instagram', 'label' => 'Instagram', 'url' => 'https://instagram.com'],
            ['platform' => 'pinterest', 'label' => 'Pinterest', 'url' => 'https://pinterest.com'],
            ['platform' => 'youtube', 'label' => 'Youtube', 'url' => 'https://youtube.com'],
        ],
        'company_name' => 'Nepal TechGuard',
        'copyright_slogan' => 'Trusted Source for Genuine Keys',
        'copyright_tagline' => 'Designed & Secured by',
        'payment_methods' => ['UPI', 'Visa', 'MC', 'RuPay'],
        'whatsapp_url' => '',
        'page_contents' => [
            'refund-policy' => ['title' => 'Refund Policy - Nepal TechGuard', 'content' => "Refund Policy - Nepal TechGuard\n\nAt Nepal TechGuard, we are committed to customer satisfaction. This Refund Policy outlines the conditions under which refunds are issued for digital software license keys purchased from our website.\n\n1. Eligibility for Refund\n- You are eligible for a full refund if the license key fails to activate due to a defect on our side (e.g., invalid or duplicate key).\n- Refund requests must be submitted within 7 days of purchase.\n- You must provide your order number and a screenshot or error message showing the activation failure.\n\n2. Non-Refundable Items\n- License keys that have been successfully activated cannot be refunded.\n- Subscriptions or accounts delivered on your own email (e.g., Microsoft 365, Adobe CC) are non-refundable once activated.\n- Products purchased during promotional sales or with special discount codes are non-refundable unless defective.\n\n3. Refund Process\n- Contact our support team at support@nepaltechguard.com or via WhatsApp with your order number.\n- Our team will verify the issue and, if eligible, process the refund within 3-5 business days.\n- Refunds are issued to the original payment method.\n\n4. Replacement Alternative\n- In many cases, we provide a free replacement key instead of a refund, which is often faster and preferred by customers.\n\n5. Contact\n- Email: support@nepaltechguard.com\n- Phone/WhatsApp: +977 9708962308\n- Address: Kathmandu, Nepal\n\nLast updated: 2026. We reserve the right to update this policy at any time."],
            'privacy-policy' => ['title' => 'Privacy Policy - Nepal TechGuard', 'content' => "Privacy Policy - Nepal TechGuard\n\nNepal TechGuard (\"we\", \"us\", \"our\") is committed to protecting your privacy. This Privacy Policy explains how we collect, use, and safeguard your personal information when you visit our website and purchase software license keys.\n\n1. Information We Collect\n- Personal identification: name, email address, phone number.\n- Order information: product details, quantities, payment proof uploads.\n- Technical data: IP address, browser type, device information, and usage analytics.\n\n2. How We Use Your Information\n- To process and fulfill your orders and deliver license keys.\n- To communicate with you about your order, support, and updates.\n- To improve our website, products, and customer service.\n- To comply with legal obligations.\n\n3. Data Sharing\n- We do not sell or rent your personal information to third parties.\n- We may share data with payment processors (e.g., eSewa, Khalti, bank transfer) to complete transactions.\n- We may disclose information if required by law or to protect our rights.\n\n4. Data Security\n- We use industry-standard security measures to protect your data.\n- Payment proofs are stored securely and accessible only to authorized staff.\n- We do not store full payment card details on our servers.\n\n5. Cookies\n- We use cookies to enhance your browsing experience and analyze site traffic.\n- You can disable cookies in your browser settings, though some features may not work.\n\n6. Your Rights\n- You may request access, correction, or deletion of your personal data.\n- Contact us at support@nepaltechguard.com for any privacy-related requests.\n\n7. Contact\n- Email: support@nepaltechguard.com\n- Phone/WhatsApp: +977 9708962308\n- Address: Kathmandu, Nepal\n\nLast updated: 2026. We reserve the right to update this policy."],
            'terms' => ['title' => 'Terms of Use - Nepal TechGuard', 'content' => "Terms of Use - Nepal TechGuard\n\nBy accessing and using Nepal TechGuard (shop.hedztech.com), you agree to comply with and be bound by the following Terms of Use. Please read them carefully.\n\n1. Acceptance of Terms\n- By using this website, you accept these terms in full. If you disagree with any part, please do not use our services.\n\n2. Products and Services\n- We sell genuine software license keys for Windows, MS Office, Antivirus, Adobe, and other software.\n- All products are digital and delivered via email, WhatsApp, and SMS.\n- License terms are governed by the respective software vendors (Microsoft, Adobe, etc.).\n\n3. User Obligations\n- You must provide accurate information when placing an order.\n- You must not resell, redistribute, or share license keys beyond your license terms.\n- You must not use our services for any illegal or unauthorized purpose.\n\n4. Pricing and Availability\n- Prices are listed in Nepalese Rupees (NPR) and may change without notice.\n- We reserve the right to refuse or cancel any order.\n- Product availability is subject to stock and vendor supply.\n\n5. Intellectual Property\n- All content on this website, including text, images, and logos, is owned by Nepal TechGuard or its licensors.\n- You may not reproduce or distribute content without permission.\n\n6. Limitation of Liability\n- Nepal TechGuard is not liable for any indirect, incidental, or consequential damages arising from use of our products.\n- We provide activation support but are not responsible for issues caused by user hardware or third-party software.\n\n7. Governing Law\n- These terms are governed by the laws of Nepal. Any disputes will be resolved in Kathmandu, Nepal.\n\n8. Contact\n- Email: support@nepaltechguard.com\n- Phone/WhatsApp: +977 9708962308\n- Address: Kathmandu, Nepal\n\nLast updated: 2026. We reserve the right to update these terms."],
            'disclaimer' => ['title' => 'Disclaimer - Nepal TechGuard', 'content' => "Disclaimer - Nepal TechGuard\n\nNepal TechGuard is an independent software reseller. Please read this disclaimer carefully.\n\n1. Affiliation\n- Nepal TechGuard is not affiliated with, endorsed by, or sponsored by Microsoft, Adobe, or any other software vendor.\n- Product names, logos, and trademarks belong to their respective owners.\n\n2. Product Authenticity\n- We sell genuine software license keys sourced from authorized channels.\n- All keys are verified for activation before delivery.\n- We provide a satisfaction guarantee; contact us if a key fails to activate.\n\n3. No Warranty\n- While we strive for accuracy, we make no warranties regarding the completeness or reliability of information on this website.\n- Use of our products is at your own risk.\n\n4. Limitation of Liability\n- Nepal TechGuard shall not be liable for any loss or damage arising from the use of our products or website.\n- We are not responsible for third-party software issues, hardware incompatibility, or user errors during installation.\n\n5. External Links\n- Our website may contain links to third-party sites. We are not responsible for their content or privacy practices.\n\n6. Contact\n- Email: support@nepaltechguard.com\n- Phone/WhatsApp: +977 9708962308\n- Address: Kathmandu, Nepal\n\nLast updated: 2026. We reserve the right to update this disclaimer."],
            'about' => ['title' => 'About Nepal TechGuard - Trusted Software License Provider in Nepal', 'content' => "About Nepal TechGuard\n\nNepal TechGuard is your trusted source for genuine software license keys in Nepal. Founded with a mission to make authentic software accessible and affordable, we provide instant digital delivery of Windows, MS Office, Antivirus, Adobe, and other software licenses.\n\nWhy Choose Us?\n- 100% genuine license keys from authorized channels.\n- Instant delivery via WhatsApp, SMS, and Email within 60 seconds.\n- Competitive pricing for the Nepalese market.\n- 24/7 customer support and activation assistance.\n- Satisfaction guarantee on all products.\n\nOur Mission\nTo empower individuals, students, and businesses in Nepal with genuine software at fair prices, backed by reliable support.\n\nContact Us\n- Email: support@nepaltechguard.com\n- Phone/WhatsApp: +977 9708962308\n- Address: Kathmandu, Nepal"],
            'contact' => ['title' => 'Contact Nepal TechGuard - Customer Support', 'content' => "Contact Nepal TechGuard\n\nWe are here to help. Reach out to us for order support, activation assistance, or any inquiries.\n\nContact Information\n- Email: support@nepaltechguard.com\n- Phone/WhatsApp: +977 9708962308\n- Address: Kathmandu, Nepal\n- Business Hours: 24/7 (Online support)\n\nHow to Reach Us\n- For order-related queries, include your order number.\n- For technical support, describe the issue and include screenshots if possible.\n- We respond within 30 minutes during business hours.\n\nSocial Media\n- Facebook: https://facebook.com\n- Instagram: https://instagram.com\n- YouTube: https://youtube.com"],
            'blog' => ['title' => 'Blog - Nepal TechGuard', 'content' => 'Welcome to the Nepal TechGuard blog. Find guides, tips, and news about software licensing, activation, and digital security.'],
        ],
    ];
}
