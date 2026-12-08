import { productPath, absoluteUrl } from './productUrl';

const DEFAULT_WA = 'https://wa.me/9779708962308';

/** Normalize settings whatsapp_url or phone into a wa.me base (no query). */
export function whatsappBaseUrl(whatsappUrl) {
  const raw = (whatsappUrl || DEFAULT_WA).trim();
  try {
    const u = new URL(raw.startsWith('http') ? raw : `https://${raw}`);
    // Keep path like /9779708962308, drop existing text query
    return `${u.origin}${u.pathname.replace(/\/$/, '')}`;
  } catch {
    return DEFAULT_WA;
  }
}

/**
 * WhatsApp deep link asking about a specific product, with product URL prefilled.
 */
export function productWhatsAppUrl(product, whatsappUrl) {
  if (!product) return whatsappBaseUrl(whatsappUrl);
  const path = productPath(product);
  const link = typeof window !== 'undefined' ? absoluteUrl(path) : `https://shop.hedztech.com${path}`;
  const price = product.variants?.[0]?.price ?? product.price_min;
  const pricePart = price != null && Number(price) > 0 ? ` (Rs. ${Number(price).toLocaleString('en-NP')})` : '';
  const text = `Hi Nepal TechGuard, I want this product:\n${product.name}${pricePart}\n${link}`;
  return `${whatsappBaseUrl(whatsappUrl)}?text=${encodeURIComponent(text)}`;
}

export function hostingWhatsAppUrl({ planName, periodLabel, payToday, pageUrl }, whatsappUrl) {
  const price = Number(payToday) > 0
    ? ` — Rs. ${Number(payToday).toLocaleString('en-NP')}`
    : '';
  const link = pageUrl || (typeof window !== 'undefined' ? `${window.location.origin}/hosting` : 'https://shop.hedztech.com/hosting');
  const text = `Hi, I want to order ${planName} (${periodLabel})${price}\n${link}`;
  return `${whatsappBaseUrl(whatsappUrl)}?text=${encodeURIComponent(text)}`;
}
