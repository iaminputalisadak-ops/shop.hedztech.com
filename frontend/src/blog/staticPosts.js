// Static blog posts served from /blog-posts.json (same file the PHP SEO shell and sitemap read).
let cache = null;

export function loadStaticPosts() {
  if (!cache) {
    cache = fetch('/blog-posts.json')
      .then((r) => (r.ok ? r.json() : []))
      .then((d) => (Array.isArray(d) ? d : []))
      .catch(() => []);
  }
  return cache;
}

let initialBlog;

function readInitialBlog() {
  if (initialBlog === undefined) {
    initialBlog = null;
    const el = typeof document !== 'undefined' ? document.getElementById('initial-blog') : null;
    if (el) {
      try { initialBlog = JSON.parse(el.textContent); } catch { initialBlog = null; }
    }
  }
  return initialBlog;
}

// Server-embedded data for the blog post the page was loaded on: { remote, static } or null.
export function getInitialBlogPost(slug) {
  const d = readInitialBlog();
  return d && !d.list && d.slug === slug ? d : null;
}

// Server-embedded data for the blog index: { remote: [...], static: [...] } or null.
export function getInitialBlogList() {
  const d = readInitialBlog();
  return d && d.list ? d : null;
}

export function staticToListItem(p) {
  return {
    slug: p.slug,
    title: p.title,
    description: p.description || '',
    coverImage: p.cover || p.image || '',
    publishedAt: p.publishedAt || '',
    tags: p.tags || ['Article'],
  };
}

export function staticToPost(p) {
  return {
    slug: p.slug,
    title: p.title,
    rawTitle: p.title,
    description: p.description || '',
    coverImage: p.cover || p.image || '',
    coverAlt: p.coverAlt || '',
    faq: p.faq || [],
    publishedAt: p.publishedAt || '',
    tags: p.tags || [],
    content_html: p.html || '',
  };
}
