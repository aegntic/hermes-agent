// ponytail: Temporary webpack config that logs every CSS-related webpack rule on
// dev server startup. Drop in as `next.config.js`, run `npm run dev`, watch the
// startup log for `RULE[*]` lines, then restore the original `next.config.*`.
//
// Output keys per rule:
//   RULE[I][J] test=<regex source> sideEffects=true|false|undefined use[0]=<loader basename> use[1]=...
//
// In a Next 15.4 App Router project the breaking symptom is a global CSS rule
// whose `use[]` only contains `next-flight-css-loader.js` (server-side compile)
// — see SKILL.md "Diagnosis" section.

const config = {
  eslint: { ignoreDuringBuilds: true },
  output: "standalone",
  webpack: (config) => {
    config.module.rules.forEach((rule, i) => {
      if (!rule.oneOf) return;
      rule.oneOf.forEach((sub, j) => {
        const testStr = sub.test && sub.test.toString();
        if (testStr && /css|sass/.test(testStr)) {
          const uses = Array.isArray(sub.use)
            ? sub.use.map((u, k) => {
                const ll =
                  typeof u === "object" && u.loader
                    ? typeof u.loader === "string"
                      ? u.loader
                      : "<func>"
                    : String(u);
                return `use[${k}]=${ll.split("/").pop()}`;
              }).join(" ")
            : `use=${typeof sub.use}`;
          console.log(
            `RULE[${i}][${j}] test=${testStr.slice(0, 60)} sideEffects=${sub.sideEffects} ${uses}`,
          );
        }
      });
    });
    return config;
  },
};

module.exports = config;
