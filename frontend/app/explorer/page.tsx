import type { Metadata } from "next";
import { GenomeExplorer } from "../../components/genome-explorer";
import { SiteHeader } from "../../components/site-header";

export const metadata: Metadata = {
  title: "Genome Explorer",
  description: "Look up genetics concepts, human genes, and variant terms with explanations and scientific references.",
};

export default function ExplorerPage() {
  return (
    <>
      <SiteHeader active="explorer" />
      <main id="main-content" className="flex-1">
        <GenomeExplorer />
      </main>
    </>
  );
}
