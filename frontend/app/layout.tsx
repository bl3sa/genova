import type { Metadata } from "next";
import type { ReactNode } from "react";
import "@fontsource-variable/inter";
import "@fontsource-variable/space-grotesk";
import "./globals.css";
import { SiteFooter } from "../components/site-footer";

export const metadata: Metadata = {
  title: { default: "Genetic Analysis | Genova", template: "%s | Genova" },
  description: "Genova’s genetic analysis workspace connects a local variant file preview with the planned workflow for biological findings, AI interpretation, and scientific evidence.",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en">
      <body className="flex min-h-dvh flex-col antialiased">
        <a className="skip-link" href="#main-content">Skip to content</a>
        {children}
        <SiteFooter />
      </body>
    </html>
  );
}
