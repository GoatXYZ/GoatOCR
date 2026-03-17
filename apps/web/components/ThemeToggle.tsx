"use client";

import { useEffect, useState } from "react";

type Theme = "light" | "dark";

const storageKey = "goatocr-theme";

function applyTheme(theme: Theme): void {
  document.documentElement.dataset.theme = theme;
  document.documentElement.style.colorScheme = theme;
}

export function ThemeToggle() {
  const [theme, setTheme] = useState<Theme>("light");

  useEffect(() => {
    const stored = window.localStorage.getItem(storageKey);
    const resolved = stored === "dark" ? "dark" : "light";
    setTheme(resolved);
    applyTheme(resolved);
  }, []);

  function toggleTheme(): void {
    const nextTheme: Theme = theme === "light" ? "dark" : "light";
    setTheme(nextTheme);
    applyTheme(nextTheme);
    window.localStorage.setItem(storageKey, nextTheme);
  }

  return (
    <button
      className="fluent-btn fluent-btn-subtle theme-toggle"
      onClick={toggleTheme}
      type="button"
      aria-label="Toggle color theme"
    >
      {theme === "light" ? "Dark" : "Light"} mode
    </button>
  );
}
