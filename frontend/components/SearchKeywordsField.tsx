"use client";

import { Plus, Search } from "lucide-react";
import { useState } from "react";

const inputClassName = "hp-input";

function normalizeKeyword(value: string): string {
  return value.replace(/\s+/g, " ").trim();
}

function keywordKey(value: string): string {
  return normalizeKeyword(value).toLowerCase();
}

export function SearchKeywordsField({
  suggested,
  selected,
  onChange,
}: {
  suggested: string[];
  selected: string[];
  onChange: (selected: string[]) => void;
}) {
  const [draft, setDraft] = useState("");
  const options = Array.from(
    new Map([...suggested, ...selected].map((keyword) => [keywordKey(keyword), normalizeKeyword(keyword)])).values(),
  ).filter(Boolean);

  function toggleKeyword(keyword: string) {
    const key = keywordKey(keyword);
    if (selected.some((item) => keywordKey(item) === key)) {
      onChange(selected.filter((item) => keywordKey(item) !== key));
      return;
    }
    onChange([...selected, normalizeKeyword(keyword)]);
  }

  function addKeyword() {
    const keyword = normalizeKeyword(draft);
    if (!keyword) return;
    const key = keywordKey(keyword);
    if (!selected.some((item) => keywordKey(item) === key)) {
      onChange([...selected, keyword]);
    }
    setDraft("");
  }

  return (
    <div className="rounded-2xl border border-hp-border bg-hp-surface-strong p-4">
      <div className="flex items-start gap-3">
        <Search className="mt-0.5 h-4 w-4 shrink-0 text-hp-accent-text" />
        <div className="flex-1">
          <p className="text-sm font-medium text-hp-accent-text">Job search keywords</p>
          <p className="mt-1 text-xs leading-5 text-hp-faint">
            These terms are used on LinkedIn, Indeed, Naukri, and other boards. Toggle suggestions or add your own.
          </p>
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        {options.length === 0 ? (
          <p className="text-sm text-hp-faint">No keywords yet. Add terms like your role or top skills.</p>
        ) : (
          options.map((keyword) => {
            const active = selected.some((item) => keywordKey(item) === keywordKey(keyword));
            return (
              <button
                key={keywordKey(keyword)}
                type="button"
                onClick={() => toggleKeyword(keyword)}
                className={`rounded-full border px-3 py-1.5 text-xs font-medium transition ${
                  active
                    ? "border-hp-accent/40 bg-hp-accent-soft text-hp-accent-text"
                    : "border-hp-border bg-hp-surface-input text-hp-muted hover:border-hp-accent/30 hover:text-hp-text-secondary"
                }`}
              >
                {active ? "✓ " : ""}
                {keyword}
              </button>
            );
          })
        )}
      </div>

      <div className="mt-4 flex gap-2">
        <input
          type="text"
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter") {
              event.preventDefault();
              addKeyword();
            }
          }}
          placeholder="Add keyword, e.g. UX Research"
          className={inputClassName}
        />
        <button
          type="button"
          onClick={addKeyword}
          className="inline-flex shrink-0 items-center gap-2 rounded-xl border border-hp-accent/30 bg-hp-accent-soft px-4 py-2 text-sm font-medium text-hp-accent-text transition hover:bg-hp-accent/20"
        >
          <Plus className="h-4 w-4" />
          Add
        </button>
      </div>

      <p className="mt-3 text-xs text-hp-faint">
        {selected.length} keyword{selected.length === 1 ? "" : "s"} selected for discovery.
      </p>
    </div>
  );
}

export function buildSuggestedKeywords(profile: Record<string, unknown>): string[] {
  const candidates = [
    profile.professional_title,
    ...(Array.isArray(profile.target_roles) ? profile.target_roles : []),
    ...(Array.isArray(profile.skills) ? profile.skills.slice(0, 6) : []),
  ]
    .map((value) => (typeof value === "string" ? normalizeKeyword(value) : ""))
    .filter(Boolean);

  const seen = new Set<string>();
  const keywords: string[] = [];
  for (const candidate of candidates) {
    const key = keywordKey(candidate);
    if (seen.has(key)) continue;
    seen.add(key);
    keywords.push(candidate);
  }
  return keywords;
}

export function initSearchKeywords(profile: Record<string, unknown>): { suggested: string[]; selected: string[] } {
  const suggested = Array.isArray(profile.suggested_search_keywords)
    ? profile.suggested_search_keywords.map((item) => String(item))
    : buildSuggestedKeywords(profile);
  const selected = Array.isArray(profile.search_keywords) && profile.search_keywords.length
    ? profile.search_keywords.map((item) => String(item))
    : suggested;
  const mergedSuggested = Array.from(
    new Map([...suggested, ...selected].map((keyword) => [keywordKey(keyword), normalizeKeyword(keyword)])).values(),
  ).filter(Boolean);
  return { suggested: mergedSuggested, selected };
}
