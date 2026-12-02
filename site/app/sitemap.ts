import type { MetadataRoute } from "next";
import { ledger, RESULT_STATUSES } from "@/lib/data";
import { SITE_URL, problemUrl } from "@/lib/seo";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  const generated = ledger.generated ? new Date(ledger.generated) : new Date();
  const problems = ledger.problems.map((p) => ({
    url: problemUrl(p.slug),
    lastModified: p.updated ? new Date(p.updated) : generated,
    changeFrequency: "weekly" as const,
    priority: RESULT_STATUSES.includes(p.status) ? 0.8 : 0.4,
  }));
  return [
    { url: `${SITE_URL}/`, lastModified: generated, changeFrequency: "daily", priority: 1 },
    { url: `${SITE_URL}/ledger/`, lastModified: generated, changeFrequency: "hourly", priority: 0.9 },
    ...problems,
  ];
}
