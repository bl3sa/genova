import { ExternalLink } from "lucide-react";

export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="shell footer-inner">
        <p><span className="footer-brand">Genova</span><span className="footer-divider" aria-hidden="true" />Genetic research workspace</p>
        <div className="footer-links" aria-label="Scientific sources">
          <a href="https://www.genome.gov/genetics-glossary" target="_blank" rel="noreferrer">NHGRI Glossary<ExternalLink size={13} aria-hidden="true" /></a>
          <a href="https://www.ncbi.nlm.nih.gov/gene/" target="_blank" rel="noreferrer">NCBI Gene<ExternalLink size={13} aria-hidden="true" /></a>
        </div>
      </div>
    </footer>
  );
}
