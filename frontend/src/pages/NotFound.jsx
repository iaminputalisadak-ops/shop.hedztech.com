import React from 'react';
import { Link } from 'react-router-dom';
import SEO from '../components/SEO';

export default function NotFound() {
  return (
    <div className="page-section" style={{ padding: '3rem 1.5rem', maxWidth: 720, margin: '0 auto', textAlign: 'center' }}>
      <SEO
        title="Page Not Found"
        description="The page you requested was not found on Nepal TechGuard. Browse software license categories or return home."
        canonicalPath="/404"
        noindex
      />
      <h1 style={{ fontFamily: 'var(--font-head)', fontSize: '2rem', marginBottom: '0.75rem' }}>Page not found</h1>
      <p style={{ color: 'var(--text-muted)', marginBottom: '1.5rem', lineHeight: 1.6 }}>
        This URL does not match a product, category, or content page. Use the links below to continue shopping for genuine software license keys in Nepal.
      </p>
      <div style={{ display: 'flex', gap: '0.75rem', justifyContent: 'center', flexWrap: 'wrap' }}>
        <Link to="/" className="btn btn-buy-now">Go to homepage</Link>
        <Link to="/category/windows" className="btn btn-secondary">Windows keys</Link>
        <Link to="/faq" className="btn btn-secondary">FAQ</Link>
      </div>
    </div>
  );
}
