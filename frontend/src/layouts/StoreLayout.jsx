import React, { useState, useEffect, useRef } from 'react';
import { Outlet, Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import { useSettings } from '../context/SettingsContext';

// Icons as small SVGs
const SearchIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>
);
const PhoneIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
);
const MenuIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
);
const UserIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
);
const CartIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/></svg>
);
const KeyIcon = () => (
  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><path d="m21 2-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.778 7.778 5.5 5.5 0 0 1 7.777-7.777zm0 0L15.5 7.5m2.5 5 3 3L22 12l-1.5-1.5"/></svg>
);

// Footer icons
const LocationIcon = () => <svg className="footer-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>;
const EnvelopeIcon = () => <svg className="footer-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>;
const FacebookIcon = () => <svg className="footer-icon" viewBox="0 0 24 24" fill="currentColor"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>;
const InstagramIcon = () => <svg className="footer-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="2" y="2" width="20" height="20" rx="5" ry="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/></svg>;
const PinterestIcon = () => <svg className="footer-icon" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0C5.373 0 0 5.373 0 12c0 5.084 3.163 9.426 7.627 11.174-.105-.949-.2-2.405.042-3.441.218-.937 1.407-5.965 1.407-5.965s-.359-.719-.359-1.782c0-1.668.967-2.914 2.171-2.914 1.023 0 1.518.769 1.518 1.69 0 1.029-.655 2.568-.994 3.995-.283 1.194.599 2.169 1.777 2.169 2.133 0 3.772-2.249 3.772-5.495 0-2.873-2.064-4.882-5.012-4.882-3.414 0-5.418 2.561-5.418 5.207 0 1.031.397 2.138.893 2.738.098.119.112.224.083.345l-.333 1.36c-.053.22-.174.267-.402.161-1.499-.698-2.436-2.889-2.436-4.649 0-3.785 2.75-7.262 7.929-7.262 4.163 0 7.398 2.967 7.398 6.931 0 4.136-2.607 7.464-6.227 7.464-1.216 0-2.359-.632-2.75-1.378l-.748 2.853c-.271 1.043-1.002 2.35-1.492 3.146C9.57 23.812 10.763 24 12 24c6.627 0 12-5.373 12-12 0-6.628-5.373-12-12-12z"/></svg>;
const YoutubeIcon = () => <svg className="footer-icon" viewBox="0 0 24 24" fill="currentColor"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/></svg>;
const ChevronUpIcon = () => <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="18 15 12 9 6 15"/></svg>;
const LinkIcon = () => <svg className="footer-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>;
const WhatsAppIcon = () => (
  <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
    <path d="M.057 24l1.687-6.163c-1.041-1.804-1.588-3.849-1.587-5.946.003-6.556 5.338-11.891 11.893-11.891 3.181.001 6.167 1.24 8.413 3.488s3.481 5.232 3.48 8.414c-.003 6.557-5.338 11.892-11.893 11.892-1.99-.001-3.951-.5-5.688-1.448l-6.305 1.654zm6.665-5.37c1.676.995 3.276 1.591 5.392 1.592 5.448 0 9.886-4.434 9.889-9.885.002-5.462-4.415-9.89-9.881-9.892-5.452 0-9.887 4.434-9.889 9.884-.001 2.225.651 3.891 1.746 5.634l-.999 3.648 3.742-.981zm5.622-7.065c-.124-.207-.387-.314-.649-.314-.337 0-.624.167-.804.418-.237.332-.902 1.128-1.116 1.365-.29.29-.586.31-.866.105-.28-.166-1.177-.434-2.248-1.385-.83-.739-1.388-1.651-1.552-1.932-.165-.281-.018-.433.123-.574.124-.123.289-.329.433-.494.145-.166.194-.29.29-.495s.049-.37-.024-.516c-.073-.146-.34-.866-.927-1.493-.322-.303-.648-.405-1.002-.405s-.927.195-1.116.541l-.831 1.247c-.28.418-.902 1.066-.902 2.487s.927 2.487 1.055 2.652c.128.165 1.829 2.799 4.441 3.927.62.264 1.105.421 1.481.539.621.196 1.187.168 1.636.102.5-.074 1.539-.629 1.758-1.236.219-.608.219-1.127.154-1.235-.074-.106-.268-.168-.559-.291-.29-.124-1.706-.845-1.972-.939-.266-.095-.46-.143-.65.142-.19.285-.731.939-.899 1.129-.167.19-.33.215-.61.074-.28-.127-.1.006 0 0z" />
  </svg>
);

const QUICK_LINKS = [
  { label: 'Office 2024', slug: 'ms-office' },
  { label: 'Office 365', slug: 'ms-office' },
  { label: 'Windows 11 Pro', slug: 'windows' },
  { label: 'Windows 10 Pro', slug: 'windows' },
  { label: 'Visio 2024', slug: 'ms-office' },
  { label: 'Project 2024', slug: 'ms-office' },
  { label: 'Office 2021', slug: 'ms-office' },
];

const CATEGORY_LINKS = [
  { label: 'Windows', slug: 'windows' },
  { label: 'MS Office', slug: 'ms-office' },
  { label: 'Design & Editing Tools', slug: 'design-editing' },
  { label: 'All Antivirus', slug: 'antivirus' },
];

export default function StoreLayout() {
  const { totalItems } = useCart();
  const s = useSettings();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [searchQuery, setSearchQuery] = useState(searchParams.get('search') || '');
  const [navOpen, setNavOpen] = useState(false);
  const [quickLinksOpen, setQuickLinksOpen] = useState(false);
  const [categoriesOpen, setCategoriesOpen] = useState(false);

  const handleQuickLinkSelect = (slug) => {
    navigate('/category/' + slug);
    setQuickLinksOpen(false);
  };
  const quickLinksRef = useRef(null);
  useEffect(() => {
    const close = (e) => {
      if (quickLinksOpen && quickLinksRef.current && !quickLinksRef.current.contains(e.target)) {
        setQuickLinksOpen(false);
      }
    };
    document.addEventListener('click', close);
    return () => document.removeEventListener('click', close);
  }, [quickLinksOpen]);

  const categoriesRef = useRef(null);
  useEffect(() => {
    const close = (e) => {
      if (categoriesOpen && categoriesRef.current && !categoriesRef.current.contains(e.target)) {
        setCategoriesOpen(false);
      }
    };
    const onEsc = (e) => {
      if (e.key === 'Escape') setCategoriesOpen(false);
    };
    document.addEventListener('click', close);
    document.addEventListener('keydown', onEsc);
    return () => {
      document.removeEventListener('click', close);
      document.removeEventListener('keydown', onEsc);
    };
  }, [categoriesOpen]);

  useEffect(() => {
    setSearchQuery(searchParams.get('search') || '');
  }, [searchParams]);

  const handleSearch = (e) => {
    e.preventDefault();
    const q = searchQuery.trim();
    if (q) navigate('/?search=' + encodeURIComponent(q));
  };

  return (
    <div className="store-layout">
      {/* Top bar - white */}
      <header className="store-header">
        <div className="header-top">
          <div className="header-container header-top-inner">
            <Link to="/" className="header-logo" onClick={() => setNavOpen(false)}>
              <span className="header-logo-icon"><KeyIcon /></span>
              <span className="header-logo-text">
                <span className="header-logo-line">HEDZ</span>
                <span className="header-logo-accent">TECH</span>
                <span className="header-logo-line">SHOP</span>
              </span>
            </Link>
            <form className="header-search" onSubmit={handleSearch}>
              <input
                type="search"
                placeholder="Search products..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="header-search-input"
              />
              <button type="submit" className="header-search-btn" aria-label="Search">
                <SearchIcon />
              </button>
            </form>
            <div className="header-contact header-contact-desktop">
              <span className="header-contact-icon"><PhoneIcon /></span>
              <span>Need help? Call or WhatsApp</span>
              <a href={`tel:${(s.contact_phone || '+977 9708962308').replace(/\s/g, '')}`} className="header-contact-phone">{s.contact_phone || '+977 9708962308'}</a>
              <a
                href={s.whatsapp_url || 'https://wa.me/9779708962308'}
                target="_blank"
                rel="noopener noreferrer"
                aria-label="Chat on WhatsApp"
                title="Chat on WhatsApp"
                style={{ color: '#25D366', display: 'inline-flex', alignItems: 'center', marginLeft: 8 }}
              >
                <WhatsAppIcon />
              </a>
            </div>
            <Link to="/category/windows" className="header-top-offers header-top-offers-desktop">
              <MenuIcon />
              <span>TOP OFFERS!</span>
            </Link>
            <a href={`tel:${(s.contact_phone || '+977 9708962308').replace(/\s/g, '')}`} className="header-contact-mobile" aria-label="Call">
              <span className="header-contact-mobile-icon"><PhoneIcon /></span>
              <span className="header-contact-mobile-number">{s.contact_phone || '+977 9708962308'}</span>
            </a>
          </div>
        </div>

        {/* Main nav - dark blue */}
        <div className="header-nav">
          <div className="header-container">
            <button
              type="button"
              className="header-mobile-menu-btn"
              onClick={() => { setNavOpen((o) => !o); setQuickLinksOpen(false); setCategoriesOpen(false); }}
              aria-label="Toggle menu"
              aria-expanded={navOpen}
            >
              <MenuIcon />
              <span>Menu</span>
            </button>
            <div className="header-nav-categories-wrap header-nav-categories-desktop" ref={categoriesRef}>
              <button
                type="button"
                className="header-nav-categories"
                onClick={(e) => { e.stopPropagation(); setCategoriesOpen((o) => !o); setQuickLinksOpen(false); setNavOpen(false); }}
                aria-expanded={categoriesOpen}
                aria-haspopup="menu"
              >
                <MenuIcon />
                <span>Products Categories</span>
              </button>
              {categoriesOpen && (
                <div className="header-categories-dropdown" role="menu">
                  {CATEGORY_LINKS.map((c) => (
                    <Link
                      key={c.slug}
                      to={`/category/${c.slug}`}
                      role="menuitem"
                      onClick={() => setCategoriesOpen(false)}
                    >
                      {c.label}
                    </Link>
                  ))}
                </div>
              )}
            </div>
            <nav className={`header-nav-links ${navOpen ? 'mobile-open' : ''}`}>
              <Link to="/category/windows">Windows</Link>
              <span className="header-nav-divider" />
              <Link to="/category/ms-office">MS Office</Link>
              <span className="header-nav-divider" />
              <Link to="/category/design-editing">Design & Editing Tools</Link>
              <span className="header-nav-divider" />
              <Link to="/category/antivirus">All Antivirus</Link>
              <span className="header-nav-divider" />
              <Link to="/blog">Blogs</Link>
              <span className="header-nav-divider" />
              <Link to="/hosting">Hosting</Link>
              <span className="header-nav-divider" />
              <a href="/#contact">Contact</a>
            </nav>
            <div className="header-nav-right">
              <Link to="/admin" className="header-icon-btn" title="Account / Admin">
                <UserIcon />
              </Link>
              <Link to="/cart" className="header-icon-btn header-cart-btn">
                <CartIcon />
                {totalItems > 0 && <span className="header-cart-badge">{totalItems}</span>}
              </Link>
            </div>
          </div>
        </div>

        {/* Quick links bar - white (desktop: inline, mobile: dropdown) */}
        <div className="header-quicklinks">
          <div className="header-container">
            <span className="header-quicklinks-label">Go Quickly To:</span>
            <div className="header-quicklinks-list header-quicklinks-desktop">
              {QUICK_LINKS.map((link, i) => (
                <React.Fragment key={link.label + link.slug}>
                  {i > 0 && <span className="header-quicklinks-divider" />}
                  <Link to={`/category/${link.slug}`}>{link.label}</Link>
                </React.Fragment>
              ))}
            </div>
            <div className="header-quicklinks-mobile-wrap" ref={quickLinksRef}>
              <button
                type="button"
                className="header-quicklinks-dropdown-btn"
                onClick={() => setQuickLinksOpen((o) => !o)}
                aria-expanded={quickLinksOpen}
                aria-haspopup="listbox"
              >
                Quick links
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" style={{ transform: quickLinksOpen ? 'rotate(180deg)' : 'none', transition: 'transform 0.2s' }}>
                  <polyline points="6 9 12 15 18 9" />
                </svg>
              </button>
              {quickLinksOpen && (
                <div className="header-quicklinks-dropdown" role="listbox">
                  {QUICK_LINKS.map((link) => (
                    <button key={link.label + link.slug} type="button" role="option" onClick={() => handleQuickLinkSelect(link.slug)}>
                      {link.label}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      <main className="store-main">
        <Outlet />
      </main>

      <footer className="store-footer">
        <div className="footer-top">
          <div className="footer-container">
            <div className="footer-col">
              <h4 className="footer-heading">Contact Info</h4>
              <div className="footer-contact-item">
                <LocationIcon />
                <span>              {s.contact_address || 'HEDZTech Shop, Kathmandu, Nepal'}
</span>
              </div>
              <div className="footer-contact-item">
                <PhoneIcon />
                <a href={`tel:${(s.contact_phone || '').replace(/\s/g, '')}`}>{s.contact_phone || '+977 9708962308'}</a>
              </div>
              <div className="footer-contact-item">
                <EnvelopeIcon />
                <a href={`mailto:${s.contact_email || 'support@hedztech.com'}`}>{s.contact_email || 'support@hedztech.com'}</a>
              </div>
            </div>
            <div className="footer-col">
              <h4 className="footer-heading">Policy</h4>
              {(s.policy_links || []).map((link, i) => (
                link.url ? (
                  link.url.startsWith('http') ? (
                    <a key={i} href={link.url} target="_blank" rel="noopener noreferrer">{link.label || 'Link'}</a>
                  ) : (
                    <Link key={i} to={link.url}>{link.label || 'Link'}</Link>
                  )
                ) : null
              ))}
            </div>
            <div className="footer-col">
              <h4 className="footer-heading">Info</h4>
              {(s.info_links || []).map((link, i) => (
                link.url ? (
                  link.url.startsWith('http') ? (
                    <a key={i} href={link.url} target="_blank" rel="noopener noreferrer">{link.label || 'Link'}</a>
                  ) : (
                    <Link key={i} to={link.url}>{link.label || 'Link'}</Link>
                  )
                ) : null
              ))}
              <Link to="/hosting">Hosting</Link>
            </div>
            <div className="footer-col footer-col-social">
              {(s.social_links || []).map((link, i) => {
                const Icon = { facebook: FacebookIcon, instagram: InstagramIcon, pinterest: PinterestIcon, youtube: YoutubeIcon }[link.platform];
                return (
                  <a key={i} href={link.url || '#'} target="_blank" rel="noopener noreferrer" className="footer-social-item">
                    {Icon ? <Icon /> : <LinkIcon />}
                    <span>{link.label || link.platform || 'Link'}</span>
                  </a>
                );
              })}
            </div>
          </div>
        </div>
        <div className="footer-bottom">
          <div className="footer-container">
            <p className="footer-copyright">
              © {new Date().getFullYear()} <span className="footer-brand">{s.company_name || 'HEDZTech Shop'}</span>
              {s.copyright_slogan ? ` – ${s.copyright_slogan}` : ' – Trusted Source for Genuine Keys'}
              {s.copyright_tagline ? ` | ${s.copyright_tagline} ` : ' | Designed & Secured by '}
              <span className="footer-credit">{s.company_name || 'HEDZTech Shop'}</span>
            </p>
            <button type="button" className="footer-scroll-top" onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })} aria-label="Scroll to top">
              <ChevronUpIcon />
            </button>
          </div>
        </div>
      </footer>

      {s.whatsapp_url && (
        <a
          className="whatsapp-float"
          href={s.whatsapp_url}
          target="_blank"
          rel="noopener noreferrer"
          aria-label="Chat on WhatsApp"
        >
          <WhatsAppIcon />
          <span className="whatsapp-float-label">Chat on WhatsApp</span>
        </a>
      )}
    </div>
  );
}
