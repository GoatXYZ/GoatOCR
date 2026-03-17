"use client";

import { FormEvent, useState } from "react";

interface UploadFormProps {
  busy?: boolean;
  onUpload: (file: File) => Promise<void> | void;
}

export function UploadForm({ busy = false, onUpload }: UploadFormProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    if (!selectedFile || busy) {
      return;
    }
    await onUpload(selectedFile);
  }

  return (
    <form className="upload-form" onSubmit={handleSubmit}>
      <label className="field-label" htmlFor="upload-file">
        PDF document
      </label>
      <input
        id="upload-file"
        className="fluent-input"
        type="file"
        accept=".pdf,application/pdf"
        onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)}
      />
      <button className="fluent-btn fluent-btn-primary" type="submit" disabled={!selectedFile || busy}>
        {busy ? "Uploading..." : "Create OCR Job"}
      </button>
    </form>
  );
}
