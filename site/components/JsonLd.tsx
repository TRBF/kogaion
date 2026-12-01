// Structured data for search engines. The object is ours (built from the ledger), never user input; "<" is escaped anyway.
export default function JsonLd({ data }: { data: object }) {
  return <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(data).replace(/</g, "\\u003c") }} />;
}
