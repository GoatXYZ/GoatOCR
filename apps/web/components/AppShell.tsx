"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { PropsWithChildren } from "react";
import { ThemeToggle } from "@/components/ThemeToggle";

const navItems = [
  { href: "/upload", label: "Upload" },
  { href: "/jobs", label: "Recent Jobs" }
];

export function AppShell({ children }: PropsWithChildren) {
  const pathname = usePathname();

  return (
    <div className="app-root">
      <header className="topbar acrylic">
        <div className="brand">GoatOCR</div>
        <div className="topbar-controls">
          <ThemeToggle />
        </div>
      </header>
      <div className="shell-body">
        <aside className="nav-panel">
          <nav className="nav-list" aria-label="Primary">
            {navItems.map((item) => {
              const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
              return (
                <Link
                  className={`nav-link ${active ? "nav-link-active" : ""}`.trim()}
                  href={item.href}
                  key={item.href}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </aside>
        <main className="page-area">{children}</main>
      </div>
    </div>
  );
}
