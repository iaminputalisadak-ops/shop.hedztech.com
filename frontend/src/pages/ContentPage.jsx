import React from 'react';
import { Link } from 'react-router-dom';
import { useSettings } from '../context/SettingsContext';
import SEO from '../components/SEO';
import policyData from '../data/policy-pages.json';

const CONTENT_SLUGS = ['refund-policy', 'privacy-policy', 'terms', 'disclaimer', 'about', 'contact', 'blog'];
const POLICY_SLUGS = Object.keys(policyData);
const RELATED = [
  { label: 'Refund Policy', url: '/refund-policy' },
  { label: 'Privacy Policy', url: '/privacy-policy' },
  { label: 'Terms of Use', url: '/terms' },
  { label: 'Disclaimer', url: '/disclaimer' },
  { label: 'Windows License Keys in Nepal', url: '/category/windows' },
  { label: 'Microsoft Office Keys in Nepal', url: '/category/ms-office' },
  { label: 'Antivirus Keys in Nepal', url: '/category/antivirus' },
  { label: 'Blog & Buying Guides', url: '/blog' },
];

export default function ContentPage({ slug }) {
  const s = useSettings();
  const pageContents = s.page_contents || {};
  const dbPage = pageContents[slug];
  const builtIn = policyData[slug];

  if (!CONTENT_SLUGS.includes(slug)) {
    return (
      <section className="page-section" style={{ padding: '2rem 1.5rem', maxWidth: 800, margin: '0 auto' }}>
        <h1 style={{ fontFamily: 'var(--font-head)', marginBottom: '1rem' }}>Page not found</h1>
        <Link to="/">← Back to home</Link>
      </section>
    );
  }

  const BASE_URL = typeof window !== 'undefined' ? window.location.origin : 'https://shop.hedztech.com';
  const phone = s.contact_phone || '+977 9708962308';
  const email = s.contact_email || 'support@nepaltechguard.com';
  const whatsapp = s.whatsapp_url || 'https://wa.me/9779708962308';

  // Built-in SEO content wins for the four policy pages (never empty);
  // Admin → Pages content is used for other slugs such as About/Contact.
  const dbText = (dbPage?.content || '').replace(/\s+/g, ' ').trim();
  const useDb = dbText.length > 400 && !builtIn;
  const pageTitle = builtIn?.title || dbPage?.title || slug.replace(/-/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
  const metaTitle = builtIn?.metaTitle || pageTitle;
  const pageDescription = builtIn?.metaDescription || dbText.slice(0, 155) || `${pageTitle} at Nepal TechGuard — genuine software license keys in Nepal.`;

  const webPageSchema = {
    '@context': 'https://schema.org',
    '@type': 'WebPage',
    name: `${metaTitle} | Nepal TechGuard`,
    description: pageDescription,
    url: `${BASE_URL}/${slug}`,
    inLanguage: 'en-NP',
    dateModified: '2026-10-21',
    isPartOf: { '@type': 'WebSite', name: 'Nepal TechGuard', url: `${BASE_URL}/` },
    publisher: { '@type': 'Organization', name: 'Nepal TechGuard', url: `${BASE_URL}/` },
  };
  const breadcrumbSchema = {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: [
      { '@type': 'ListItem', position: 1, name: 'Home', item: `${BASE_URL}/` },
      { '@type': 'ListItem', position: 2, name: pageTitle, item: `${BASE_URL}/${slug}` },
    ],
  };
  const faqSchema = builtIn?.faqs?.length ? {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: builtIn.faqs.map((f) => ({
      '@type': 'Question',
      name: f.q,
      acceptedAnswer: { '@type': 'Answer', text: f.a },
    })),
  } : null;

  return (
    <section className="page-section policy-page">
      <SEO
        title={metaTitle}
        description={pageDescription}
        canonicalPath={`/${slug}`}
        keywords={builtIn?.keywords || `${pageTitle}, Nepal TechGuard, software license Nepal, genuine software Nepal`}
        jsonLd={faqSchema ? [webPageSchema, breadcrumbSchema, faqSchema] : [webPageSchema, breadcrumbSchema]}
      />
      <nav className="policy-breadcrumb" aria-label="Breadcrumb">
        <Link to="/">Home</Link> <span aria-hidden="true">/</span> <span>{pageTitle}</span>
      </nav>

      <article className="content-page policy-article">
        <h1>{pageTitle}</h1>
        {builtIn?.lastUpdated && <p className="policy-updated">Last updated: {builtIn.lastUpdated} · Nepal TechGuard, Kathmandu, Nepal</p>}
        {builtIn?.intro && <p className="policy-intro">{builtIn.intro}</p>}

        {useDb || !builtIn ? (
          <div className="content-page-body" style={{ whiteSpace: 'pre-wrap' }}>
            {dbPage?.content || 'Content will appear here. Edit this page in Admin → Pages.'}
          </div>
        ) : (
          <>
            {builtIn.sections.map((sec) => (
              <section key={sec.heading}>
                <h2>{sec.heading}</h2>
                {(sec.body || []).map((p, i) => <p key={i}>{p}</p>)}
                {sec.list && (
                  <ul>
                    {sec.list.map((item, i) => <li key={i}>{item}</li>)}
                  </ul>
                )}
              </section>
            ))}

            {builtIn.faqs?.length > 0 && (
              <section>
                <h2>Frequently asked questions</h2>
                {builtIn.faqs.map((f) => (
                  <div key={f.q} className="policy-faq">
                    <h3>{f.q}</h3>
                    <p>{f.a}</p>
                  </div>
                ))}
              </section>
            )}
          </>
        )}

        <div className="policy-contact">
          <h2>Questions about this page?</h2>
          <p>
            Contact Nepal TechGuard — call or WhatsApp{' '}
            <a href={whatsapp} target="_blank" rel="noopener noreferrer">{phone}</a>, or email{' '}
            <a href={`mailto:${email}`}>{email}</a>. We reply with activation and order help across Nepal.
          </p>
        </div>

        <nav className="policy-related" aria-label="Related pages">
          <h2>Related pages</h2>
          <ul>
            {RELATED.filter((r) => r.url !== `/${slug}`).map((r) => (
              <li key={r.url}><Link to={r.url}>{r.label}</Link></li>
            ))}
          </ul>
        </nav>
      </article>
    </section>
  );
}

export { POLICY_SLUGS };
