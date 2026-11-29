import { defineConfig } from 'vite';

// Two build flavors:
//   --mode dev  : private alpha with developer menu, fake billing and fake rewarded ads
//   --mode prod : production; __DEV_TOOLS__ is the literal `false`, so every dev import is dead code
//                 and Rollup never emits the dev chunk. scripts/verify-prod.mjs checks the output.
export default defineConfig(({ mode }) => ({
  base: './',
  define: {
    __DEV_TOOLS__: JSON.stringify(mode === 'dev'),
    __BUILD_FLAVOR__: JSON.stringify(mode === 'dev' ? 'dev' : 'prod'),
    __BUILD_TIME__: JSON.stringify(new Date().toISOString()),
  },
  build: { target: 'es2020', assetsInlineLimit: 0, chunkSizeWarningLimit: 2000, sourcemap: mode === 'dev' },
}));
