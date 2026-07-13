import { CheckCircle2, MessageSquare, Sparkles, Target } from "lucide-react";
import { JobDiscoverySection } from "@/components/JobDiscoverySection";
import { JobSourcePanel } from "@/components/JobBoardPanel";
import { OnboardingClient } from "@/components/OnboardingClient";
import { ResetOnboardingButton } from "@/components/ResetOnboardingButton";
import { ThemeToggle } from "@/components/ThemeToggle";
import { getJobs, getMorningBriefing, getProfile } from "@/lib/api";

const kanban = ["Wishlist", "Applying", "Applied", "HR Round", "Technical Round", "Manager Round", "Offer", "Rejected", "Joined"];

export default async function Dashboard({
  searchParams,
}: {
  searchParams?: Promise<{ onboarding?: string }>;
}) {
  const profile = await getProfile();
  const params = searchParams ? await searchParams : undefined;
  const forceOnboarding = params?.onboarding === "1";
  if (forceOnboarding) {
    return <OnboardingClient mode="update" />;
  }
  if (profile && !profile.confirmed) {
    return <OnboardingClient mode="new" />;
  }
  const [jobs, briefing] = await Promise.all([getJobs(), getMorningBriefing()]);
  const topJob = jobs[0];

  return (
    <main className="hp-page">
      <nav className="hp-nav">
        <div className="flex items-center gap-4">
          <div>
            <div className="flex items-center gap-2">
              <a
                href="https://siliconroots.github.io"
                target="_blank"
                rel="noopener noreferrer"
                className="text-sm font-semibold tracking-[-0.02em] hover:text-hp-accent"
              >
                SiliconRoots
              </a>
              <span className="text-xs text-hp-muted">/</span>
              <span className="text-sm font-semibold tracking-[-0.02em]">HirePilot</span>
            </div>
            <p className="text-xs text-hp-muted">Your Personal AI Career Engineer</p>
          </div>
          <div className="hidden lg:flex items-center gap-3 border-l border-hp-border pl-4 text-xs">
            <a href="https://siliconroots.github.io" className="text-hp-muted hover:text-hp-text">Ecosystem Home</a>
            <span className="text-hp-border">|</span>
            <a
              href="https://github.com/siliconroots/stackpilot"
              target="_blank"
              rel="noopener noreferrer"
              className="text-hp-muted hover:text-hp-text"
            >
              StackPilot
            </a>
          </div>
        </div>
        <div className="flex items-center gap-3 text-sm text-hp-text-secondary">
          <ResetOnboardingButton />
          <ThemeToggle />
          <span className="hidden md:inline">Manual approval enforced</span>
        </div>
      </nav>

      <header className="mb-10 grid gap-8 lg:grid-cols-[1.25fr_0.75fr]">
        <div className="rounded-[2rem] border border-hp-border bg-hp-surface p-8 shadow-2xl shadow-hp backdrop-blur">
          <p className="mb-5 inline-flex rounded-full border border-blue-400/20 bg-blue-400/10 px-4 py-2 text-sm font-medium text-hp-accent-text">
            Local AI Career Operating System
          </p>
          <h1 className="max-w-4xl text-5xl font-semibold tracking-[-0.06em] text-hp-text">
            {briefing.greeting}
          </h1>
          <p className="mt-5 max-w-3xl text-xl leading-8 text-hp-text-secondary">
            {briefing.excellent_matches > 0 ? (
              <>
                I analyzed {briefing.jobs_analyzed} jobs and found {briefing.new_jobs} new roles. {briefing.excellent_matches} are excellent matches, including {briefing.dream_companies} dream-company opportunities.
              </>
            ) : jobs.length > 0 ? (
              <>
                I analyzed {briefing.jobs_analyzed} jobs and found {briefing.new_jobs} new roles. None crossed the excellent-match bar yet — your closest fit is {jobs[0].company} ({jobs[0].role}) at {jobs[0].match_score}%.
              </>
            ) : (
              <>
                I analyzed {briefing.jobs_analyzed} jobs and found {briefing.new_jobs} new roles. Run discovery to start building your shortlist.
              </>
            )}
          </p>
          {briefing.recommended_job ? (
            <div className="mt-7 rounded-3xl border border-hp-accent/20 bg-hp-accent-soft p-6">
              <p className="text-sm font-medium text-hp-accent-text">Recommended first application</p>
              <h2 className="mt-2 text-3xl font-semibold tracking-[-0.04em]">{briefing.recommended_job.company}</h2>
              <p className="mt-1 text-lg text-hp-text-secondary">{briefing.recommended_job.role} · {briefing.recommended_job.match_score}% Match</p>
              <p className="mt-4 text-sm leading-6 text-hp-text-secondary">{briefing.recommendation_reason}</p>
              <div className="mt-5 grid gap-3 md:grid-cols-2">
                {briefing.fit_reasons.map((reason) => (
                  <p key={reason} className="rounded-2xl bg-hp-surface-strong p-4 text-sm leading-6 text-hp-text-secondary">• {reason}</p>
                ))}
              </div>
              <div className="mt-5 grid gap-3 md:grid-cols-2">
                <p className="rounded-2xl border border-hp-border bg-hp-surface p-4 text-sm text-hp-text-secondary">
                  Estimated interview probability: <span className="font-semibold text-hp-text">{briefing.interview_probability ?? "N/A"}%</span>
                </p>
                <p className="rounded-2xl border border-hp-border bg-hp-surface p-4 text-sm text-hp-text-secondary">
                  Estimated salary: <span className="font-semibold text-hp-text">{briefing.estimated_salary ?? "Verify with recruiter"}</span>
                </p>
              </div>
              <p className="mt-4 text-sm font-medium text-hp-accent-text">
                {briefing.prepared_assets_ready ? "I have already prepared the tailored resume, cover letter, outreach, interview prep, and company intelligence." : "I can prepare the tailored resume and application pack when you run the morning automation."}
              </p>
              <p className="mt-2 text-sm font-semibold text-hp-text">Recommended action: {briefing.recommended_action}</p>
            </div>
          ) : (
            <div className="mt-7 rounded-3xl border border-hp-border bg-hp-surface-strong p-6 text-hp-text-secondary">
              {briefing.recommendation_reason}
            </div>
          )}
          <div className="mt-6 grid gap-3 md:grid-cols-3">
            {briefing.next_actions.map((action) => (
              <p key={action} className="rounded-2xl bg-hp-surface-strong p-4 text-sm leading-6 text-hp-text-secondary">{action}</p>
            ))}
          </div>
        </div>
        <div className="rounded-[2rem] border border-hp-border bg-hp-surface p-6 shadow-2xl shadow-hp backdrop-blur">
          <p className="text-sm text-hp-muted">Today at a glance</p>
          <div className="mt-5 flex items-end gap-3">
            <p className="text-7xl font-semibold tracking-[-0.08em]">{briefing.excellent_matches}</p>
            <p className="pb-3 text-sm text-hp-muted">excellent matches</p>
          </div>
          <div className="mt-6 space-y-3 text-sm text-hp-text-secondary">
            <p className="flex justify-between rounded-2xl bg-hp-surface-strong p-4"><span>Recruiter opportunities</span><span>{briefing.recruiter_opportunities}</span></p>
            <p className="flex justify-between rounded-2xl bg-hp-surface-strong p-4"><span>Interview reminders</span><span>{briefing.interview_reminders}</span></p>
            <p className="flex justify-between rounded-2xl bg-hp-surface-strong p-4"><span>Follow-ups due today</span><span>{briefing.followups_due_today}</span></p>
          </div>
          <p className="mt-5 text-sm leading-6 text-hp-muted">
            Your only manual job is review. HirePilot prepares everything and pauses before submission.
          </p>
        </div>
      </header>

      <section className="mt-10">
        <JobSourcePanel sources={briefing.job_source_stats.length ? briefing.job_source_stats : briefing.configured_sources.map((source) => ({ ...source, job_count: 0 }))} />
      </section>

      <section className="mt-10 grid gap-6 lg:grid-cols-[0.85fr_1.15fr]">
        <div className="rounded-[2rem] border border-hp-border bg-hp-surface p-6 backdrop-blur">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold tracking-[-0.03em]">Already Done For You</h2>
            <CheckCircle2 className="h-5 w-5 text-hp-accent-text" />
          </div>
          <div className="mt-5 space-y-3">
            {briefing.already_done.length ? briefing.already_done.map((item) => (
              <p key={item} className="rounded-2xl bg-hp-surface-strong p-4 text-sm text-hp-text-secondary">✓ {item}</p>
            )) : <p className="text-sm text-hp-muted">No prepared application pack yet.</p>}
          </div>
        </div>
        <div className="rounded-[2rem] border border-hp-border bg-hp-surface p-6 backdrop-blur">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold tracking-[-0.03em]">AI Observations</h2>
            <Sparkles className="h-5 w-5 text-hp-accent-text" />
          </div>
          <div className="mt-5 grid gap-3 md:grid-cols-2">
            {briefing.ai_insights.map((insight) => (
              <p key={insight} className="rounded-2xl bg-hp-surface-strong p-4 text-sm leading-6 text-hp-text-secondary">{insight}</p>
            ))}
          </div>
        </div>
      </section>

      <section className="mt-10 grid gap-6 lg:grid-cols-[1fr_1fr]">
        <div className="rounded-[2rem] border border-hp-border bg-hp-surface p-6 backdrop-blur">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold tracking-[-0.03em]">Career Command Center</h2>
            <Target className="h-5 w-5 text-hp-accent-text" />
          </div>
          <div className="mt-5 space-y-3">
            {Object.entries(briefing.command_center).map(([question, answer]) => (
              <div key={question} className="rounded-2xl bg-hp-surface-strong p-4">
                <p className="text-sm font-medium text-hp-accent-text">{question}</p>
                <p className="mt-2 text-sm leading-6 text-hp-text-secondary">{answer}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-[2rem] border border-hp-border bg-hp-surface p-6 backdrop-blur">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold tracking-[-0.03em]">Evidence Engine</h2>
            <CheckCircle2 className="h-5 w-5 text-hp-accent-text" />
          </div>
          <div className="mt-5 space-y-3">
            {briefing.evidence_report.map((item) => (
              <div key={item.requirement} className="rounded-2xl bg-hp-surface-strong p-4">
                <div className="flex items-center justify-between gap-4">
                  <p className="text-sm font-semibold text-hp-text">{item.requirement}</p>
                  <p className="text-sm font-semibold text-hp-accent-text">{item.confidence}%</p>
                </div>
                <p className="mt-2 text-sm leading-6 text-hp-text-secondary">{item.evidence}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <JobDiscoverySection initialJobs={jobs} />

      <section className="mt-10 rounded-[2rem] border border-hp-border bg-hp-surface p-7 backdrop-blur">
        <div className="mb-6 flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-semibold tracking-[-0.04em]">Application Pipeline</h2>
            <p className="mt-1 text-sm text-hp-muted">A premium Kanban view for every opportunity from wishlist to joined.</p>
          </div>
          <MessageSquare className="h-5 w-5 text-hp-accent-text" />
        </div>
        <div className="grid gap-3 md:grid-cols-3 lg:grid-cols-9">
          {kanban.map((stage, index) => (
            <div key={stage} className="min-h-28 rounded-2xl border border-hp-border bg-hp-surface-strong p-3">
              <p className="text-xs font-medium text-hp-muted">{stage}</p>
              {index === 0 && topJob ? (
                <div className="mt-3 rounded-xl bg-hp-surface-strong p-3">
                  <p className="text-xs text-hp-accent-text">{topJob.company}</p>
                  <p className="mt-1 text-sm font-medium leading-5">{topJob.role}</p>
                </div>
              ) : null}
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
