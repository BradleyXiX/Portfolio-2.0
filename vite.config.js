import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { CONTACT_EMAIL, myProjects, mySocials } from './src/constants/index.js'
import { ABOUT_SECTION } from './src/constants/aboutData.js'

function escapeHtml(value) {
  return String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;')
}

function renderStaticFallbackShell() {
  const projectItems = myProjects
    .map(
      (project) => `              <li>
                <a href="${escapeHtml(project.href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(project.title)}</a>
                — ${escapeHtml(project.category)}
              </li>`
    )
    .join('\n')

  const socialLinks = mySocials
    .slice(0, 2)
    .map(
      (social) =>
        `              <a href="${escapeHtml(social.href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(social.name)}</a>`
    )
    .join('\n')

  return `
      <div class="ssr-shell" data-static-shell="true">
        <header class="ssr-nav">
          <a href="#Home" class="ssr-brand">Bradley</a>
          <nav class="ssr-links" aria-label="Primary navigation">
            <a href="#Home">Home</a>
            <a href="#About">About</a>
            <a href="#Projects">Projects</a>
            <a href="#Contact">Contact</a>
          </nav>
        </header>

        <main>
          <section id="Home" class="ssr-hero">
            <picture class="ssr-backdrop" aria-hidden="true">
              <source media="(max-width: 853px)" srcset="/assets/optimized/hero-backdrop-mobile.webp" />
              <img src="/assets/optimized/hero-backdrop-desktop.webp" alt="" width="1440" height="807" fetchpriority="high" />
            </picture>
            <picture class="ssr-astronaut" aria-hidden="true">
              <source media="(max-width: 853px)" srcset="/assets/optimized/hero-astronaut-still-mobile.webp" />
              <img src="/assets/optimized/hero-astronaut-still.webp" alt="" width="1440" height="1000" fetchpriority="high" />
            </picture>
            <div class="ssr-copy">
            <h1>Hi, I&#39;m Bradley</h1>
            <p class="ssr-lead ssr-desktop">A Developer<br />Dedicated to Crafting</p>
            <p class="ssr-lead ssr-mobile">I Build</p>
            <p class="ssr-word">Secure</p>
            <p class="ssr-ending ssr-desktop">Web Solutions</p>
            <p class="ssr-ending ssr-mobile">Software Applications</p>
            </div>
          </section>

          <section id="${escapeHtml(ABOUT_SECTION.id)}" class="ssr-section">
            <h2>${escapeHtml(ABOUT_SECTION.intro.heading)}</h2>
            <p class="ssr-muted">
              ${escapeHtml(ABOUT_SECTION.intro.summary)} ${escapeHtml(ABOUT_SECTION.identity.education)}. ${escapeHtml(ABOUT_SECTION.identity.credential.title)}.
            </p>
          </section>

          <section id="Projects" class="ssr-section">
            <h2>Featured Engineering Projects</h2>
            <ul class="ssr-list">
${projectItems}
            </ul>
          </section>

          <section id="Contact" class="ssr-section">
            <h2>Contact</h2>
            <p class="ssr-muted">
              ${escapeHtml(ABOUT_SECTION.collaboration.copy)}
            </p>
            <div class="ssr-contact">
              <a href="mailto:${escapeHtml(CONTACT_EMAIL)}">${escapeHtml(CONTACT_EMAIL)}</a>
${socialLinks}
            </div>
          </section>
        </main>
      </div>`
}

function injectStaticFallbackShell() {
  return {
    name: 'inject-static-fallback-shell',
    transformIndexHtml: {
      order: 'pre',
      handler(html) {
        return html.replace(
          '<!-- STATIC_FALLBACK_SHELL -->',
          renderStaticFallbackShell()
        )
      },
    },
  }
}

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
  plugins: [react(), tailwindcss(), injectStaticFallbackShell(), preloadCriticalFont()],
})
