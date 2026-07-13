"use client";

import { Building2, ChevronDown, ChevronUp, ExternalLink, Loader2, Star } from "lucide-react";
import { useState } from "react";
import { getCompanyOverview, type CompanyOverview } from "@/lib/api";

export function CompanyOverviewPanel({ jobId, company }: { jobId: string; company: string }) {
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [overview, setOverview] = useState<CompanyOverview | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function toggle() {
    const next = !open;
    setOpen(next);
    if (next && !overview && !loading) {
      setLoading(true);
      setError(null);
      try {
        setOverview(await getCompanyOverview(jobId));
      } catch {
        setError("Could not load company overview. Try again in a moment.");
      } finally {
        setLoading(false);
      }
    }
  }

  return (
    <div className="mt-4 rounded-2xl border border-hp-border bg-hp-surface-strong">
      <button
        type="button"
        onClick={() => void toggle()}
        className="flex w-full items-center justify-between gap-3 px-4 py-3 text-left"
      >
        <span className="inline-flex items-center gap-2 text-sm font-semibold text-hp-text-secondary">
          <Building2 className="h-4 w-4 text-hp-accent-text" />
          Company overview — {company}
        </span>
        {open ? <ChevronUp className="h-4 w-4 text-hp-muted" /> : <ChevronDown className="h-4 w-4 text-hp-muted" />}
      </button>

      {open ? (
        <div className="border-t border-hp-border px-4 py-4">
          {loading ? (
            <div className="flex items-center gap-2 text-sm text-hp-muted">
              <Loader2 className="h-4 w-4 animate-spin" />
              Pulling public company signals...
            </div>
          ) : null}

          {error ? <p className="text-sm text-red-200">{error}</p> : null}

          {overview ? (
            <div className="space-y-4">
              {overview.summary ? (
                <OverviewBlock title="About the company" body={overview.summary} />
              ) : null}
              {overview.employee_experience ? (
                <OverviewBlock title="Employee experience & reputation" body={overview.employee_experience} />
              ) : null}
              {overview.salary_insights || overview.job_salary_note ? (
                <OverviewBlock
                  title="Salary & compensation"
                  body={[overview.job_salary_note, overview.salary_insights].filter(Boolean).join(" ")}
                />
              ) : null}
              {overview.work_life_notes ? (
                <OverviewBlock title="Work-life & culture signals" body={overview.work_life_notes} />
              ) : null}

              <div>
                <p className="mb-3 text-xs uppercase tracking-[0.18em] text-hp-faint">Research on external sites</p>
                <div className="flex flex-wrap gap-2">
                  {overview.review_links.map((link) => (
                    <a
                      key={`${link.source}-${link.url}`}
                      href={link.url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-2 rounded-xl border border-hp-border bg-hp-surface-input px-3 py-2 text-xs font-medium text-hp-text-secondary transition hover:border-hp-accent/30 hover:bg-hp-accent-soft"
                    >
                      {link.source === "glassdoor" ? <Star className="h-3.5 w-3.5 text-emerald-300" /> : null}
                      {link.label}
                      <ExternalLink className="h-3 w-3 text-hp-faint" />
                    </a>
                  ))}
                </div>
                <p className="mt-3 text-xs leading-5 text-hp-faint">
                  Opens Glassdoor, AmbitionBox, Levels.fyi, Blind, LinkedIn, and Indeed in a new tab. HirePilot does not filter these — they are for your own research.
                </p>
              </div>

              {overview.data_sources.length ? (
                <p className="text-xs text-hp-faint">Sources: {overview.data_sources.join(" · ")}</p>
              ) : null}
            </div>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}

function OverviewBlock({ title, body }: { title: string; body: string }) {
  return (
    <div className="rounded-xl bg-hp-surface-strong p-4">
      <p className="text-xs uppercase tracking-[0.18em] text-hp-faint">{title}</p>
      <p className="mt-2 text-sm leading-6 text-hp-text-secondary">{body}</p>
    </div>
  );
}
