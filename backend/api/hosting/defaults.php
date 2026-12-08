<?php
function hedztech_hosting_defaults(): array {
    $shared = [
        'Unlimited SSD Storage (FUP)',
        'Unlimited Bandwidth (FUP)',
        'Unlimited Email Accounts',
        'Free SSL Certificate',
        'Daily backups',
        '24/7 Email & Ticket Support',
    ];
    return [
        'published' => true,
        'hero' => [
            'title' => 'Cloud Hosting',
            'subtitle' => 'cPanel cloud hosting for Nepal — pick a plan and go live.',
            'cta' => 'See plans',
        ],
        'seo' => [
            'title' => 'Cloud Hosting Nepal | HedzTech Shop',
            'description' => 'Arambh, Uttam and Utkarsha Cloud hosting with free SSL, daily backups and 24/7 support. NPR pricing.',
        ],
        'default_period' => 'annually',
        'periods' => [
            ['id' => 'monthly', 'label' => 'Monthly', 'enabled' => true],
            ['id' => 'annually', 'label' => 'Annually', 'enabled' => true],
            ['id' => 'triennially', 'label' => 'Triannually', 'enabled' => true],
        ],
        'plans' => [
            [
                'id' => 'arambh',
                'name' => 'Arambh Cloud',
                'blurb' => 'Best for bloggers, new to cloud hosting, and anyone hosting a single site.',
                'badge' => null,
                'cta_label' => 'Order Now',
                'sort' => 1,
                'enabled' => true,
                'features' => array_merge(['1 Website'], $shared),
                'pricing' => [
                    'monthly' => ['display_per_mo' => 350, 'pay_today' => 350, 'renew_note' => 'Renews at Rs. 350 /mo', 'product_id' => null, 'variant_id' => null],
                    'annually' => ['display_per_mo' => 209, 'pay_today' => 2499, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                    'triennially' => ['display_per_mo' => 108, 'pay_today' => 3200, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                ],
            ],
            [
                'id' => 'uttam',
                'name' => 'Uttam Cloud',
                'blurb' => 'Single cPanel package that lets you host multiple websites in one plan.',
                'badge' => 'Most Popular',
                'cta_label' => 'Get Started',
                'sort' => 2,
                'enabled' => true,
                'features' => array_merge(['5 Websites'], $shared),
                'pricing' => [
                    'monthly' => ['display_per_mo' => 750, 'pay_today' => 750, 'renew_note' => 'Renews at Rs. 750 /mo', 'product_id' => null, 'variant_id' => null],
                    'annually' => ['display_per_mo' => 434, 'pay_today' => 5199, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                    'triennially' => ['display_per_mo' => 295, 'pay_today' => 6999, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                ],
            ],
            [
                'id' => 'utkarsha',
                'name' => 'Utkarsha Cloud',
                'blurb' => 'Powerful hosting package for a high-traffic single website.',
                'badge' => null,
                'cta_label' => 'Order Now',
                'sort' => 3,
                'enabled' => true,
                'features' => array_merge(['Unlimited Websites'], $shared),
                'pricing' => [
                    'monthly' => ['display_per_mo' => 1400, 'pay_today' => 1400, 'renew_note' => 'Renews at Rs. 1,400 /mo', 'product_id' => null, 'variant_id' => null],
                    'annually' => ['display_per_mo' => 534, 'pay_today' => 6399, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                    'triennially' => ['display_per_mo' => 562, 'pay_today' => 12999, 'renew_note' => 'Renews at same price', 'product_id' => null, 'variant_id' => null],
                ],
            ],
        ],
        'faqs' => [
            ['q' => 'How fast is activation?', 'a' => 'After payment confirmation we activate your cPanel hosting, usually within one business day.'],
            ['q' => 'Do plans include cPanel?', 'a' => 'Yes. Every Cloud plan includes a cPanel control panel for files, email, SSL and domains.'],
            ['q' => 'What does FUP mean?', 'a' => 'Fair Usage Policy — storage and bandwidth are generous for normal sites; abusive use may be limited.'],
            ['q' => 'How do renewals work?', 'a' => 'Your plan renews at the stated renew price for the same billing period unless you change or cancel.'],
        ],
    ];
}