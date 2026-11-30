import type { NextConfig } from "next";

// Fully static: every page is rendered at build time from site/data/ledger.json.
const nextConfig: NextConfig = {
  output: "export",
  trailingSlash: true,
  images: { unoptimized: true },
};

export default nextConfig;
