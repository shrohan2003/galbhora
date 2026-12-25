import { StrictMode } from 'react'
import { renderToString } from 'react-dom/server'
import { StaticRouter } from 'react-router'
import { App } from './App'
import { SITE_URL } from './data/site'
import { asset } from './lib/asset'
import { pageMeta } from './meta'

export const siteUrl = SITE_URL
export { paths as routes } from './meta'

const escape = (text: string) => text.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')

/** The room under the entrance, the first large picture on a phone. */
const firstPicture =
  `<link rel="preload" as="image" href="${asset('/art/rooms/phone-front-night-1.avif')}" imagesrcset="${asset('/art/rooms/phone-front-night-1.avif')} 780w, ${asset('/art/rooms/phone-front-night-2.avif')} 1170w" imagesizes="100vw" media="(max-width: 699px)" fetchpriority="high">`

export function render(path: string) {
  const html = renderToString(
    <StrictMode>
      <StaticRouter basename={import.meta.env.BASE_URL} location={import.meta.env.BASE_URL + path.slice(1)}><App /></StaticRouter>
    </StrictMode>,
  )
  const { title, description, image } = pageMeta(path)
  const url = SITE_URL + (path === '/' ? '/' : path)
  const head = [
    `<title>${escape(title)}</title>`,
    `<meta name="description" content="${escape(description)}">`,
    path === '/404' ? '<meta name="robots" content="noindex">' : `<link rel="canonical" href="${url}">`,
    `<meta property="og:title" content="${escape(title)}">`,
    `<meta property="og:description" content="${escape(description)}">`,
    `<meta property="og:image" content="${SITE_URL}${image}">`,
    `<meta property="og:type" content="website">`,
    `<meta name="twitter:card" content="summary_large_image">`,
    ...(path === '/' ? [firstPicture] : []),
  ].join('\n    ')
  return { html, head }
}
