/**
 * Canonical product path — matches sitemap + PHP SEO shell:
 * /product/{slug} (or /product/{id} if slug missing).
 */
export function productPath(product) {
  if (!product) return '/';
  const slug = (product.slug || '').trim();
  // Do not encodeURI here — React Router Link needs the raw path; encoding breaks some clicks/navigation.
  if (slug) return `/product/${slug}`;
  return `/product/${product.id}`;
}

export function absoluteUrl(path) {
  if (typeof window === 'undefined') return path || '/';
  const base = window.location.origin + (import.meta.env.BASE_URL || '/').replace(/\/$/, '');
  if (!path) return base;
  return `${base}${path.startsWith('/') ? path : `/${path}`}`;
}

export function absoluteImage(url) {
  if (!url) return undefined;
  if (/^https?:\/\//i.test(url)) return url;
  if (typeof window === 'undefined') return url;
  const base = window.location.origin + (import.meta.env.BASE_URL || '/').replace(/\/$/, '');
  return `${base}${url.startsWith('/') ? url : `/${url}`}`;
}
