"use client";

import { ExternalLink, Sparkles, CheckCircle2, RefreshCw } from "lucide-react";
import { ApplicationPackPanel } from "@/components/ApplicationPackPanel";
import { CompanyOverviewPanel } from "@/components/CompanyOverviewPanel";
import { prepareApplication, waitForPreparedApplication } from "@/lib/api";
import { jobSourceLabel, type JobSourceStat } from "@/lib/jobSources";
import type { Job } from "@/lib/api";
import { useState } from "react";

export function JobSourcePanel({ sources }: { sources: JobSourceStat[] }) {
  const active = sources.filter((source) => source.job_count > 0);
  const configured = sources.length;

  return (
    <section className="rounded-[2rem] border border-hp-border bg-hp-surface p-6 backdrop-blur">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-semibold tracking-[-0.03em]">Job Board Coverage</h2>
          <p className="mt-1 text-sm text-hp-muted">
            HirePilot automatically searches {configured} sources for every user based on their parsed profile.
          </p>
        </div>
        <Sparkles className="h-5 w-5 shrink-0 text-hp-accent-text" />
      </div>
      <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {sources.map((source) => (
          <div key={source.id} className="rounded-2xl border border-hp-border bg-hp-surface-strong p-4">
            <div className="flex items-start justify-between gap-3">
              <div>
                <p className="font-medium text-hp-text">{source.label}</p>
                <p className="mt-1 text-xs text-hp-faint">{source.website}</p>
                <p className="mt-1 text-xs text-hp-accent-text/80">{source.category}</p>
              </div>
              <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${source.job_count > 0 ? "bg-hp-accent-soft text-hp-accent-text" : "bg-hp-surface text-hp-faint"}`}>
                {source.job_count}
              </span>
            </div>
          </div>
        ))}
      </div>
      {active.length > 0 ? (
        <p className="mt-4 text-sm text-hp-muted">
          Jobs found from: {active.map((source) => source.label).join(", ")}.
        </p>
      ) : (
        <p className="mt-4 text-sm text-hp-muted">No jobs indexed yet. Confirm your profile or run discovery to populate results.</p>
      )}
    </section>
  );
}

export function JobCard({ job, onPrepared }: { job: Job; onPrepared?: (jobId: string) => void }) {
  const [preparing, setPreparing] = useState(job.is_application_preparing ?? false);
  const [hasPlaceholder, setHasPlaceholder] = useState(job.application_has_placeholder ?? false);
  const [prepared, setPrepared] = useState(job.is_application_prepared ?? false);
  const [prepareMessage, setPrepareMessage] = useState<string | null>(null);
  const [prepareError, setPrepareError] = useState<string | null>(null);
  const [packVersion, setPackVersion] = useState(0);
  const sourceName = jobSourceLabel(job.source, job.ats_platform);
  const showPack = prepared || hasPlaceholder || job.is_application_prepared || job.application_has_placeholder;

  async function handlePrepare() {
    if (prepared && !hasPlaceholder) return;
    setPreparing(true);
    setPrepareMessage(null);
    setPrepareError(null);
    try {
      const result = await prepareApplication(job.id);
      if (result.status === "queued") {
        setPrepareMessage(
          hasPlaceholder
            ? "Regenerating with local AI. This usually takes 5–7 minutes — keep this tab open."
            : "Generating tailored resume, cover letter, and outreach. This usually takes 5–7 minutes...",
        );
        await waitForPreparedApplication(job.id);
      }
      setPrepared(true);
      setHasPlaceholder(false);
      setPreparing(false);
      setPackVersion((value) => value + 1);
      setPrepareMessage("Application pack ready. Expand “Application pack” below to review your resume, cover letter, and outreach.");
      onPrepared?.(job.id);
    } catch (exc) {
      setPreparing(false);
      setPrepareError(exc instanceof Error ? exc.message : "Could not prepare application.");
    }
  }

  return (
    <article id={`job-card-${job.id}`} className="rounded-3xl border border-hp-border bg-hp-surface-strong p-5">
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <p className="text-sm font-medium text-hp-accent-text">{job.company}</p>
            <span className="hp-badge-accent">via {sourceName}</span>
            {prepared && !hasPlaceholder ? (
              <span className="hp-badge-success">Prepared</span>
            ) : null}
            {hasPlaceholder ? <span className="hp-badge-warning">Needs regeneration</span> : null}
            {job.is_shortlisted ? (
              <span className="hp-badge-success">Excellent match</span>
            ) : job.match_score < 75 ? (
              <span className="hp-badge-warning">Low match</span>
            ) : null}
          </div>
          <h3 className="mt-1 text-xl font-semibold tracking-[-0.03em]">{job.role}</h3>
          <p className="mt-2 text-sm text-hp-muted">
            {job.location || "Location not listed"} · {job.work_mode || "Work mode unknown"}
          </p>
        </div>
        <span className="rounded-full bg-hp-accent px-4 py-2 text-sm font-semibold text-white">{job.match_score}%</span>
      </div>
      <div className="mt-4 grid gap-3 md:grid-cols-2">
        <p className="rounded-2xl border border-hp-border bg-hp-surface p-3 text-xs leading-5 text-hp-text-secondary">
          Found on: <span className="text-hp-text">{sourceName}</span>
        </p>
        <p className="rounded-2xl border border-hp-border bg-hp-surface p-3 text-xs leading-5 text-hp-text-secondary">
          Eligibility: <span className="text-hp-text">{job.eligibility_status}</span>
        </p>
      </div>
      <div className="mt-5 grid grid-cols-3 gap-3 text-xs text-hp-muted">
        <p>
          Technical <span className="text-hp-text">{job.technical_match}%</span>
        </p>
        <p>
          Expected <span className="text-hp-text">{job.expected_salary_lpa ? `${job.expected_salary_lpa} LPA` : "Verify"}</span>
        </p>
        <p>
          Interview <span className="text-hp-text">{job.interview_probability}%</span>
        </p>
      </div>
      <CompanyOverviewPanel jobId={job.id} company={job.company} />
      {showPack ? (
        <ApplicationPackPanel
          key={packVersion}
          jobId={job.id}
          company={job.company}
          role={job.role}
          onRegenerate={() => void handlePrepare()}
          regenerating={preparing}
        />
      ) : null}
      <div className="mt-5 flex flex-wrap gap-3">
        <a href={job.official_apply_url || job.url} target="_blank" rel="noreferrer" className="hp-btn-secondary gap-2">
          View on {sourceName}
          <ExternalLink className="h-4 w-4" />
        </a>
        <button
          type="button"
          onClick={() => void handlePrepare()}
          disabled={preparing || (prepared && !hasPlaceholder)}
          className={prepared && !hasPlaceholder ? "hp-btn-secondary gap-2" : "hp-btn-primary gap-2"}
        >
          {preparing ? (
            <>Preparing...</>
          ) : hasPlaceholder ? (
            <>
              <RefreshCw className="h-4 w-4" />
              Regenerate with AI
            </>
          ) : prepared ? (
            <>
              <CheckCircle2 className="h-4 w-4" />
              Prepared
            </>
          ) : (
            "Prepare application"
          )}
        </button>
      </div>
      {prepareMessage ? <p className="mt-3 text-sm text-hp-accent-text">{prepareMessage}</p> : null}
      {prepareError ? (
        <p className="mt-3 rounded-2xl border border-red-400/30 bg-red-500/10 p-3 text-sm text-red-600 dark:text-red-200">{prepareError}</p>
      ) : null}
    </article>
  );
}
