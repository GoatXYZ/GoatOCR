import { render, screen } from "@testing-library/react";
import React from "react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { UploadForm } from "@/components/UploadForm";

describe("UploadForm", () => {
  it("disables submit until a file is selected", () => {
    render(<UploadForm onUpload={vi.fn()} />);
    const submit = screen.getByRole("button", { name: "Create OCR Job" });
    expect(submit).toBeDisabled();
  });

  it("passes selected file to submit handler", async () => {
    const user = userEvent.setup();
    const onUpload = vi.fn();
    render(<UploadForm onUpload={onUpload} />);

    const fileInput = screen.getByLabelText("PDF document");
    const file = new File(["file-bytes"], "invoice.pdf", { type: "application/pdf" });
    await user.upload(fileInput, file);
    await user.click(screen.getByRole("button", { name: "Create OCR Job" }));

    expect(onUpload).toHaveBeenCalledTimes(1);
    expect(onUpload).toHaveBeenCalledWith(file);
  });
});
