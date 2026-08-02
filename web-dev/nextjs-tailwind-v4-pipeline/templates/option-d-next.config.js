// ponytail: Next 15.x App Router runs `app/globals.css` through `next-flight-css-loader`
// alone — no css-loader/postcss-loader in the chain — so webpack tries to parse raw
// CSS as JavaScript and crashes on `@`. Pre-pending a scoped css-loader + postcss-loader
// for src/app/** fixes the chain so `globals.css` actually compiles.
//
// CRITICAL details (verified by trial):
//  - `options.postcss: () => ({...})` factory on BOTH loaders (Next's bundled css-loader
//    AND postcss-loader both call `options.postcss()` expecting this shape).
//  - `include: [path.resolve("./src/app")]` scopes the rule — without it the rule
//    also matches Next-internal `next/font/google/target.css` noop files which break
//    under re-postcss. Scoping keeps those untouched.
//  - `config.module.rules.unshift(appCssRule)` — must unshift to take priority over
//    Next's default RSC chain. `push` is too late.
//  - Dropping `next/font/google` from layout.tsx is NOT required if scoped right.
//  - `globals.css` MAY keep its `@import "tailwindcss"` and `@theme inline` directives
//    with this rule installed — they get processed through Tailwind's plugin.
//
// Install: copy this over your project's `next.config.js`. Adjust the include path
// if your CSS lives outside `src/app/`.

const path = require("path");
const cssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/css-loader/src");
const postcssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/postcss-loader/src");

const postcssFactory = () => ({
  postcss: require("postcss"),
  postcssWithPlugins: require("postcss")([require("@tailwindcss/postcss")()]),
});

/** @type {import('next').NextConfig} */
const nextConfig = {
  eslint: { ignoreDuringBuilds: true },
  output: "standalone",
  webpack: (config) => {
    const appCssRule = {
      test: /\.css$/,
      include: [path.resolve("./src/app")],
      use: [
        {
          loader: cssLoader,
          options: {
            importLoaders: 1,
            modules: false,
            url: false,
            postcss: postcssFactory,
          },
        },
        {
          loader: postcssLoader,
          options: { postcss: postcssFactory },
        },
      ],
    };
    config.module.rules.unshift(appCssRule);
    return config;
  },
};

module.exports = nextConfig;
