import { BLURBS, REPO, RESULT_STATUSES, firstSentence, humanTitle, type Problem } from "@/lib/data";

// One place for everything search engines and link previews read. Keep the copy short and plain.
export const SITE_URL = "https://kogaion-lab.com";
export const SITE_NAME = "kogaion";
export const TAGLINE = "Solve maths on your own machine";
export const DESCRIPTION =
  "kogaion is an open-source AI maths research lab you run yourself. It finds open problems, proves, tries to break its own proofs, and checks them in Lean 4.";

export function problemUrl(slug: string): string {
  return `${SITE_URL}/p/${slug}/`;
}

/** One or two plain sentences, under about 160 characters, for the description tag and link previews. */
export function problemDescription(p: Problem): string {
  const text = BLURBS[p.slug] ?? firstSentence(p.result_summary || p.statement || "", 1000);
  const s = text ? `${text.replace(/[.…]$/, "")}.` : `${humanTitle(p)}: an open problem tracked by kogaion.`;
  return s.length > 160 ? s.slice(0, 157).replace(/\s+\S*$/, "") + "…" : s;
}

export function siteJsonLd() {
  return {
    "@context": "https://schema.org",
    "@graph": [
      { "@type": "Organization", "@id": `${SITE_URL}/#org`, name: SITE_NAME, url: `${SITE_URL}/`, logo: `${SITE_URL}/icons/icon-512.png`, sameAs: [REPO] },
      { "@type": "WebSite", "@id": `${SITE_URL}/#site`, name: SITE_NAME, url: `${SITE_URL}/`, description: DESCRIPTION, publisher: { "@id": `${SITE_URL}/#org` }, inLanguage: "en" },
      {
        "@type": "SoftwareApplication", "@id": `${SITE_URL}/#app`, name: SITE_NAME, description: DESCRIPTION, url: `${SITE_URL}/`,
        applicationCategory: "DeveloperApplication", operatingSystem: "Linux, macOS, Windows", downloadUrl: REPO,
        license: "https://opensource.org/licenses/MIT", isAccessibleForFree: true, offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
        author: { "@id": `${SITE_URL}/#org` },
      },
    ],
  };
}

export function problemJsonLd(p: Problem) {
  const url = problemUrl(p.slug);
  const page = RESULT_STATUSES.includes(p.status)
    ? { "@type": "ScholarlyArticle", "@id": url, headline: humanTitle(p), description: problemDescription(p), url, inLanguage: "en",
        isAccessibleForFree: true, author: { "@id": `${SITE_URL}/#org` }, publisher: { "@id": `${SITE_URL}/#org` },
        ...(p.updated ? { dateModified: p.updated } : {}), codeRepository: `${REPO}/tree/main/problems/${p.slug}` }
    : { "@type": "WebPage", "@id": url, name: humanTitle(p), description: problemDescription(p), url, inLanguage: "en", isPartOf: { "@id": `${SITE_URL}/#site` } };
  return {
    "@context": "https://schema.org",
    "@graph": [
      page,
      { "@type": "BreadcrumbList", itemListElement: [
        { "@type": "ListItem", position: 1, name: SITE_NAME, item: `${SITE_URL}/` },
        { "@type": "ListItem", position: 2, name: "Results", item: `${SITE_URL}/#results` },
        { "@type": "ListItem", position: 3, name: humanTitle(p), item: url },
      ] },
    ],
  };
}
