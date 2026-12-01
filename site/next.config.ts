import type { NextConfig } from "next";

// Fully static: every page is rendered at build time from site/data/ledger.json.
// Served at the root of https://kogaion-lab.com (GitHub Pages, custom domain); NEXT_PUBLIC_BASE_PATH stays empty.
const basePath = process.env.NEXT_PUBLIC_BASE_PATH || "";

const nextConfig: NextConfig = {
  output: "export",
  trailingSlash: true,
  basePath,
  images: { unoptimized: true },
};

export default nextConfig;
