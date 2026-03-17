import type { Metadata } from "next";
import type { PropsWithChildren } from "react";
import { AppShell } from "@/components/AppShell";
import "./globals.css";

export const metadata: Metadata = {
  title: "GoatOCR",
  description: "GoatOCR frontend shell"
};

export default function RootLayout({ children }: PropsWithChildren) {
  return (
    <html lang="en" data-theme="light">
      <body>
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
