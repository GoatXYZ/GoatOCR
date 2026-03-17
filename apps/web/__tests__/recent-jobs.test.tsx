import { render, screen } from "@testing-library/react";
import React from "react";
import type { ReactNode } from "react";
import { describe, expect, it, vi } from "vitest";
import { RecentJobs } from "@/components/RecentJobs";

vi.mock("next/link", () => ({
  default: ({ children, href }: { children: ReactNode; href: string }) => <a href={href}>{children}</a>
}));

describe("RecentJobs", () => {
  it("shows empty state when no jobs exist", () => {
    render(<RecentJobs jobs={[]} />);
    expect(screen.getByText("No jobs yet.")).toBeInTheDocument();
  });

  it("renders job item with status and links", () => {
    render(
      <RecentJobs
        jobs={[
          {
            id: "job_1",
            filename: "contract.pdf",
            status: "processing",
            progress: 45,
            pageCount: 10,
            completedPages: 4
          }
        ]}
      />
    );

    expect(screen.getByText("contract.pdf")).toBeInTheDocument();
    expect(screen.getByText("45% complete")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Status" })).toHaveAttribute("href", "/jobs/job_1");
    expect(screen.getByRole("link", { name: "Results" })).toHaveAttribute("href", "/results/job_1");
  });
});
