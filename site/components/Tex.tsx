import { renderTex } from "@/lib/tex";

/** A paragraph whose TeX (math and the few text macros) is rendered at build time. See lib/tex.ts. */
export default function Tex({ text, className, style }: { text: string; className?: string; style?: React.CSSProperties }) {
  return <p className={className} style={style} dangerouslySetInnerHTML={{ __html: renderTex(text) }} />;
}
