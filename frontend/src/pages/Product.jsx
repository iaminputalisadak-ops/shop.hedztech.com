import React, { useEffect, useState } from 'react';
import { useParams, Link, useNavigate, useLocation } from 'react-router-dom';
import { products } from '../api';
import { useCart } from '../context/CartContext';
import SEO from '../components/SEO';
import { productPath, absoluteUrl, absoluteImage } from '../utils/productUrl';
import { getProductSeo } from '../utils/productSeo';
import ProductWhatsAppButton from '../components/ProductWhatsAppButton';
import ProductCard from '../components/ProductCard';

const FacebookIcon = () => <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>;
const TwitterIcon = () => <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M23 3a10.9 10.9 0 0 1-3.14 1.53 4.48 4.48 0 0 0-7.86 3v1A10.66 10.66 0 0 1 3 4s-4 9 5 13a11.64 11.64 0 0 1-7 2c9 5 20 0 20-11.5a4.5 4.5 0 0 0-.08-.83A10.33 10.33 0 0 0 23 3z"/></svg>;
const LinkedinIcon = () => <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/></svg>;
const WhatsAppIcon = () => <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>;
const CartIcon = () => <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/></svg>;

export default function Product() {
  const { id, slug } = useParams();
  const location = useLocation();
  const [product, setProduct] = useState(null);
  const [seo, setSeo] = useState(null);
  const [related, setRelated] = useState([]);
  const [loading, setLoading] = useState(true);
  const [notFound, setNotFound] = useState(false);
  const [selectedVariant, setSelectedVariant] = useState(null);
  const [qty, setQty] = useState(1);
  const { addItem } = useCart();
  const navigate = useNavigate();

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setNotFound(false);
    setSeo(null);
    products.get(id).then(async (r) => {
      if (cancelled) return null;
      const fetched = r.data;
      if (!fetched) {
        setNotFound(true);
        setProduct(null);
        return null;
      }
      setProduct(fetched);
      if (fetched?.variants?.length) setSelectedVariant(fetched.variants[0]);

      const resolvedSeo = await getProductSeo(fetched);
      if (!cancelled) setSeo(resolvedSeo);

      // Canonicalize to /product/{slug} (matches sitemap + PHP shell)
      const desired = productPath(fetched);
      if (desired && location.pathname !== desired) {
        navigate(desired, { replace: true });
      }

      return products.list({ category_id: fetched?.category_id, limit: 12 });
    }).then((r) => {
      if (cancelled || !r) return;
      const rows = r?.data || [];
      const pid = parseInt(String(id).replace(/\D/g, ''), 10);
      setRelated(rows.filter((p) => p.id !== pid && p.slug !== id).slice(0, 4));
    }).catch(() => {
      if (!cancelled) {
        setNotFound(true);
        setProduct(null);
      }
    }).finally(() => {
      if (!cancelled) setLoading(false);
    });
    return () => { cancelled = true; };
  }, [id, slug]);

  if (loading || (product && !seo)) return <div className="product-page"><div className="product-loading">Loading…</div></div>;
  if (notFound || !product) {
    return (
      <div className="product-page" style={{ padding: '2rem 1.5rem', maxWidth: 720, margin: '0 auto' }}>
        <SEO title="Product Not Found" description="This product listing was not found." canonicalPath={location.pathname} noindex />
        <h1 style={{ fontFamily: 'var(--font-head)' }}>Product not found</h1>
        <p style={{ color: 'var(--text-muted)' }}>This product may have been removed or the URL is incorrect.</p>
        <Link to="/">Return to homepage</Link>
      </div>
    );
  }

  const price = selectedVariant ? selectedVariant.price : product.price_min;
  const originalPrice = selectedVariant?.original_price || product.original_price || 0;
  const discountPercent = originalPrice > 0 ? Math.round(((originalPrice - price) / originalPrice) * 100) : product.discount_percent || 0;
  const savings = originalPrice > 0 ? originalPrice - price : 0;
  const shareUrl = encodeURIComponent(window.location.href);
  const shareTitle = encodeURIComponent(product.name);

  const handleBuyNow = () => {
    addItem({
      productId: product.id,
      variantId: selectedVariant?.id ?? null,
      productName: product.name,
      variantName: selectedVariant?.name ?? null,
      imageUrl: product.image_url ?? null,
      unitPrice: price,
      quantity: qty,
    });
    navigate('/checkout');
  };

  const canonicalPath = seo.canonicalOverride
    ? (seo.canonicalOverride.startsWith('http') ? new URL(seo.canonicalOverride).pathname : seo.canonicalOverride)
    : productPath(product);
  const pageUrl = absoluteUrl(canonicalPath);
  const imageAbs = absoluteImage(seo.ogImage || product.image_url);
  const imageAlt = `${product.name}${product.category_name ? ` – ${product.category_name}` : ''} license key Nepal`;

  const productJsonLd = {
    '@context': 'https://schema.org',
    '@type': 'Product',
    name: product.name,
    description: seo.metaDescription,
    image: imageAbs || undefined,
    sku: product.sku || product.id?.toString(),
    category: product.category_name || undefined,
    brand: product.brand_name ? { '@type': 'Brand', name: product.brand_name } : undefined,
    offers: {
      '@type': 'Offer',
      price: String(price),
      priceCurrency: 'NPR',
      availability: Number(price) > 0 ? 'https://schema.org/InStock' : 'https://schema.org/OutOfStock',
      url: pageUrl,
      seller: { '@type': 'Organization', name: 'Nepal TechGuard' },
    },
  };
  if (product.rating > 0 && product.review_count > 0) {
    productJsonLd.aggregateRating = {
      '@type': 'AggregateRating',
      ratingValue: String(product.rating),
      reviewCount: product.review_count,
    };
  }

  const breadcrumbJsonLd = {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Home', item: absoluteUrl('/') },
      ...(product.category_slug
        ? [{ '@type': 'ListItem', position: 2, name: product.category_name || 'Category', item: absoluteUrl(`/category/${product.category_slug}`) }]
        : [{ '@type': 'ListItem', position: 2, name: 'Products', item: absoluteUrl('/') }]),
      { '@type': 'ListItem', position: 3, name: product.name, item: pageUrl },
    ],
  };

  const faqs = seo.faq || [];
  const productFaqJsonLd = faqs.length
    ? {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        mainEntity: faqs.map((f) => ({
          '@type': 'Question',
          name: f.q,
          acceptedAnswer: { '@type': 'Answer', text: f.a },
        })),
      }
    : null;

  const combinedJsonLd = [productJsonLd, breadcrumbJsonLd, ...(productFaqJsonLd ? [productFaqJsonLd] : [])];
  const keywordList = [seo.primaryKeyword, ...(seo.secondaryKeywords || [])].filter(Boolean);

  return (
    <div className="product-page">
      <SEO
        title={seo.seoTitle}
        description={seo.metaDescription}
        image={imageAbs}
        canonicalPath={canonicalPath}
        type="product"
        keywords={keywordList}
        ogTitle={seo.ogTitle}
        ogDescription={seo.ogDescription}
        noindex={seo.noindex}
        jsonLd={combinedJsonLd}
      />
      <nav className="product-breadcrumb" aria-label="Breadcrumb">
        <Link to="/">Home</Link>
        <span className="product-breadcrumb-sep">&gt;</span>
        {product.category_slug ? (
          <Link to={`/category/${product.category_slug}`}>{product.category_name || 'Category'}</Link>
        ) : (
          <span>{product.category_name || 'Category'}</span>
        )}
        <span className="product-breadcrumb-sep">&gt;</span>
        <span>{product.name}</span>
      </nav>

      <div className="product-detail">
        <div className="product-left">
          <div className="product-image-wrap">
            {product.discount_percent > 0 || discountPercent > 0 ? (
              <span className="product-sale-badge">Sale!</span>
            ) : null}
             {product.image_url ? (
               <img
                 src={product.image_url}
                 alt={imageAlt}
                 className="product-image"
                 width="600"
                 height="600"
                 loading="eager"
                 fetchPriority="high"
                 onError={(e) => {
                   e.target.onerror = null;
                   e.target.src = `/backend/cover.php?title=${encodeURIComponent(product.name || 'Product')}&slug=${encodeURIComponent(product.slug || '')}`;
                 }}
               />
             ) : (
               <div className="product-image-placeholder">No image</div>
             )}
          </div>
          <p className="product-disclaimer">This image is for product reference only.</p>
          <p className="product-delivery-info">
            Instant Serial Key on WhatsApp, SMS and Email Delivery. Within a minute.
          </p>
          <div className="product-share">
            <a href={`https://www.facebook.com/sharer/sharer.php?u=${shareUrl}`} target="_blank" rel="noopener noreferrer" className="product-share-btn" aria-label="Facebook"><FacebookIcon /></a>
            <a href={`https://twitter.com/intent/tweet?url=${shareUrl}&text=${shareTitle}`} target="_blank" rel="noopener noreferrer" className="product-share-btn" aria-label="Twitter"><TwitterIcon /></a>
            <a href={`https://www.linkedin.com/shareArticle?mini=true&url=${shareUrl}&title=${shareTitle}`} target="_blank" rel="noopener noreferrer" className="product-share-btn" aria-label="LinkedIn"><LinkedinIcon /></a>
            <a href={`https://wa.me/?text=${shareTitle}%20${shareUrl}`} target="_blank" rel="noopener noreferrer" className="product-share-btn" aria-label="WhatsApp"><WhatsAppIcon /></a>
          </div>
        </div>

        <div className="product-right">
          <h1 className="product-title">{seo.h1 || product.name}</h1>
          <div className="product-reviews">
            <span className="product-stars">{'★'.repeat(Math.round(product.rating || 0))}{'☆'.repeat(5 - Math.round(product.rating || 0))}</span>
            <span className="product-review-count">({product.review_count || 0} customer reviews)</span>
          </div>

          <dl className="product-specs">
            <div className="product-spec"><dt>Availability</dt><dd style={{ color: 'var(--success)' }}>{product.availability || 'In Stock'}</dd></div>
            <div className="product-spec"><dt>Version</dt><dd>{product.version_info || 'Latest'}</dd></div>
            <div className="product-spec"><dt>Sold Keys</dt><dd style={{ color: 'var(--success)' }}>{(product.sold_count || 0)}+</dd></div>
            <div className="product-spec"><dt>Delivery</dt><dd>Digital delivery within 60 seconds</dd></div>
            <div className="product-spec"><dt>Brand Name</dt><dd>{product.brand_name || product.category_name || '—'}</dd></div>
            <div className="product-spec"><dt>Region</dt><dd>{product.region || 'Nepal'}</dd></div>
          </dl>

          <div className="product-price-block">
            <span className="product-price-current">Rs. {price}</span>
            {originalPrice > 0 && (
              <>
                <span className="product-price-original">Rs. {originalPrice}</span>
                <p className="product-savings">You save Rs. {savings.toFixed(0)} ({discountPercent}% Discount)</p>
              </>
            )}
          </div>
          <p className="product-delivery-note">Instant Free Digital Delivery within 60 sec</p>

          {product.variants?.length > 0 && (
            <div className="form-group product-variant-select">
              <label>Select Option</label>
              <select value={selectedVariant?.id ?? ''} onChange={(e) => setSelectedVariant(product.variants.find((v) => v.id === parseInt(e.target.value, 10)))}>
                {product.variants.map((v) => (
                  <option key={v.id} value={v.id}>Rs. {v.price} – {v.name}</option>
                ))}
              </select>
            </div>
          )}

          <div className="form-group product-qty-select">
            <label>Select Quantity:</label>
            <div className="product-qty-options">
              {[1, 2, 3, 4, 5].map((n) => (
                <label key={n} className="product-qty-option">
                  <input type="radio" name="qty" value={n} checked={qty === n} onChange={() => setQty(n)} />
                  <span>{n}</span>
                </label>
              ))}
            </div>
          </div>

          <div className="product-cta-row">
            <button type="button" className="btn btn-buy-now" onClick={handleBuyNow}>
              <CartIcon />
              Buy Now
            </button>
            <ProductWhatsAppButton product={product} variant="detail" />
          </div>
        </div>
      </div>

      {(seo.intro || product.description || product.short_description) && (
        <section className="product-description-section" style={{ marginTop: '2rem', padding: '1.5rem', background: 'var(--surface)', borderRadius: 'var(--radius)', border: '1px solid var(--border)' }}>
          <h2 style={{ fontFamily: 'var(--font-head)', fontSize: '1.5rem', marginBottom: '1rem', color: 'var(--text)' }}>
            About this product
          </h2>
          {seo.intro && (
            <p style={{ color: 'var(--text)', marginBottom: '1rem', lineHeight: 1.7 }}>{seo.intro}</p>
          )}
          {product.short_description && (
            <p style={{ color: 'var(--text-muted)', fontStyle: 'italic', marginBottom: '1rem', lineHeight: 1.6 }}>
              {product.short_description}
            </p>
          )}
          {product.description && (
            <div style={{ color: 'var(--text)', lineHeight: 1.7, whiteSpace: 'pre-wrap' }}>
              {product.description}
            </div>
          )}
          {seo.uniqueSellingPoints?.length > 0 && (
            <>
              <h3 style={{ fontFamily: 'var(--font-head)', fontSize: '1.15rem', margin: '1.25rem 0 0.5rem' }}>Key points</h3>
              <ul style={{ margin: 0, paddingLeft: '1.25rem', color: 'var(--text)', lineHeight: 1.7 }}>
                {seo.uniqueSellingPoints.map((point) => (
                  <li key={point}>{point}</li>
                ))}
              </ul>
            </>
          )}
          {seo.whoFor && (
            <>
              <h3 style={{ fontFamily: 'var(--font-head)', fontSize: '1.15rem', margin: '1.25rem 0 0.5rem' }}>Who this is for</h3>
              <p style={{ color: 'var(--text-muted)', lineHeight: 1.6 }}>{seo.whoFor}</p>
            </>
          )}
        </section>
      )}

      {faqs.length > 0 && (
        <section className="product-faq-section" style={{ marginTop: '2rem', padding: '1.5rem', background: 'var(--surface)', borderRadius: 'var(--radius)', border: '1px solid var(--border)' }}>
          <h2 style={{ fontFamily: 'var(--font-head)', fontSize: '1.5rem', marginBottom: '1rem', color: 'var(--text)' }}>
            Frequently Asked Questions
          </h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {faqs.map((faq, i) => (
              <details key={i} style={{ padding: '0.75rem', background: 'var(--surface2)', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border)' }}>
                <summary style={{ fontWeight: 600, cursor: 'pointer', color: 'var(--text)' }}>{faq.q}</summary>
                <p style={{ marginTop: '0.5rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>{faq.a}</p>
              </details>
            ))}
          </div>
        </section>
      )}

      {related.length > 0 && (
        <section className="product-related">
          <h2 className="product-related-title">
            Related {product.category_name || 'Products'}
          </h2>
          <div className="product-related-grid">
            {related.map((p) => (
              <ProductCard key={p.id} product={p} categoryName={p.category_name || product.category_name} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
