import React, { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { adminHosting } from '../api';

const DEFAULT_PERIODS = [
  { id: 'monthly', label: 'Monthly', enabled: true },
  { id: 'quarterly', label: 'Quarterly', enabled: true },
  { id: 'annually', label: 'Annually', enabled: true },
];

const DEFAULT_CONFIG = {
  published: true,
  seo: {
    title: 'Cloud Hosting Nepal',
    description: 'Cloud hosting plans in Nepal with SSL, backups, and support.',
  },
  hero: {
    title: 'Cloud Hosting',
    subtitle: '',
    cta: 'See plans',
  },
  default_period: 'monthly',
  periods: DEFAULT_PERIODS,
  plans: [],
  faqs: [],
};

function makeKey(prefix = 'item') {
  return `${prefix}-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}

function slugifyPeriodId(value) {
  return String(value || '')
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
}

function normalizePeriod(period = {}, fallback) {
  return {
    ...period,
    _key: makeKey('period'),
    _existingId: Boolean(period.id),
    id: period.id == null ? String(fallback || '').trim() : String(period.id).trim(),
    label: period.label || '',
    enabled: period.enabled !== false,
  };
}

function normalizePricing(pricing = {}) {
  return {
    ...pricing,
    display_per_mo: pricing.display_per_mo ?? '',
    pay_today: pricing.pay_today ?? '',
    renew_note: pricing.renew_note ?? '',
  };
}

function buildPricingMap(periods, currentPricing = {}) {
  const entries = periods.map((period) => [
    period.id,
    normalizePricing(currentPricing?.[period.id] || {}),
  ]);
  return Object.fromEntries(entries);
}

function normalizePlan(plan = {}, periods, index) {
  return {
    ...plan,
    _key: makeKey('plan'),
    _existingId: Boolean(plan.id),
    enabled: plan.enabled !== false,
    id: plan.id || '',
    name: plan.name || '',
    blurb: plan.blurb || '',
    badge: plan.badge || '',
    cta_label: plan.cta_label || 'Order Now',
    sort: plan.sort ?? index + 1,
    featuresText: Array.isArray(plan.features) ? plan.features.join('\n') : '',
    pricing: buildPricingMap(periods, plan.pricing || {}),
  };
}

function normalizeFaq(faq = {}) {
  return {
    ...faq,
    _key: makeKey('faq'),
    q: faq.q || '',
    a: faq.a || '',
  };
}

function normalizeConfig(rawConfig = {}) {
  const merged = {
    ...DEFAULT_CONFIG,
    ...rawConfig,
    seo: {
      ...DEFAULT_CONFIG.seo,
      ...(rawConfig.seo || {}),
    },
    hero: {
      ...DEFAULT_CONFIG.hero,
      ...(rawConfig.hero || {}),
    },
  };

  const basePeriods = Array.isArray(merged.periods) && merged.periods.length
    ? merged.periods
    : DEFAULT_PERIODS;
  const periods = basePeriods.map((period, index) => normalizePeriod(period, DEFAULT_PERIODS[index]?.id || `period-${index + 1}`));
  const defaultPeriod = periods.find((period) => period.id === merged.default_period)?.id
    || periods.find((period) => period.enabled)?.id
    || periods[0]?.id
    || '';

  return {
    published: merged.published !== false,
    seo: {
      title: merged.seo?.title || '',
      description: merged.seo?.description || '',
    },
    hero: {
      title: merged.hero?.title || '',
      subtitle: merged.hero?.subtitle || '',
      cta: merged.hero?.cta || '',
    },
    default_period: defaultPeriod,
    periods,
    plans: Array.isArray(merged.plans)
      ? merged.plans.map((plan, index) => normalizePlan(plan, periods, index))
      : [],
    faqs: Array.isArray(merged.faqs) ? merged.faqs.map(normalizeFaq) : [],
  };
}

function serializeConfig(config) {
  return {
    published: config.published !== false,
    seo: {
      title: config.seo.title.trim(),
      description: config.seo.description.trim(),
    },
    hero: {
      title: config.hero.title.trim(),
      subtitle: config.hero.subtitle.trim(),
      cta: config.hero.cta.trim(),
    },
    default_period: config.default_period,
    periods: config.periods
      .map(({ _key, _existingId, ...period }) => ({
        ...period,
        id: String(_existingId ? period.id : (period.id || slugifyPeriodId(period.label))).trim(),
        label: String(period.label || '').trim(),
        enabled: period.enabled !== false,
      }))
      .filter((period) => period.id),
    plans: config.plans
      .map(({ _key, _existingId, featuresText, pricing, ...plan }) => ({
        ...plan,
        id: String(plan.id || '').trim(),
        name: String(plan.name || '').trim(),
        blurb: String(plan.blurb || '').trim(),
        badge: String(plan.badge || '').trim(),
        cta_label: String(plan.cta_label || '').trim() || 'Order Now',
        sort: Number(plan.sort || 0),
        enabled: plan.enabled !== false,
        features: String(featuresText || '')
          .split('\n')
          .map((item) => item.trim())
          .filter(Boolean),
        pricing: Object.fromEntries(
          Object.entries(pricing || {}).map(([periodId, value]) => {
            const { display_per_mo, pay_today, renew_note, ...rest } = value || {};
            return [
              periodId,
              {
                ...rest,
                display_per_mo: display_per_mo ?? '',
                pay_today: pay_today ?? '',
                renew_note: String(renew_note || '').trim(),
              },
            ];
          })
        ),
      }))
      .filter((plan) => plan.id || plan.name || plan.features.length),
    faqs: config.faqs
      .map(({ _key, ...faq }) => ({
        ...faq,
        q: String(faq.q || '').trim(),
        a: String(faq.a || '').trim(),
      }))
      .filter((faq) => faq.q || faq.a),
  };
}

function createBlankPlan(periods, index) {
  return normalizePlan(
    {
      enabled: true,
      id: '',
      name: '',
      blurb: '',
      badge: '',
      cta_label: 'Order Now',
      sort: index + 1,
      features: [],
      pricing: {},
    },
    periods,
    index
  );
}

export default function AdminHosting() {
  const [config, setConfig] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadedFromServer, setLoadedFromServer] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    let cancelled = false;

    const fetchConfig = async () => {
      setLoading(true);
      setError('');
      setSuccess('');

      try {
        const response = await adminHosting.get();
        if (cancelled) return;
        setConfig(normalizeConfig(response?.data || {}));
        setLoadedFromServer(true);
      } catch (err) {
        if (cancelled) return;
        setConfig(null);
        setLoadedFromServer(false);
        setError(err.message || 'Failed to load hosting settings.');
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    fetchConfig();

    return () => {
      cancelled = true;
    };
  }, []);

  const hasSyncedProducts = useMemo(
    () => (config?.plans || []).some((plan) => Object.values(plan.pricing || {}).some((pricing) => pricing?.product_id)),
    [config]
  );

  const canSave = loadedFromServer && !loading && !!config && !saving;

  const reloadConfig = async () => {
    setLoading(true);
    setError('');
    setSuccess('');
    try {
      const response = await adminHosting.get();
      setConfig(normalizeConfig(response?.data || {}));
      setLoadedFromServer(true);
    } catch (err) {
      setConfig(null);
      setLoadedFromServer(false);
      setError(err.message || 'Failed to load hosting settings.');
    } finally {
      setLoading(false);
    }
  };

  const updateTopLevel = (field, value) => {
    setConfig((prev) => ({ ...prev, [field]: value }));
  };

  const updateNested = (section, field, value) => {
    setConfig((prev) => ({
      ...prev,
      [section]: {
        ...prev[section],
        [field]: value,
      },
    }));
  };

  const updatePeriod = (periodKey, field, value) => {
    setConfig((prev) => {
      if (!prev) return prev;
      const previousPeriodsByKey = Object.fromEntries(
        prev.periods.map((period) => [period._key, period])
      );
      const periods = prev.periods.map((period) => {
        if (period._key !== periodKey) return period;
        if (field === 'label' && !period._existingId && !String(period.id || '').trim()) {
          return {
            ...period,
            label: value,
            id: slugifyPeriodId(value),
          };
        }
        return {
          ...period,
          [field]: field === 'id' ? slugifyPeriodId(value) : value,
        };
      });

      const normalizedPeriods = periods.map((period) => ({ ...period }));

      const activePeriodIds = normalizedPeriods.map((period) => period.id).filter(Boolean);
      const plans = prev.plans.map((plan) => {
        const nextPricing = {};
        normalizedPeriods.forEach((period) => {
          if (!period.id) return;
          const previousId = previousPeriodsByKey[period._key]?.id;
          nextPricing[period.id] = normalizePricing(
            plan.pricing?.[period.id] || plan.pricing?.[previousId] || {}
          );
        });
        return { ...plan, pricing: nextPricing };
      });

      const nextDefaultPeriod = activePeriodIds.includes(prev.default_period)
        ? prev.default_period
        : normalizedPeriods.find((period) => period.enabled)?.id || activePeriodIds[0] || '';

      return {
        ...prev,
        periods: normalizedPeriods,
        plans,
        default_period: nextDefaultPeriod,
      };
    });
  };

  const updatePlan = (planKey, field, value) => {
    setConfig((prev) => ({
      ...prev,
      plans: prev.plans.map((plan) => (
        plan._key === planKey ? { ...plan, [field]: value } : plan
      )),
    }));
  };

  const updatePlanPricing = (planKey, periodId, field, value) => {
    setConfig((prev) => ({
      ...prev,
      plans: prev.plans.map((plan) => (
        plan._key !== planKey
          ? plan
          : {
              ...plan,
              pricing: {
                ...plan.pricing,
                [periodId]: {
                  ...normalizePricing(plan.pricing?.[periodId] || {}),
                  [field]: value,
                },
              },
            }
      )),
    }));
  };

  const removePlan = (planKey) => {
    setConfig((prev) => ({
      ...prev,
      plans: prev.plans.map((plan) => (
        plan._key === planKey ? { ...plan, enabled: false } : plan
      )),
    }));
  };

  const addPlan = () => {
    setConfig((prev) => ({
      ...prev,
      plans: [...prev.plans, createBlankPlan(prev.periods, prev.plans.length)],
    }));
  };

  const addPeriod = () => {
    setConfig((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        periods: [...prev.periods, normalizePeriod({ id: '', label: '', enabled: true })],
      };
    });
  };

  const updateFaq = (faqKey, field, value) => {
    setConfig((prev) => ({
      ...prev,
      faqs: prev.faqs.map((faq) => (
        faq._key === faqKey ? { ...faq, [field]: value } : faq
      )),
    }));
  };

  const addFaq = () => {
    setConfig((prev) => ({
      ...prev,
      faqs: [...prev.faqs, normalizeFaq({})],
    }));
  };

  const removeFaq = (faqKey) => {
    setConfig((prev) => ({
      ...prev,
      faqs: prev.faqs.filter((faq) => faq._key !== faqKey),
    }));
  };

  const handleSave = async () => {
    if (!config || !loadedFromServer) {
      setError('Reload hosting settings before saving.');
      return;
    }
    setSaving(true);
    setError('');
    setSuccess('');
    try {
      const payload = serializeConfig(config);
      const response = await adminHosting.update(payload);
      setConfig(normalizeConfig(response?.data || payload));
      setSuccess('Products synced to Hosting category');
    } catch (err) {
      setError(err.message || 'Failed to save hosting settings.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <p>Loading hosting settings...</p>;
  }

  return (
    <>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: '1.5rem' }}>
        <div>
          <h1 style={{ fontFamily: 'var(--font-head)', fontSize: '1.5rem', marginBottom: 4 }}>Hosting</h1>
          <p style={{ margin: 0, color: 'var(--text-muted)' }}>Manage the published `/hosting` page and synced checkout products.</p>
        </div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <button type="button" className="btn btn-secondary" onClick={reloadConfig} disabled={loading || saving}>
            Reload
          </button>
          <Link to="/hosting" target="_blank" rel="noopener noreferrer" className="btn btn-secondary">
            View /hosting
          </Link>
          <button type="button" className="btn btn-primary" onClick={handleSave} disabled={!canSave}>
            {saving ? 'Saving...' : 'Save'}
          </button>
        </div>
      </div>

      {error ? <p style={{ color: 'var(--danger)', marginBottom: '1rem' }}>{error}</p> : null}
      {success ? <p style={{ color: 'var(--success)', marginBottom: '1rem' }}>{success}</p> : null}
      {!loadedFromServer ? (
        <div className="card" style={{ padding: '1.25rem', marginBottom: '1rem' }}>
          <p style={{ margin: 0, color: 'var(--text-muted)' }}>
            Save is disabled until the current hosting config loads successfully from the server.
          </p>
        </div>
      ) : null}
      {loadedFromServer && !hasSyncedProducts ? (
        <p style={{ marginBottom: '1rem', color: 'var(--text-muted)' }}>
          Click Save once to create Hosting products for checkout.
        </p>
      ) : null}

      {!config ? null : (
      <div style={{ display: 'grid', gap: '1rem' }}>
        <section className="card" style={{ padding: '1.5rem' }}>
          <h2 style={{ marginTop: 0, marginBottom: '1rem' }}>Publishing and SEO</h2>
          <div className="form-group">
            <label style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <input
                type="checkbox"
                checked={config.published}
                onChange={(e) => updateTopLevel('published', e.target.checked)}
              />
              <span>Published</span>
            </label>
          </div>
          <div style={{ display: 'grid', gap: 12 }}>
            <div className="form-group">
              <label>SEO title</label>
              <input
                type="text"
                value={config.seo.title}
                onChange={(e) => updateNested('seo', 'title', e.target.value)}
                placeholder="Cloud Hosting Nepal"
              />
            </div>
            <div className="form-group">
              <label>SEO description</label>
              <textarea
                value={config.seo.description}
                onChange={(e) => updateNested('seo', 'description', e.target.value)}
                placeholder="Cloud hosting plans in Nepal with SSL, backups, and support."
                style={{ minHeight: 96 }}
              />
            </div>
          </div>
        </section>

        <section className="card" style={{ padding: '1.5rem' }}>
          <h2 style={{ marginTop: 0, marginBottom: '1rem' }}>Hero</h2>
          <div style={{ display: 'grid', gap: 12 }}>
            <div className="form-group">
              <label>Title</label>
              <input
                type="text"
                value={config.hero.title}
                onChange={(e) => updateNested('hero', 'title', e.target.value)}
                placeholder="Cloud Hosting"
              />
            </div>
            <div className="form-group">
              <label>Subtitle</label>
              <textarea
                value={config.hero.subtitle}
                onChange={(e) => updateNested('hero', 'subtitle', e.target.value)}
                placeholder="Short supporting copy for the hosting page."
                style={{ minHeight: 96 }}
              />
            </div>
            <div className="form-group">
              <label>CTA label</label>
              <input
                type="text"
                value={config.hero.cta}
                onChange={(e) => updateNested('hero', 'cta', e.target.value)}
                placeholder="See plans"
              />
            </div>
          </div>
        </section>

        <section className="card" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: '1rem' }}>
            <h2 style={{ margin: 0 }}>Billing periods</h2>
            <button type="button" className="btn btn-secondary" onClick={addPeriod}>
              Add period
            </button>
          </div>
          <div className="form-group" style={{ maxWidth: 280 }}>
            <label>Default period</label>
            <select
              value={config.default_period}
              onChange={(e) => updateTopLevel('default_period', e.target.value)}
            >
              {config.periods.map((period) => (
                <option key={period._key} value={period.id}>
                  {period.label || period.id || 'Untitled period'}
                </option>
              ))}
            </select>
          </div>
          <div style={{ display: 'grid', gap: 12 }}>
            {config.periods.map((period) => (
              <div key={period._key} style={{ display: 'grid', gridTemplateColumns: 'minmax(160px, 1fr) minmax(160px, 1fr) auto', gap: 12, alignItems: 'end' }}>
                <div className="form-group">
                  <label>Period ID</label>
                  <input
                    type="text"
                    value={period.id}
                    readOnly={period._existingId}
                    onChange={(e) => updatePeriod(period._key, 'id', e.target.value)}
                    placeholder="monthly"
                  />
                </div>
                <div className="form-group">
                  <label>Label</label>
                  <input
                    type="text"
                    value={period.label}
                    onChange={(e) => updatePeriod(period._key, 'label', e.target.value)}
                    placeholder="Monthly"
                  />
                </div>
                <label style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
                  <input
                    type="checkbox"
                    checked={period.enabled}
                    onChange={(e) => updatePeriod(period._key, 'enabled', e.target.checked)}
                  />
                  <span>Enabled</span>
                </label>
              </div>
            ))}
          </div>
        </section>

        <section className="card" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: '1rem' }}>
            <h2 style={{ margin: 0 }}>Plans</h2>
            <button type="button" className="btn btn-secondary" onClick={addPlan}>
              Add plan
            </button>
          </div>

          {config.plans.length === 0 ? (
            <p style={{ color: 'var(--text-muted)', margin: 0 }}>No hosting plans yet. Add one, then save to sync products.</p>
          ) : (
            <div style={{ display: 'grid', gap: '1rem' }}>
              {config.plans.map((plan, index) => (
                <div key={plan._key} style={{ border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '1rem', background: 'var(--surface)', opacity: plan.enabled ? 1 : 0.72 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap', marginBottom: '1rem' }}>
                    <div>
                      <strong>Plan {index + 1}</strong>
                      <div style={{ color: 'var(--text-muted)', fontSize: 13 }}>
                        {plan.enabled ? 'Existing IDs stay locked after they have been created.' : 'Disabled plans stay in config so synced hosting products can be deactivated safely.'}
                      </div>
                    </div>
                    {plan.enabled ? (
                      <button type="button" className="btn btn-secondary btn-sm" onClick={() => removePlan(plan._key)}>
                        Disable plan
                      </button>
                    ) : (
                      <button type="button" className="btn btn-secondary btn-sm" onClick={() => updatePlan(plan._key, 'enabled', true)}>
                        Re-enable plan
                      </button>
                    )}
                  </div>

                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 12 }}>
                    <label className="form-group" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                      <input
                        type="checkbox"
                        checked={plan.enabled}
                        onChange={(e) => updatePlan(plan._key, 'enabled', e.target.checked)}
                      />
                      <span>Enabled</span>
                    </label>
                    <div className="form-group">
                      <label>Name</label>
                      <input
                        type="text"
                        value={plan.name}
                        onChange={(e) => updatePlan(plan._key, 'name', e.target.value)}
                        placeholder="Arambh"
                      />
                    </div>
                    <div className="form-group">
                      <label>Plan ID</label>
                      <input
                        type="text"
                        value={plan.id}
                        readOnly={plan._existingId}
                        onChange={(e) => updatePlan(plan._key, 'id', e.target.value)}
                        placeholder="hosting-arambh"
                      />
                    </div>
                    <div className="form-group">
                      <label>Badge</label>
                      <input
                        type="text"
                        value={plan.badge}
                        onChange={(e) => updatePlan(plan._key, 'badge', e.target.value)}
                        placeholder="Most Popular"
                      />
                    </div>
                    <div className="form-group">
                      <label>CTA label</label>
                      <input
                        type="text"
                        value={plan.cta_label}
                        onChange={(e) => updatePlan(plan._key, 'cta_label', e.target.value)}
                        placeholder="Order Now"
                      />
                    </div>
                    <div className="form-group">
                      <label>Sort</label>
                      <input
                        type="number"
                        value={plan.sort}
                        onChange={(e) => updatePlan(plan._key, 'sort', e.target.value)}
                        placeholder="1"
                      />
                    </div>
                  </div>

                  <div style={{ display: 'grid', gap: 12, marginTop: '0.5rem' }}>
                    <div className="form-group">
                      <label>Blurb</label>
                      <textarea
                        value={plan.blurb}
                        onChange={(e) => updatePlan(plan._key, 'blurb', e.target.value)}
                        placeholder="Short summary shown on the card."
                        style={{ minHeight: 96 }}
                      />
                    </div>
                    <div className="form-group">
                      <label>Features (one per line)</label>
                      <textarea
                        value={plan.featuresText}
                        onChange={(e) => updatePlan(plan._key, 'featuresText', e.target.value)}
                        placeholder={'Free SSL\nDaily backups\nManaged support'}
                        style={{ minHeight: 140 }}
                      />
                    </div>
                  </div>

                  <div style={{ marginTop: '1rem' }}>
                    <h3 style={{ marginTop: 0, marginBottom: '0.75rem', fontSize: '1rem' }}>Pricing</h3>
                    <div style={{ display: 'grid', gap: 12 }}>
                      {config.periods.map((period) => {
                        const pricing = plan.pricing?.[period.id] || normalizePricing({});
                        return (
                          <div key={`${plan._key}-${period._key}`} style={{ border: '1px solid var(--border)', borderRadius: 'var(--radius-sm)', padding: '0.875rem', background: 'var(--surface2)' }}>
                            <div style={{ marginBottom: '0.75rem', display: 'flex', justifyContent: 'space-between', gap: 12, flexWrap: 'wrap' }}>
                              <strong>{period.label || period.id || 'Period'}</strong>
                              {(pricing.product_id || pricing.variant_id) ? (
                                <span style={{ color: 'var(--text-muted)', fontSize: 13 }}>
                                  Product {pricing.product_id || '-'} / Variant {pricing.variant_id || '-'}
                                </span>
                              ) : null}
                            </div>
                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: 12 }}>
                              <div className="form-group">
                                <label>Display per month</label>
                                <input
                                  type="number"
                                  value={pricing.display_per_mo}
                                  onChange={(e) => updatePlanPricing(plan._key, period.id, 'display_per_mo', e.target.value)}
                                  placeholder="350"
                                />
                              </div>
                              <div className="form-group">
                                <label>Pay today</label>
                                <input
                                  type="number"
                                  value={pricing.pay_today}
                                  onChange={(e) => updatePlanPricing(plan._key, period.id, 'pay_today', e.target.value)}
                                  placeholder="350"
                                />
                              </div>
                              <div className="form-group" style={{ gridColumn: '1 / -1' }}>
                                <label>Renew note</label>
                                <input
                                  type="text"
                                  value={pricing.renew_note}
                                  onChange={(e) => updatePlanPricing(plan._key, period.id, 'renew_note', e.target.value)}
                                  placeholder="Renews at Rs. 350/mo"
                                />
                              </div>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="card" style={{ padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: '1rem' }}>
            <h2 style={{ margin: 0 }}>FAQ</h2>
            <button type="button" className="btn btn-secondary" onClick={addFaq}>
              Add FAQ
            </button>
          </div>

          {config.faqs.length === 0 ? (
            <p style={{ color: 'var(--text-muted)', margin: 0 }}>No FAQs yet.</p>
          ) : (
            <div style={{ display: 'grid', gap: 12 }}>
              {config.faqs.map((faq, index) => (
                <div key={faq._key} style={{ border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '1rem', background: 'var(--surface)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, marginBottom: '0.75rem', flexWrap: 'wrap' }}>
                    <strong>FAQ {index + 1}</strong>
                    <button type="button" className="btn btn-secondary btn-sm" onClick={() => removeFaq(faq._key)}>
                      Remove FAQ
                    </button>
                  </div>
                  <div className="form-group">
                    <label>Question</label>
                    <input
                      type="text"
                      value={faq.q}
                      onChange={(e) => updateFaq(faq._key, 'q', e.target.value)}
                      placeholder="What is managed hosting?"
                    />
                  </div>
                  <div className="form-group">
                    <label>Answer</label>
                    <textarea
                      value={faq.a}
                      onChange={(e) => updateFaq(faq._key, 'a', e.target.value)}
                      placeholder="Explain the answer shown on the hosting page."
                      style={{ minHeight: 120 }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
      )}
    </>
  );
}
