import type { NextConfig } from "next";

// Fully static: every page is rendered at build time from site/data/ledger.json.
// On GitHub Pages the site lives under /kogaion/, so the workflow sets NEXT_PUBLIC_BASE_PATH.
const basePath = process.env.NEXT_PUBLIC_BASE_PATH || "";

const nextConfig: NextConfig = {
  output: "export",
  trailingSlash: true,
  basePath,
  images: { unoptimized: true },
};

export default nextConfig;
