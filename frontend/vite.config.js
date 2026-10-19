import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';
import { resolve } from 'path';

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '');
  const base = env.VITE_BASE || '/';
  const apiTarget = env.VITE_API_URL ? env.VITE_API_URL.replace(/\/api\/?$/, '') : 'http://localhost:8000';

  return {
    base,
    plugins: [react()],
    server: {
      port: 5173,
      proxy: {
        '/api': {
          target: apiTarget,
          changeOrigin: true,
          secure: false,
        },
      },
    },
    resolve: {
      alias: {
        'framer-motion': resolve(__dirname, 'node_modules/framer-motion/dist/framer-motion.js'),
      },
    },
    build: {
      // Keep SEO front controller (index.php) when rebuilding assets.
      emptyOutDir: false,
      // Stable filenames for cPanel (index.php references these).
      rollupOptions: {
        output: {
          entryFileNames: 'assets/shop.js',
          chunkFileNames: 'assets/[name].js',
          assetFileNames: (info) =>
            info.name && info.name.endsWith('.css') ? 'assets/shop.css' : 'assets/[name]-[hash][extname]',
        },
      },
      cssCodeSplit: false,
      commonjsOptions: {
        include: [/node_modules/],
        transformMixedEsModules: true,
      },
    },
    optimizeDeps: {
      include: ['react', 'react-dom', '@ckeditor/ckeditor5-react', '@ckeditor/ckeditor5-build-classic'],
    },
  };
});
