import React, { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { hosting } from '../api';
import SEO from '../components/SEO';
import { useCart } from '../context/CartContext';
import { useSettings } from '../context/SettingsContext';
import { hostingWhatsAppUrl } from '../utils/whatsapp';
import Section3DBg from '../components/Section3DBg';
import Card3D from '../components/Card3D';
import '../styles/hosting.css';

const CheckIcon = () => (
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" aria-hidden="true">
    <path d="M20 6 9 17l-5-5" />
  </svg>
);

function formatCurrency(value) {
  const amount = Number(value || 0);
  return amount.toLocaleString('en-NP');
}

const containerVariants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { staggerChildren: 0.1 } }
};

const itemVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5 } }
};

function toFaqJsonLd(faqs) {
  if (!Array.isArray(faqs) || faqs.length === 0) return null;
  return {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: faqs
      .filter((faq) => faq?.q && faq?.a)
      .map((faq) => ({
        '@type': 'Question',
        name: faq.q,
        acceptedAnswer: {
          '@type': 'Answer',
          text: faq.a,
        },
      })),
  };
}

export default function Hosting() {
  const navigate = useNavigate();
  const { addItem } = useCart();
  const settings = useSettings();
  const [config, setConfig] = useState(null);
  const [period, setPeriod] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  useEffect(() => {
    let cancelled = false;

    hosting.get()
      .then((response) => {
        if (cancelled) return;
        const nextConfig = response?.data || {};
        setConfig(nextConfig);

        const enabledPeriods = Array.isArray(nextConfig?.periods)
          ? nextConfig.periods.filter((item) => item?.enabled)
          : [];
        const defaultPeriod = nextConfig?.default_period;
        const initialPeriod = enabledPeriods.find((item) => item.id === defaultPeriod)?.id
          || enabledPeriods[0]?.id
          || '';
        setPeriod(initialPeriod);
      })
      .catch(() => {
        if (!cancelled) {
          setError('We could not load hosting plans right now. Please try again in a moment.');
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, []);

  const enabledPeriods = useMemo(
    () => (Array.isArray(config?.periods) ? config.periods.filter((item) => item?.enabled) : []),
    [config]
  );

  const activePeriod = enabledPeriods.find((item) => item.id === period) || enabledPeriods[0] || null;

  const plans = useMemo(
    () => (Array.isArray(config?.plans) ? [...config.plans]
      .filter((plan) => plan?.enabled)
      .sort((a, b) => Number(a?.sort || 0) - Number(b?.sort || 0)) : []),
    [config]
  );

  const pageUrl = typeof window !== 'undefined'
    ? `${window.location.origin}/hosting`
    : 'https://shop.hedztech.com/hosting';

  const seoTitle = config?.seo?.title || 'Cloud Hosting Nepal';
  const seoDescription = config?.seo?.description || 'Cloud hosting plans in Nepal with SSL, backups, and support.';
  const faqJsonLd = toFaqJsonLd(config?.faqs || []);

  const scrollToPlans = () => {
    const node = document.getElementById('hosting-plans');
    if (node) node.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  const handleOrderNow = (plan, pricing) => {
    if (!pricing?.product_id) {
      setNotice('Plans not synced yet - open Admin -> Hosting and Save once.');
      return;
    }

    setNotice('');
    addItem({
      productId: Number(pricing.product_id),
      variantId: pricing.variant_id != null ? Number(pricing.variant_id) : null,
      productName: plan?.name || 'Hosting Plan',
      variantName: activePeriod?.label || null,
      imageUrl: null,
      unitPrice: Number(pricing?.pay_today || 0),
      quantity: 1,
    });
    navigate('/checkout');
  };

  if (loading) {
    return (
      <div className="hosting-page">
        <SEO title="Cloud Hosting Nepal" description={seoDescription} canonicalPath="/hosting" />
        <div className="hosting-loading">Loading hosting plans...</div>
      </div>
    );
  }

  if (error || !config) {
    return (
      <div className="hosting-page">
        <SEO title="Cloud Hosting Nepal" description={seoDescription} canonicalPath="/hosting" />
        <section className="hosting-unavailable">
          <div className="hosting-shell">
            <p className="hosting-eyebrow">Hosting</p>
            <h1>Hosting plans are unavailable right now</h1>
            <p>{error || 'Please try again shortly.'}</p>
            <Link to="/" className="btn btn-primary">Back to home</Link>
          </div>
        </section>
      </div>
    );
  }

  return (
    <motion.div initial="hidden" animate="visible" variants={containerVariants} className="hosting-page">
      <SEO
        title={seoTitle}
        description={seoDescription}
        canonicalPath="/hosting"
        jsonLd={faqJsonLd ? [faqJsonLd] : undefined}
      />

      <Section3DBg className="hosting-hero">
        <div className="hosting-shell hosting-hero-content">
          <motion.div variants={itemVariants} className="hosting-hero-eyebrow">
            Cloud Infrastructure
          </motion.div>
          <motion.h1 variants={itemVariants}>{config?.hero?.title || 'Cloud Hosting'}</motion.h1>
          {config?.hero?.subtitle ? <motion.p variants={itemVariants} className="hosting-hero-subtitle">{config.hero.subtitle}</motion.p> : null}
          <motion.div variants={itemVariants} className="hosting-hero-actions">
            <button type="button" className="btn btn-primary" onClick={scrollToPlans}>
              {config?.hero?.cta || 'See plans'}
            </button>
            <a
              className="btn btn-secondary"
              href={hostingWhatsAppUrl(
                {
                  planName: 'a hosting plan',
                  periodLabel: activePeriod?.label || 'Hosting',
                  payToday: 0,
                  pageUrl,
                },
                settings.whatsapp_url
              )}
              target="_blank"
              rel="noopener noreferrer"
            >
              Chat on WhatsApp
            </a>
          </motion.div>
        </div>
      </Section3DBg>

      <section id="hosting-plans" className="hosting-pricing">
        <div className="hosting-shell">
          <motion.div variants={itemVariants} className="hosting-pricing-head">
            <h2>Select your plan</h2>
            <p>Choose the right infrastructure for your business</p>
          </motion.div>

          {published && enabledPeriods.length > 0 ? (
            <motion.div variants={itemVariants} className="hosting-period-toggle" role="tablist" aria-label="Billing period">
              {enabledPeriods.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  className={`hosting-period-btn ${activePeriod?.id === item.id ? 'is-active' : ''}`}
                  onClick={() => setPeriod(item.id)}
                >
                  {item.label}
                </button>
              ))}
            </motion.div>
          ) : null}

          {!published ? (
            <div className="hosting-unpublished-card">
              <h2>Hosting plans are coming soon</h2>
              <p>
                We are updating the published plans right now. You can still contact us on WhatsApp if you want help
                choosing the right hosting setup for your site.
              </p>
            </div>
          ) : plans.length === 0 || !activePeriod ? (
            <div className="hosting-unpublished-card">
              <h2>No plans are available yet</h2>
              <p>Please check back soon or message us on WhatsApp for a custom hosting recommendation.</p>
            </div>
          ) : (
            <>
              {notice ? <div className="hosting-notice" role="status">{notice}</div> : null}
              <motion.div variants={containerVariants} className="hosting-plan-grid">
                {plans.map((plan) => {
                  const pricing = plan?.pricing?.[activePeriod?.id || ''];
                  if (!pricing) return null;

                  const isPopular = Boolean(plan.badge);
                  const payToday = Number(pricing.pay_today || 0);
                  const displayPerMonth = Number(pricing.display_per_mo || 0);

                  return (
                    <motion.div key={plan.id} variants={itemVariants}>
                      <Card3D className={`hosting-plan-card ${isPopular ? 'is-popular' : ''}`}>
                        {plan.badge ? <span className="hosting-plan-badge">{plan.badge}</span> : null}
                        <div className="hosting-plan-top">
                          <h3>{plan.name}</h3>
                          <p>{plan.blurb}</p>
                        </div>

                        <div className="hosting-plan-price">
                          <div className="hosting-plan-price-main">
                            <span className="hosting-plan-currency">Rs.</span>
                            <span className="hosting-plan-value">{formatCurrency(displayPerMonth)}</span>
                            <span className="hosting-plan-period">/mo</span>
                          </div>
                          {activePeriod?.id !== 'monthly' ? <p className="hosting-plan-pay-today">Pay Rs. {formatCurrency(payToday)} today</p> : null}
                          {pricing?.renew_note ? <p className="hosting-plan-renew">{pricing.renew_note}</p> : null}
                        </div>

                        <ul className="hosting-plan-features">
                          {(plan.features || []).map((feature) => (
                            <li key={feature}>
                              <span className="hosting-plan-check"><CheckIcon /></span>
                              <span>{feature}</span>
                            </li>
                          ))}
                        </ul>

                        <div className="hosting-plan-actions">
                          <button type="button" className="btn hosting-order-btn" onClick={() => handleOrderNow(plan, pricing)}>
                            {plan.cta_label || 'Order Now'}
                          </button>
                          <a
                            className="btn hosting-whatsapp-btn"
                            href={hostingWhatsAppUrl(
                              {
                                planName: plan.name,
                                periodLabel: activePeriod?.label || 'Hosting',
                                payToday,
                                pageUrl,
                              },
                              settings.whatsapp_url
                            )}
                            target="_blank"
                            rel="noopener noreferrer"
                          >
                            WhatsApp
                          </a>
                        </div>
                      </Card3D>
                    </motion.div>
                  );
                })}
              </motion.div>
            </>
          )}
        </div>
      </section>

      {(config?.faqs || []).length > 0 ? (
        <section className="hosting-faq">
          <div className="hosting-shell">
            <div className="hosting-faq-head">
              <h2>Frequently Asked Questions</h2>
            </div>
            <div className="hosting-faq-list">
              {config.faqs.map((faq, index) => (
                <details key={`${faq.q}-${index}`} className="hosting-faq-item">
                  <summary>{faq.q}</summary>
                  <p>{faq.a}</p>
                </details>
              ))}
            </div>
          </div>
        </section>
      ) : null}
    </motion.div>
  );
}
