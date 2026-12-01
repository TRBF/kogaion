<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

## Search and link previews

`lib/seo.ts` holds the site URL, the one-line description, per-problem descriptions and the JSON-LD builders; `app/robots.ts`,
`app/sitemap.ts` and `app/manifest.ts` generate `/robots.txt`, `/sitemap.xml` and `/manifest.webmanifest` at build time.
Icons: `app/icon.svg` (traced from the brand mark), `app/icon.png` 512, `app/apple-icon.png` 180, `app/favicon.ico`, and
`public/icons/` for the manifest. `app/opengraph-image.png` (1200x630) is the single social preview image for every page; it was
rendered from an SVG with Space Grotesk and Space Mono, so re-render it rather than editing the PNG. A page-level `openGraph` or
`twitter` object replaces the layout's, so `p/[slug]` spreads the resolved parent metadata first.
