"use client";

function escapeHtml(value: string): string {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function inlineMarkdown(text: string): string {
  return escapeHtml(text)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.+?)\*/g, "<em>$1</em>");
}

export function formatAssetContent(content: string): string {
  const lines = content.replace(/\r\n/g, "\n").split("\n");
  const parts: string[] = [];
  let inList = false;

  const closeList = () => {
    if (inList) {
      parts.push("</ul>");
      inList = false;
    }
  };

  for (const rawLine of lines) {
    const line = rawLine.trimEnd();
    const stripped = line.trim();
    if (!stripped) {
      closeList();
      continue;
    }
    if (stripped.startsWith("# ")) {
      closeList();
      parts.push(`<h3 class="text-lg font-semibold text-hp-text">${inlineMarkdown(stripped.slice(2))}</h3>`);
    } else if (stripped.startsWith("## ")) {
      closeList();
      parts.push(`<h4 class="mt-4 text-sm font-semibold uppercase tracking-[0.12em] text-hp-accent-text">${inlineMarkdown(stripped.slice(3))}</h4>`);
    } else if (stripped.startsWith("### ")) {
      closeList();
      parts.push(`<h5 class="mt-3 text-sm font-semibold text-hp-text">${inlineMarkdown(stripped.slice(4))}</h5>`);
    } else if (stripped.startsWith("- ") || stripped.startsWith("* ")) {
      if (!inList) {
        parts.push('<ul class="my-2 list-disc space-y-1 pl-5">');
        inList = true;
      }
      parts.push(`<li>${inlineMarkdown(stripped.slice(2))}</li>`);
    } else {
      closeList();
      parts.push(`<p class="my-2 leading-6 text-hp-text-secondary">${inlineMarkdown(stripped)}</p>`);
    }
  }

  closeList();
  return parts.join("");
}

export function FormattedAssetContent({ content }: { content: string }) {
  return (
    <div
      className="max-h-96 overflow-auto px-4 py-4 text-sm"
      dangerouslySetInnerHTML={{ __html: formatAssetContent(content) }}
    />
  );
}
