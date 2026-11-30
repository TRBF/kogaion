import Link from "next/link";

export default function NotFound() {
  return (
    <section className="wrap hero">
      <h1>Not in the ledger.</h1>
      <p className="lede" style={{ marginTop: 24 }}>
        There is no page at this address. Try the <Link href="/#results">results</Link>, or search the repository on GitHub.
      </p>
    </section>
  );
}
