"use client";

import type { CSSProperties, MouseEvent, PropsWithChildren } from "react";

interface RevealCardProps extends PropsWithChildren {
  className?: string;
}

export function RevealCard({ children, className }: RevealCardProps) {
  function onMouseMove(event: MouseEvent<HTMLDivElement>): void {
    const rect = event.currentTarget.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;
    event.currentTarget.style.setProperty("--reveal-x", `${x}px`);
    event.currentTarget.style.setProperty("--reveal-y", `${y}px`);
  }

  return (
    <div
      className={`fluent-card ${className ?? ""}`.trim()}
      onMouseMove={onMouseMove}
      style={{ "--reveal-x": "50%", "--reveal-y": "50%" } as CSSProperties}
    >
      {children}
    </div>
  );
}
