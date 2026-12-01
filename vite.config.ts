import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { readFileSync } from 'node:fs';
import type { Plugin } from 'vite';

/** Emits sw.js with the list of built files, so the installed app works offline from the first visit. */
const offline = (): Plugin => ({
  name: 'sustainhub-offline',
  apply: 'build',
  generateBundle(_o, bundle) {
    const files = Object.keys(bundle).filter((f) => /\.(js|css|woff2?|png|svg|webmanifest|html)$/.test(f) && f !== 'sw.js' && f !== 'index.html');
    const extra = ['manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png'];
    const version = Date.now().toString(36);
    const code = readFileSync('scripts/sw-template.js', 'utf8').replace('__VERSION__', version).replace('__ASSETS__', JSON.stringify([...new Set([...files, ...extra])].map((f) => './' + f)));
    this.emitFile({ type: 'asset', fileName: 'sw.js', source: code });
  },
});

export default defineConfig({
  plugins: [react(), offline()],
  base: './', // relative asset paths: works locally, on any static host, or as a hosted page
  server: { port: 3000 },
  build: {
    chunkSizeWarningLimit: 650, // Recharts alone is ~590 kB minified (160 kB gzip); it is cached separately.
    rollupOptions: {
      output: {
        // Long-lived vendor chunks: app updates don't re-download React or Recharts.
        manualChunks: { react: ['react', 'react-dom'], charts: ['recharts'] },
      },
    },
  },
  test: { include: ['src/**/*.test.ts'] },
} as never);
