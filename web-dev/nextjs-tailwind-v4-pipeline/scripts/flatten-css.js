// Pre-bake src/app/globals.css → src/app/globals.processed.css
// Strips Tailwind v4 residuals (@layer, @property, @supports, `/*!` banner comments)
// that crash webpack's JS parser through next-flight-css-loader.
// Usage: node scripts/flatten-css.js
//
// Companion to scripts/prebuild-css.mjs in Option B. Run before `npm run dev`
// so layout.tsx can import the processed file directly.
const fs = require("node:fs/promises");
const path = require("node:path");
const postcss = require("postcss");
const tailwindcss = require("@tailwindcss/postcss");

function flattenAtRules() {
  return {
    postcssPlugin: "flatten-at-rules",
    Once(root) {
      // 1. Drop `@layer theme, base, components, utilities;` cascade declarations
      root.walkAtRules("layer", (rule) => {
        if (!rule.nodes || rule.nodes.length === 0) rule.remove();
      });
      // 2. Unwrap `@layer NAME { ... }` wrappers — promote children to parent
      root.walkAtRules("layer", (rule) => {
        if (rule.nodes && rule.nodes.length > 0) rule.replaceWith(...rule.nodes);
      });
      // ponytail: drop layer/property/supports at-rules Next 15 RSC loader can't parse.
      // Modern browsers default-inherit registered properties; conditional feature gates
      // unnecessary on Chrome 110+/Safari 16+/Firefox 110+.
      root.walkAtRules("layer", (rule) => rule.remove());
      root.walkAtRules("property", (rule) => rule.remove());
      root.walkAtRules("supports", (rule) => rule.remove());
      // ponytail: webpack's JS parser trips on `/*! ... */` license banners Tailwind emits.
      root.walkComments((comment) => comment.remove());
      // Keep @keyframes and @media — webpack's parser tolerates those.
    },
  };
}
flattenAtRules.postcss = true;

const SRC = path.resolve(__dirname, "../src/app/globals.css");
const OUT = path.resolve(__dirname, "../src/app/globals.processed.css");

(async () => {
  const input = await fs.readFile(SRC, "utf8");
  const result = await postcss([tailwindcss(), flattenAtRules()]).process(input, {
    from: SRC,
    to: OUT,
  });
  await fs.writeFile(OUT, result.css, "utf8");
  const ats = (result.css.match(/\n@/g) || []).length;
  console.log(`[flatten-css] wrote ${OUT} (${result.css.length} bytes, ${ats} at-rules)`);
})().catch((e) => { console.error(e); process.exit(1); });
