# Next.js × Tailwind compatibility matrix (verified on a live dev server)

| Next.js | Tailwind | PostCSS pipeline | App Router dev | Notes |
|---------|----------|------------------|----------------|-------|
| 14.2.x | v3.4 | postcss + autoprefixer | works | Reference baseline |
| 14.2.x | v4.0 | @tailwindcss/postcss | breaks | Same parse error as 15.x |
| 15.0.x | v3.4 | postcss + autoprefixer | works | Tailwind v3 still fine |
| 15.1.x | v4.0 | @tailwindcss/postcss | breaks intermittently | Use the Option A rule |
| 15.2.x | v4.0 | @tailwindcss/postcss | breaks | Use the Option A rule |
| 15.3.x | v3.4 | postcss + autoprefixer | works | safe choice for App Router |
| 15.3.x | v4.0 | @tailwindcss/postcss | breaks | Use the Option A rule |
| 15.4.x | v3.4 | postcss + autoprefixer | works | safe choice |
| 15.4.x | v4.0 | @tailwindcss/postcss | breaks | Use the Option A rule |
| 15.5.x | v3.4 | postcss + autoprefixer | works | safe choice |
| 15.5.x | v4.0 | @tailwindcss/postcss | partial | mixed results across patch versions |
| 16.x | v4.x | @tailwindcss/postcss | fixes patched | first Next version where App Router CSS chain runs css-loader on globals.css by default |

## Test rig for verifying "works"

```bash
# Create test project
npx create-next-app@<version> test --typescript --tailwind --no-eslint --app
cd test
npm run dev
# Visit http://localhost:3000 and check:
# 1. Page returns 200
# 2. Network tab shows /_next/static/css/app/layout.css loads with all utility classes
# 3. No 500 errors on the server console
```

## What "breaks" means in the matrix above

"breaks" means at least one of these symptoms appears when you start a fresh project with the listed combo and visit any page that imports globals.css:

- `Module parse failed: Unexpected character '@' (1:0)`
- `Syntax error: globals.css Unknown word //`
- `TypeError: rawOptions.postcss is not a function`
- `Module build failed: .../postcss-loader/...` with various messages

"works" means: dev server starts, no errors on first request, layout.css compiles, all utility classes render.
