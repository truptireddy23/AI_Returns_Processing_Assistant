import path from "node:path";

import type { NextConfig } from "next";

const securityHeaders = [
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
];

const nextConfig: NextConfig = {
  output: "standalone",
  poweredByHeader: false,
  cacheComponents: true,
  partialPrefetching: true,
  images: {
    // Catalog photos are resized and cached by the image optimizer, so a 48 px
    // thumbnail no longer downloads the 1200 px original. Only these public paths
    // are optimized, with no query string; customer return photos are private and
    // stay unoptimized. Photo URLs change whenever a photo does, so cache long.
    localPatterns: [
      { pathname: "/api/products/**", search: "" },
      { pathname: "/products/**", search: "" },
    ],
    minimumCacheTTL: 31_536_000,
  },
  turbopack: {
    // The repo root has its own package.json (for neon.ts); pin the app's root here.
    root: path.join(__dirname),
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
  // The browser only ever talks to this origin; /api/* is proxied to FastAPI by
  // src/app/api/[...path]/route.ts so the session cookie stays same-origin.
  async headers() {
    return [{ source: "/:path*", headers: securityHeaders }];
  },
};

export default nextConfig;
