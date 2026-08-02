#!/usr/bin/env node
// ponytail: drops into a Next.js project's next.config.js — replaces the
// `webpack(config)` hook with one that prints the live loader chain.
// Run `next dev`, hit any page, then read the dev server stdout to see what
// rules actually fire (and what rule R[]_[] the buggy stylesheet hits).

// Also included: the working fix unshift as the function at the bottom —
// comment it out if you just want the dump.

const path = require("path");
const postcss = require("postcss");
const tailwindcss = require("@tailwindcss/postcss");

const cssLoader = path.resolve(
  "./node_modules/next/dist/build/webpack/loaders/css-loader/src",
);
const postcssLoader = path.resolve(
  "./node_modules/next/dist/build/webpack/loaders/postcss-loader/src",
);

function dumpWebpackChain(config) {
  config.module.rules.forEach((rule, i) => {
    if (!rule.oneOf) return;
    rule.oneOf.forEach((sub, j) => {
      const testStr = sub.test && sub.test.toString();
      if (!testStr) return;
      const uses = Array.isArray(sub.use)
        ? sub.use
            .map((u, k) => {
              if (typeof u === "object" && u.loader) {
                const ll = typeof u.loader === "string"
                  ? u.loader.split("/").pop()
                  : "<fn>";
                return `use[${k}]=${ll}`;
              }
              return `use[${k}]=${typeof u}`;
            })
            .join(" ")
        : `use=${typeof sub.use}`;
      const lk = sub.issuerLayer
        ? JSON.stringify(sub.issuerLayer).substring(0, 60)
        : "";
      console.log(
        `R[${i}][${j}] test=${testStr.substring(0, 50)} layer=${lk} ${uses}`,
      );
    });
  });
  return config;
}

function wireCssLoaders(config) {
  config.module.rules.unshift({
    test: /\.css$/,
    include: [path.resolve("./src/app")],
    use: [
      {
        loader: cssLoader,
        options: {
          importLoaders: 1,
          modules: false,
          url: false,
          postcss: () => ({
            postcss,
            postcssWithPlugins: postcss([tailwindcss()]),
          }),
        },
      },
      {
        loader: postcssLoader,
        options: {
          postcss: () => ({
            postcss,
            postcssWithPlugins: postcss([tailwindcss()]),
          }),
        },
      },
    ],
  });
  return config;
}

/** @type {import('next').NextConfig} */
const nextConfig = {
  eslint: { ignoreDuringBuilds: true },
  output: "standalone",
  webpack(config) {
    dumpWebpackChain(config);
    wireCssLoaders(config);  // comment out for dump-only mode
    return config;
  },
};

module.exports = nextConfig;
