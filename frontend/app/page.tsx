import { AnalysisWorkspace } from "../components/analysis-workspace";
import { SiteHeader } from "../components/site-header";

export default function HomePage() {
  return (
    <>
      <SiteHeader active="analysis" />
      <main id="main-content" className="flex-1">
        <AnalysisWorkspace />
      </main>
    </>
  );
}
