import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

function preloadCriticalFont() {
  return {
    name: 'preload-critical-font',
    transformIndexHtml: {
      order: 'post',
      handler(html, ctx) {
        if (!ctx.bundle) return html
        const fontAsset = Object.keys(ctx.bundle).find(
          (fileName) =>
            fileName.includes('funnel-display-latin') &&
            fileName.endsWith('.woff2')
        )
        if (!fontAsset) return html
        return [
          {
            tag: 'link',
            attrs: {
              rel: 'preload',
              href: `/${fontAsset}`,
              as: 'font',
              type: 'font/woff2',
              crossorigin: '',
            },
            injectTo: 'head',
          },
        ]
      },
    },
  }
}

export default defineConfig({
  plugins: [react(), tailwindcss(), preloadCriticalFont()],
})
