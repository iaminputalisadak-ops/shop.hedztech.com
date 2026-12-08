import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import { productPath } from '../utils/productUrl';
import ProductWhatsAppButton from './ProductWhatsAppButton';

/**
 * Fully clickable product card.
 * Opening the product uses navigate() (and a real href) so cards always open
 * even when overlays / nested controls previously blocked Link clicks.
 */
export default function ProductCard({ product, categoryName }) {
  const navigate = useNavigate();
  const { addItem } = useCart();
  if (!product) return null;

  const variants = product.variants || [];
  const prices = variants.map((v) => Number(v.price)).filter((n) => Number.isFinite(n));
  const minPrice = prices.length ? Math.min(...prices) : Number(product.price_min || 0);
  const maxPrice = prices.length ? Math.max(...prices) : Number(product.price_max || minPrice);
  const displayPrice = maxPrice > minPrice ? `Rs. ${minPrice} - Rs. ${maxPrice}` : `Rs. ${minPrice}`;
  const original = Number(product.original_price || variants?.[0]?.original_price || 0);
  const hasDiscount = original > 0 && original > minPrice;
  const productUrl = productPath(product);
  const alt = `${product.name}${categoryName ? ` – ${categoryName}` : ''}`;

  const openProduct = (e) => {
    if (e) {
      e.preventDefault();
      e.stopPropagation();
    }
    navigate(productUrl);
  };

  const handleBuy = (e) => {
    e.preventDefault();
    e.stopPropagation();
    const v = variants[0];
    addItem({
      productId: product.id,
      variantId: v?.id ?? null,
      productName: product.name,
      variantName: v?.name ?? null,
      imageUrl: product.image_url ?? null,
      unitPrice: Number(v?.price ?? product.price_min ?? 0),
      quantity: 1,
    });
    navigate('/checkout');
  };

  return (
    <article className="product-card">
      <a
        href={productUrl}
        className="product-card-link"
        onClick={openProduct}
      >
        {product.image_url ? (
          <div className="product-thumb">
            <img
              className="product-thumb-img"
              src={product.image_url}
              alt={alt}
              loading="lazy"
              width="320"
              height="320"
              onError={(e) => {
                e.target.onerror = null;
                e.target.src = `/backend/cover.php?title=${encodeURIComponent(product.name || 'Product')}&slug=${encodeURIComponent(product.slug || '')}`;
              }}
            />
          </div>
        ) : (
          <div className="product-thumb product-thumb--empty" aria-hidden="true" />
        )}
        <h3 className="product-card-title">{product.name}</h3>
        <div className="product-card-price-row">
          <span className="product-card-price-current">{displayPrice}</span>
          {hasDiscount && (
            <span className="product-card-price-original">Rs. {original}</span>
          )}
        </div>
      </a>
      <div className="product-card-actions">
        <button type="button" className="btn btn-primary btn-sm product-card-btn" onClick={handleBuy}>
          Buy now
        </button>
        <ProductWhatsAppButton product={product} variant="card" />
      </div>
    </article>
  );
}
