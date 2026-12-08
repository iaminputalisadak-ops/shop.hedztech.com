const SITE_BRAND = 'Nepal TechGuard';

let catalogPromise = null;
let catalogCache = null;

async function loadCatalog() {
  if (catalogCache) return catalogCache;
  if (!catalogPromise) {
    catalogPromise = fetch(`${import.meta.env.BASE_URL || '/'}product-seo.json`, { credentials: 'same-origin' })
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        catalogCache = data || { byId: {}, bySlug: {} };
        return catalogCache;
      })
      .catch(() => {
        catalogCache = { byId: {}, bySlug: {} };
        return catalogCache;
      });
  }
  return catalogPromise;
}

export function preloadProductSeo() {
  return loadCatalog();
}

/**
 * Resolve unique SEO strategy for a product.
 * Priority: API/DB seo_* fields → generated catalog → safe fallbacks.
 */
export async function getProductSeo(product) {
  if (!product) return null;
  const catalog = await loadCatalog();
  const fromDb = product.seo && typeof product.seo === 'object' ? product.seo : null;
  const fromCatalog =
    (product.slug && catalog.bySlug?.[product.slug]) ||
    catalog.byId?.[String(product.id)] ||
    null;

  const price = Number(product.price_min ?? product.price ?? 0);
  const priceLabel = price > 0 ? `Rs. ${price.toLocaleString('en-NP')}` : 'see live price';
  const rawDesc = (product.short_description || product.description || '').replace(/\s+/g, ' ').trim();

  const fallbackTitle = `${product.name} – License Key Nepal`;
  const fallbackMeta = (() => {
    const base = rawDesc || `Buy genuine ${product.name} in Nepal. Instant WhatsApp/email delivery with activation support.`;
    const withPrice = base.includes('Rs.') || base.includes('NPR') ? base : `${base} Price ${priceLabel}.`;
    if (withPrice.length > 160) return withPrice.slice(0, 157).trim() + '…';
    if (withPrice.length < 120) return (withPrice + ' Genuine key · Nepal TechGuard.').slice(0, 160);
    return withPrice;
  })();

  const seoTitle =
    (fromDb?.seo_title || fromDb?.seoTitle || product.seo_title || fromCatalog?.seoTitle || fallbackTitle).trim();
  const metaDescription =
    (fromDb?.seo_description || fromDb?.seoDescription || product.seo_description || fromCatalog?.metaDescription || fallbackMeta).trim();

  return {
    seoTitle,
    metaDescription,
    h1: fromCatalog?.h1 || product.name,
    intro: fromCatalog?.intro || null,
    uniqueSellingPoints: fromCatalog?.uniqueSellingPoints || [],
    whoFor: fromCatalog?.whoFor || null,
    faq: (fromCatalog?.faq && fromCatalog.faq.length ? fromCatalog.faq : null),
    primaryKeyword: fromCatalog?.primaryKeyword || `${product.name} Nepal`,
    secondaryKeywords: fromCatalog?.secondaryKeywords || [],
    longTailKeywords: fromCatalog?.longTailKeywords || [],
    searchIntent: fromCatalog?.searchIntent || 'transactional',
    relatedSearchTerms: fromCatalog?.relatedSearchTerms || [],
    ogTitle: fromDb?.og_title || fromDb?.ogTitle || product.og_title || seoTitle,
    ogDescription: fromDb?.og_description || fromDb?.ogDescription || product.og_description || metaDescription,
    ogImage: fromDb?.og_image_url || fromDb?.ogImage || product.og_image_url || product.image_url,
    canonicalOverride: fromDb?.canonical_url || product.canonical_url || null,
    noindex: !!(fromDb?.noindex || product.noindex),
    source: fromDb?.seo_title || product.seo_title ? 'db' : fromCatalog ? 'catalog' : 'fallback',
  };
}

/** Avoid double-appending brand in <title>. */
export function normalizePageTitle(title, brand = SITE_BRAND) {
  if (!title) return brand;
  const t = String(title).trim();
  const brandRe = new RegExp(`\\s*[|–-]\\s*${brand.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\s*$`, 'i');
  if (brandRe.test(t)) return t;
  if (t.toLowerCase().includes(brand.toLowerCase())) return t;
  return `${t} | ${brand}`;
}

export { SITE_BRAND };
