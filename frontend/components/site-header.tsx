import { BookOpen, Dna, FlaskConical } from "lucide-react";
import Link from "next/link";

export function SiteHeader({ active }: { active: "explorer" | "analysis" }) {
  return (
    <header className="site-header">
      <div className="shell header-inner">
        <Link href="/" className="wordmark" aria-label="Genova home">
          <span className="brand-icon"><Dna size={20} strokeWidth={1.9} aria-hidden="true" /></span>
          Genova<span className="brand-period" aria-hidden="true">.</span>
        </Link>
        <nav aria-label="Main navigation" className="site-nav">
          <Link href="/" className="nav-link" aria-current={active === "analysis" ? "page" : undefined}>
            <FlaskConical size={15} aria-hidden="true" />
            <span>Genetic Analysis</span>
          </Link>
          <Link href="/explorer" className="nav-link" aria-current={active === "explorer" ? "page" : undefined}>
            <BookOpen size={15} aria-hidden="true" />
            <span>Genome Explorer</span>
          </Link>
        </nav>
      </div>
    </header>
  );
}
