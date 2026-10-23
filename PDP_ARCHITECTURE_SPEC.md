# Product Detail Page (PDP) Architecture - Technical Specification

## 1. Overview

This document defines the functional requirements and technical architecture for the Product Detail Page (PDP) of the Nepal TechGuard e-commerce website. The PDP is the primary conversion and SEO asset for each product in the catalog.

---

## 2. URL Structure Requirements

### 2.1 Canonical URL Format
```
/product/{id}/{slug}
```

**Examples:**
- `/product/1/windows-11-pro-retail-key`
- `/product/4/ms-office-2021-pro-plus`
- `/product/7/quick-heal-total-security-1y`

### 2.2 URL Rules
- **Unique per product**: Each product must have exactly one canonical URL
- **Slug-based**: Human-readable slug derived from product name (lowercase, hyphenated)
- **ID fallback**: If slug is missing, fall back to `/product/{id}` (301 redirect to canonical if slug available)
- **Canonical tag**: `<link rel="canonical" href="https://shop.hedztech.com/product/{id}/{slug}" />` on every PDP
- **No query parameters in canonical**: Strip tracking params from canonical URL
- **Trailing slash**: No trailing slash (consistent with SPA routing)

### 2.3 Routing (React Router)
```jsx
<Route path="product/:id/:slug?" element={<Product />} />
```
- `:id` - Required product identifier (numeric)
- `:slug?` - Optional SEO-friendly slug
- On load, if URL slug mismatches product slug, redirect to canonical URL (301-equivalent via `replace: true`)

---

## 3. Front-End Behavior

### 3.1 Navigation Flow
1. User clicks product card on listing page (Home, Category, Search)
2. `Link to={productUrl}` triggers client-side navigation (no full page reload)
3. `Product` component mounts, reads `:id` and `:slug` from `useParams()`
4. API call: `products.get(id)` fetches full product data
5. On success: render product details; if slug mismatches, `navigate()` to canonical URL
6. On failure: show "Product not found" message

### 3.2 Data Loading
- **Primary API**: `GET /api/products/single.php?id={id}` or `?slug={slug}`
- **Related products**: `GET /api/products/index.php?category_id={catId}&limit=8`
- **Settings**: Loaded via context (cart, site settings)
- **Loading state**: Show skeleton/spinner while fetching
- **Error state**: Show "Product not found" with link back to home

### 3.3 State Management
- Local component state: `product`, `related`, `loading`, `selectedVariant`, `qty`
- Cart state: Global via `CartContext` (localStorage persisted)
- Settings: Global via `SettingsContext`

### 3.4 Image Handling
- Primary image: `product.image_url` with `loading="lazy"` and `onError` fallback to `/api/cover.php`
- Alt text: Use product name for accessibility and SEO
- Responsive: `object-fit: contain` with aspect-ratio container
- Mobile: Max-height constraints to prevent oversized images

---

## 4. Content Layout Best Practices (SEO-Optimized)

### 4.1 Page Structure (Top to Bottom)

```
┌─────────────────────────────────────────────┐
│ Breadcrumbs: Home > Product Detail > Name   │
├─────────────────────────────────────────────┤
│ ┌─────────────┐  ┌───────────────────────┐ │
│ │             │  │ Product Title (H1)     │ │
│ │   Product   │  │ Rating + Reviews       │ │
│ │   Image     │  │ Specs Table            │ │
│ │  (aspect    │  │ Price + Discount       │ │
│ │   1:1)      │  │ [Buy Now Button]       │ │
│ │             │  │ Delivery Info          │ │
│ └─────────────┘  └───────────────────────┘ │
├─────────────────────────────────────────────┤
│ Product Description (H2)                     │
│ - Long-form SEO content (300-800 words)      │
│ - Features list                              │
│ - Use cases                                  │
├─────────────────────────────────────────────┤
│ FAQ Section (H2)                             │
│ - 4-6 questions with answers                 │
│ - FAQPage schema                             │
├─────────────────────────────────────────────┤
│ Related Products (H2)                        │
│ - 4-8 related product cards                  │
├─────────────────────────────────────────────┤
│ Share Buttons (Social)                       │
└─────────────────────────────────────────────┘
```

### 4.2 Heading Hierarchy
- **H1**: Product name (only one per page)
- **H2**: "Product Description", "Specifications", "FAQs", "Related Products"
- **H3**: FAQ questions, related product names

### 4.3 Content Requirements for SEO
- **Meta Title**: `{Product Name} | Nepal TechGuard` (max 60 chars)
- **Meta Description**: 150-160 chars, include price, key features, "Nepal"
- **Product Description**: 300-800 words minimum, keyword-rich, unique per product
- **Alt Text**: Product name + brand hint for all images
- **Internal Links**: Link to category page and related products
- **Structured Data**: Product, Offer, BreadcrumbList, FAQPage schemas

### 4.4 Content Sections (Visible on Page)

1. **Product Title** (H1) - Exact product name
2. **Short Description** - 1-2 sentence summary
3. **Specifications Table** - Version, availability, brand, region, delivery
4. **Price Block** - Current price, original price, discount %, savings
5. **Buy Now Button** - Primary CTA
6. **Long Description** (H2) - Detailed product info, features, use cases
7. **FAQ Section** (H2) - 4-6 Q&As with FAQPage schema
8. **Related Products** (H2) - Cross-sell/up-sell
9. **Social Share** - Facebook, Twitter, LinkedIn, WhatsApp

---

## 5. SEO Implementation

### 5.1 Meta Tags (via SEO.jsx)
```jsx
<SEO
  title={product.name}
  description={productDescription}  // short_description || description || fallback
  image={product.image_url}
  canonicalPath={canonicalPath}      // /product/{id}/{slug}
  type="product"
  keywords={product.name + ', ' + product.category_name + ', Nepal'}
  jsonLd={combinedJsonLd}           // [Product, BreadcrumbList, FAQPage]
/>
```

### 5.2 Structured Data (JSON-LD)

**Product Schema:**
```json
{
  "@type": "Product",
  "name": "Product Name",
  "description": "Product description",
  "image": "image_url",
  "sku": "product_id",
  "category": "category_name",
  "brand": { "@type": "Brand", "name": "brand_name" },
  "offers": {
    "@type": "Offer",
    "price": "price",
    "priceCurrency": "NPR",
    "availability": "InStock",
    "seller": { "@type": "Organization", "name": "Nepal TechGuard" }
  },
  "aggregateRating": { "ratingValue": "4.5", "reviewCount": "10" }
}
```

**BreadcrumbList Schema:**
```json
{
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "position": 1, "name": "Home", "item": "https://shop.hedztech.com/" },
    { "position": 2, "name": "Products", "item": "https://shop.hedztech.com/" },
    { "position": 3, "name": "Product Name", "item": "https://shop.hedztech.com/product/{id}/{slug}" }
  ]
}
```

**FAQPage Schema:**
```json
{
  "@type": "FAQPage",
  "mainEntity": [
    { "@type": "Question", "name": "Is this a genuine license key?", "acceptedAnswer": { "@type": "Answer", "text": "..." } }
  ]
}
```

### 5.3 Technical SEO Checklist
- [ ] Unique title tag per product
- [ ] Unique meta description per product (150-160 chars)
- [ ] Canonical URL set correctly
- [ ] H1 contains product name
- [ ] Image alt text populated
- [ ] Structured data validates (Google Rich Results Test)
- [ ] Mobile-friendly (responsive design)
- [ ] Fast load time (lazy images, code splitting)
- [ ] Internal links to category and related products
- [ ] Sitemap includes product URL

---

## 6. Performance Requirements

- **First Contentful Paint**: < 2s
- **Largest Contentful Paint**: < 2.5s
- **Cumulative Layout Shift**: < 0.1
- **Image loading**: Lazy load below fold, eager for above fold
- **Code splitting**: Lazy load admin routes, 3D components
- **API caching**: Cache product data for 5 minutes

---

## 7. Accessibility Requirements

- All images have descriptive alt text
- Color contrast meets WCAG AA (4.5:1 for text)
- Keyboard navigation support
- Focus indicators visible
- Screen reader friendly (aria-labels on buttons)
- Reduced motion support (`prefers-reduced-motion`)

---

## 8. Error Handling

- **404 (Product not found)**: Show friendly message with link to home/category
- **API failure**: Show retry button, fallback to cached data if available
- **Image load failure**: Show placeholder via `/api/cover.php`
- **Network offline**: Show cached product if available

---

## 9. Implementation Checklist

- [x] Route defined: `product/:id/:slug?`
- [x] Product component fetches by id/slug
- [x] Slug canonicalization redirect
- [x] SEO component with meta tags
- [x] Product/Offer/Breadcrumb/FAQ JSON-LD
- [x] Related products section
- [x] Image lazy loading
- [x] Mobile responsive design
- [ ] Long-form description rendered on page (needs enhancement)
- [ ] FAQ section visible on page (needs enhancement)
- [ ] AggregateRating from reviews (needs review system)
- [ ] Code splitting for performance
- [ ] Image alt text standardized

---

## 10. Files Involved

| File | Purpose |
|------|---------|
| `frontend/src/pages/Product.jsx` | PDP component |
| `frontend/src/components/SEO.jsx` | Meta tags + JSON-LD |
| `frontend/src/api.js` | Product API calls |
| `backend/api/products/single.php` | Product data endpoint |
| `backend/api/products/index.php` | Related products |
| `frontend/src/index.css` | PDP styling |

---

*Document version: 1.0 | Last updated: 2026-10-21*
