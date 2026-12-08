import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import { categories, products } from '../api';
import SEO from '../components/SEO';
import ProductCard from '../components/ProductCard';
import { productPath, absoluteUrl } from '../utils/productUrl';
import categorySeoData from '../data/category-seo.json';

const sectionStyle = { padding: '2rem 1.5rem', maxWidth: 1200, margin: '0 auto' };

export default function Category() {
  const { slug } = useParams();
  const [category, setCategory] = useState(null);
  const [list, setList] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    categories.list().then((r) => {
      const c = (r.data || []).find((x) => x.slug === slug);
      setCategory(c);
      if (c) return products.list({ category_id: c.id });
      return { data: [] };
    }).then((r) => {
      setList(r.data || []);
    }).catch(() => {}).finally(() => setLoading(false));
  }, [slug]);

  if (loading) {
    return (
      <div className="page-section" style={sectionStyle}>
        <div className="loading-pulse">
          <div className="loading-dot" /><div className="loading-dot" /><div className="loading-dot" />
        </div>
      </div>
    );
  }
  if (!category) return <div className="page-section" style={sectionStyle}>Category not found.</div>;

  const catSeo = categorySeoData.bySlug?.[category.slug] || {};
  const categoryDesc =
    category.seo_description ||
    catSeo.metaDescription ||
    category.description ||
    `Buy ${category.name} license keys in Nepal. Genuine software, instant delivery.`;
  const categoryTitle =
    category.seo_title ||
    catSeo.seoTitle ||
    `${category.name} License Keys - Buy Online in Nepal`;
  const categoryIntro = catSeo.intro || category.description || categoryDesc;
  const categoryFaqs = catSeo.faq || [];

  const canonicalPath = `/category/${category.slug}`;
  const categoryItemList = {
    '@context': 'https://schema.org',
    '@type': 'ItemList',
    name: category.name,
    itemListElement: (list || []).map((p, idx) => ({
      '@type': 'Product',
      position: idx + 1,
      name: p.name,
      url: absoluteUrl(productPath(p)),
      image: p.image_url || undefined,
      offers: { '@type': 'Offer', price: String(p.variants?.[0]?.price ?? p.price_min ?? 0), priceCurrency: 'NPR' },
    })),
  };
  const faqJsonLd = categoryFaqs.length
    ? {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        mainEntity: categoryFaqs.map((f) => ({
          '@type': 'Question',
          name: f.q,
          acceptedAnswer: { '@type': 'Answer', text: f.a },
        })),
      }
    : null;

  return (
    <motion.section
      className="page-section"
      style={sectionStyle}
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.4 }}
    >
      <SEO
        title={categoryTitle}
        description={categoryDesc}
        keywords={`${catSeo.primaryKeyword || category.name}, ${category.name} license key Nepal, buy ${category.name} Nepal, genuine ${category.name}, ${category.name} price Nepal`}
        canonicalPath={canonicalPath}
        type="website"
        jsonLd={[
          categoryItemList,
          {
            '@context': 'https://schema.org',
            '@type': 'BreadcrumbList',
            itemListElement: [
              { '@type': 'ListItem', position: 1, name: 'Home', item: absoluteUrl('/') },
              { '@type': 'ListItem', position: 2, name: category.name, item: absoluteUrl(canonicalPath) },
            ],
          },
          ...(faqJsonLd ? [faqJsonLd] : []),
        ]}
      />
      <motion.h1
        style={{ fontFamily: 'var(--font-head)', fontSize: '1.75rem', marginBottom: 8 }}
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
      >
        {catSeo.h1 || category.name}
      </motion.h1>
      <motion.p
        style={{ color: 'var(--text-muted)', marginBottom: '1.5rem', lineHeight: 1.65, maxWidth: 820 }}
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.15 }}
      >
        {categoryIntro}
      </motion.p>
      <div className="product-grid">
        {list.map((p) => (
          <ProductCard key={p.id} product={p} categoryName={category.name} />
        ))}
      </div>

      {categoryFaqs.length > 0 && (
        <section style={{ marginTop: '2.5rem', maxWidth: 820 }}>
          <h2 style={{ fontFamily: 'var(--font-head)', fontSize: '1.35rem', marginBottom: '1rem' }}>
            {category.name} FAQ
          </h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {categoryFaqs.map((faq) => (
              <details key={faq.q} style={{ padding: '0.75rem', background: 'var(--surface)', borderRadius: 'var(--radius-sm)', border: '1px solid var(--border)' }}>
                <summary style={{ fontWeight: 600, cursor: 'pointer' }}>{faq.q}</summary>
                <p style={{ marginTop: '0.5rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>{faq.a}</p>
              </details>
            ))}
          </div>
        </section>
      )}
    </motion.section>
  );
}
