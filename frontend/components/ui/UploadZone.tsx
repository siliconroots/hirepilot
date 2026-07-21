"use client";

import { useCallback, useState, type DragEvent } from "react";
import { FileText, UploadCloud } from "lucide-react";
import { cn } from "@/lib/utils";
import { Badge } from "@/components/ui/Badge";

export interface UploadZoneProps {
  onFile: (file: File) => void;
  accept?: string;
  busy?: boolean;
  className?: string;
}

export function UploadZone({ onFile, accept = ".pdf,.doc,.docx,.txt,.md", busy, className }: UploadZoneProps) {
  const [dragging, setDragging] = useState(false);

  const handleFiles = useCallback(
    (files: FileList | null) => {
      const file = files?.[0];
      if (file) onFile(file);
    },
    [onFile],
  );

  const onDrop = (e: DragEvent) => {
    e.preventDefault();
    setDragging(false);
    handleFiles(e.dataTransfer.files);
  };

  return (
    <label
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={onDrop}
      className={cn(
        "flex cursor-pointer flex-col items-center justify-center rounded-2xl border border-dashed border-surface-border bg-[var(--color-surface-overlay)] px-6 py-12 text-center transition",
        dragging && "border-accent bg-accent/5",
        busy && "pointer-events-none opacity-60",
        className,
      )}
    >
      <div className="icon-well mb-4 flex h-14 w-14 items-center justify-center rounded-2xl">
        {busy ? <FileText className="h-6 w-6 animate-pulse" /> : <UploadCloud className="h-6 w-6" />}
      </div>
      <p className="text-lg font-semibold text-foreground">Drop your resume here</p>
      <p className="mt-2 max-w-sm text-sm text-muted">
        PDF, DOCX, TXT, or Markdown. Parsed locally — never uploaded to a SiliconRoots cloud.
      </p>
      <div className="mt-4 flex flex-wrap justify-center gap-2">
        <Badge variant="info">PDF</Badge>
        <Badge variant="info">DOCX</Badge>
        <Badge variant="info">TXT</Badge>
        <Badge variant="info">MD</Badge>
      </div>
      <input
        type="file"
        className="sr-only"
        accept={accept}
        disabled={busy}
        onChange={(e) => handleFiles(e.target.files)}
      />
    </label>
  );
}
