import type { Metadata } from "next";
import type { ReactNode } from "react";
import "@fontsource-variable/inter";
import "@fontsource-variable/space-grotesk";
import "./globals.css";
import { SiteFooter } from "../components/site-footer";

export const metadata: Metadata = {
  title: { default: "Genetic Analysis | Genova", template: "%s | Genova" },
  description: "Annotate human VCF variants with Ensembl VEP and review predicted effects, plain-language explanations, and supporting records in Genova.",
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
