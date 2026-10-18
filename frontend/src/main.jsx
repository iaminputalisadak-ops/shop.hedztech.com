import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { HelmetProvider } from 'react-helmet-async';
import App from './App';
import { CartProvider } from './context/CartContext';
import { SettingsProvider } from './context/SettingsContext';
import './index.css';

const mount = document.getElementById('root') || document.getElementById('app');
if (!mount) {
  throw new Error('Shop mount element #root (or #app) not found');
}
const seo = document.getElementById('seo');
if (seo) seo.hidden = true;

ReactDOM.createRoot(mount).render(
  <React.StrictMode>
    <HelmetProvider>
      <BrowserRouter basename={(import.meta.env.BASE_URL || '/').replace(/\/$/, '') || '/'} future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
        <CartProvider>
          <SettingsProvider>
            <App />
          </SettingsProvider>
        </CartProvider>
      </BrowserRouter>
    </HelmetProvider>
  </React.StrictMode>
);
