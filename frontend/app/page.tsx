import {
  ArrowRight,
  BookOpen,
  Building2,
  CheckCircle2,
  FileText,
  MessageCircle,
  Sparkles,
  Target,
} from "lucide-react";
import { JobDiscoverySection } from "@/components/JobDiscoverySection";
import { OnboardingClient } from "@/components/OnboardingClient";
import { AppNav } from "@/components/shell/AppNav";
import { Badge } from "@/components/ui/Badge";
import { Card } from "@/components/ui/Card";
import { Panel } from "@/design-system";
import { getJobs, getMorningBriefing, getProfile, getStats } from "@/lib/api";

const journeyStages = [
  { id: "wishlist", label: "Considering" },
  { id: "applying", label: "Preparing" },
  { id: "applied", label: "Applied" },
  { id: "interview", label: "Interviewing" },
  { id: "offer", label: "Offer" },
];

function timeGreeting(name: string | null | undefined): string {
  const hour = new Date().getHours();
  const first = (name || "there").split(" ")[0];
  if (hour < 12) return `Good morning, ${first}`;
  if (hour < 17) return `Good afternoon, ${first}`;
  return `Good evening, ${first}`;
}

const preparedChecklist = [
  { key: "resume", label: "Resume", icon: FileText },
  { key: "cover", label: "Cover Letter", icon: FileText },
  { key: "company", label: "Company Research", icon: Building2 },
  { key: "interview", label: "Interview Questions", icon: MessageCircle },
  { key: "star", label: "STAR Stories", icon: BookOpen },
];

export default async function Dashboard({
  searchParams,
}: {
  searchParams?: Promise<{ onboarding?: string }>;
}) {
  const profile = await getProfile();
  const params = searchParams ? await searchParams : undefined;
  if (params?.onboarding === "1") return <OnboardingClient mode="update" />;
  if (profile && !profile.confirmed) return <OnboardingClient mode="new" />;

  const [jobs, briefing, stats] = await Promise.all([getJobs(), getMorningBriefing(), getStats()]);
  const topJob = briefing.recommended_job || jobs[0] || null;
  const nameFromBriefing = briefing.greeting.match(/,\s*([A-Za-z]+)/)?.[1] ?? null;
  const greeting = timeGreeting(profile?.name || nameFromBriefing);
  const worthAttention = briefing.excellent_matches || jobs.filter((j) => j.is_shortlisted).length;
  const sourcesActive = (briefing.job_source_stats.length
    ? briefing.job_source_stats
    : briefing.configured_sources
  ).filter((s) => ("job_count" in s ? (s as { job_count: number }).job_count > 0 : true)).length;

  const aiSummary =
    briefing.jobs_analyzed > 0
      ? `While you were away I analyzed ${briefing.jobs_analyzed} jobs${briefing.new_jobs ? ` and found ${briefing.new_jobs} new roles` : ""}. ${
          worthAttention > 0
            ? `${worthAttention} ${worthAttention === 1 ? "is" : "are"} worth your attention.`
            : "None crossed your bar yet — I can keep searching."
        }`
      : "I'm ready when you are. Upload or refresh your resume and I'll start discovering roles that fit you.";

  return (
    <main className="hp-page max-w-5xl">
      <AppNav />

      {/* AI conversation hero — ChatGPT-like briefing */}
      <section className="mb-8">
        <div className="mb-4 flex items-center gap-2">
          <span className="flex h-9 w-9 items-center justify-center rounded-full bg-accent/15 text-accent-light ring-1 ring-accent/25">
            <Sparkles className="h-4 w-4" />
          </span>
          <div>
            <p className="text-sm font-medium text-foreground">Your AI Career Engineer</p>
            <p className="text-xs text-muted">Working locally · Always pauses before you apply</p>
          </div>
        </div>

        <Card padding="lg" className="shadow-hp" glow>
          <p className="text-3xl font-semibold tracking-tight text-foreground sm:text-4xl">
            {greeting}{" "}
            <span aria-hidden className="inline-block">
              👋
            </span>
          </p>

          <p className="mt-5 max-w-2xl text-lg leading-8 text-muted">{aiSummary}</p>

          {topJob ? (
            <div className="mt-8 rounded-2xl border border-accent/25 bg-accent/5 p-5 sm:p-6">
              <p className="text-sm font-medium text-accent-light">The best opportunity today is</p>
              <h2 className="mt-2 text-2xl font-semibold tracking-tight text-foreground sm:text-3xl">
                {topJob.role}
              </h2>
              <p className="mt-1 text-lg text-muted">
                {topJob.company}
                <span className="mx-2 text-subtle">·</span>
                <span className="font-semibold text-accent-light">{topJob.match_score}% Match</span>
              </p>
              <p className="mt-4 text-sm leading-6 text-muted">{briefing.recommendation_reason}</p>

              {briefing.prepared_assets_ready || briefing.already_done.length > 0 ? (
                <div className="mt-6">
                  <p className="mb-3 text-sm font-semibold text-foreground">Already prepared</p>
                  <ul className="grid gap-2 sm:grid-cols-2">
                    {(briefing.already_done.length
                      ? briefing.already_done.map((item) => item.replace(/^✓\s*/, ""))
                      : preparedChecklist.map((item) => item.label)
                    ).map((label) => (
                      <li
                        key={label}
                        className="flex items-center gap-2 rounded-xl bg-[var(--color-surface-raised)]/80 px-3 py-2.5 text-sm text-muted"
                      >
                        <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
                        <span>{label}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ) : null}

              <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-subtle">Recommended action</p>
                  <p className="mt-1 text-base font-semibold text-foreground">
                    {briefing.recommended_action || "Review Application"}
                  </p>
                </div>
                <a
                  href={topJob ? `#job-card-${topJob.id}` : "#opportunities"}
                  className="btn-primary inline-flex items-center justify-center gap-2 rounded-xl px-5 py-3"
                >
                  Review Application
                  <ArrowRight className="h-4 w-4" />
                </a>
              </div>
            </div>
          ) : (
            <div className="mt-8 rounded-2xl border border-dashed border-surface-border bg-[var(--color-surface-overlay)] p-6">
              <p className="text-sm leading-6 text-muted">
                I don&apos;t have a top pick yet. Confirm your preferences below and I&apos;ll keep searching in the background.
              </p>
            </div>
          )}
        </Card>
      </section>

      {/* What should I do next? */}
      <section className="mb-8 grid gap-4 md:grid-cols-3">
        {(briefing.next_actions.length
          ? briefing.next_actions.slice(0, 3)
          : [
              "Review the prepared application pack",
              "Tell me if the salary range looks right",
              "Ask me to prep interview answers",
            ]
        ).map((action, i) => (
          <Panel key={action} padding="sm" className="!p-4">
            <p className="text-xs font-semibold uppercase tracking-wider text-accent-light">Next step {i + 1}</p>
            <p className="mt-2 text-sm leading-6 text-foreground">{action}</p>
          </Panel>
        ))}
      </section>

      {/* AI Insights + Ask me */}
      <section className="mb-8 grid gap-6 lg:grid-cols-2">
        <Panel>
          <div className="mb-4 flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-accent-light" />
            <h2 className="text-lg font-semibold tracking-tight">AI Insights</h2>
          </div>
          <p className="mb-4 text-sm text-muted">
            What I noticed while researching roles for you
            {sourcesActive > 0 ? ` across ${sourcesActive}+ boards` : ""}.
          </p>
          <div className="space-y-2">
            {(briefing.ai_insights.length
              ? briefing.ai_insights
              : ["Once discovery finishes, I'll share patterns in your shortlist here."]
            ).map((insight) => (
              <p
                key={insight}
                className="rounded-xl border border-surface-border bg-[var(--color-surface-overlay)] p-3 text-sm leading-6 text-muted"
              >
                {insight}
              </p>
            ))}
          </div>
        </Panel>

        <Panel>
          <div className="mb-4 flex items-center gap-2">
            <Target className="h-5 w-5 text-accent-light" />
            <h2 className="text-lg font-semibold tracking-tight">Ask me anything</h2>
          </div>
          <p className="mb-4 text-sm text-muted">I already thought through today&apos;s decisions for you.</p>
          <div className="space-y-3">
            {Object.entries(briefing.command_center).map(([question, answer]) => (
              <div key={question} className="rounded-xl border border-surface-border bg-[var(--color-surface-overlay)] p-4">
                <p className="text-sm font-medium text-accent-light">{question}</p>
                <p className="mt-2 text-sm leading-6 text-muted">{answer}</p>
              </div>
            ))}
          </div>
        </Panel>
      </section>

      {/* Why this role fits — evidence, human framing */}
      {briefing.evidence_report.length > 0 && topJob ? (
        <section className="mb-8">
          <Panel>
            <div className="mb-2 flex flex-wrap items-center gap-2">
              <h2 className="text-lg font-semibold tracking-tight">Why you&apos;re a strong fit</h2>
              <Badge variant="info">From your resume</Badge>
            </div>
            <p className="mb-4 text-sm text-muted">
              Every claim below comes from your uploaded resume — I never invent experience.
            </p>
            <div className="space-y-3">
              {briefing.evidence_report.map((item) => (
                <div key={item.requirement} className="rounded-xl bg-[var(--color-surface-overlay)] p-4">
                  <div className="flex items-center justify-between gap-3">
                    <p className="text-sm font-semibold text-foreground">{item.requirement}</p>
                    <span className="text-sm font-semibold text-accent-light">{item.confidence}% confident</span>
                  </div>
                  <p className="mt-2 text-sm leading-6 text-muted">{item.evidence}</p>
                </div>
              ))}
            </div>
          </Panel>
        </section>
      ) : null}

      {/* Learning — human */}
      <section className="mb-8">
        <Panel>
          <div className="mb-3 flex items-center gap-2">
            <BookOpen className="h-5 w-5 text-accent-light" />
            <h2 className="text-lg font-semibold tracking-tight">Something worth learning</h2>
          </div>
          <p className="text-sm leading-6 text-muted">
            {briefing.command_center["What should I learn this week?"] ||
              "After I scan more roles, I&apos;ll suggest one skill that would unlock better matches."}
          </p>
          <p className="mt-3 text-sm font-medium text-accent-light">
            Suggested next: set aside 45 minutes this week if this skill shows up in your shortlist.
          </p>
        </Panel>
      </section>

      {/* Opportunities — not "Job Board Coverage" analytics */}
      <section id="opportunities" className="mb-8">
        <div className="mb-4">
          <h2 className="text-2xl font-semibold tracking-tight">Roles worth your attention</h2>
          <p className="mt-1 text-sm text-muted">
            I ranked these for you. Open any card to review what I&apos;ve already prepared.
          </p>
        </div>
        <JobDiscoverySection initialJobs={jobs} />
      </section>

      {/* Career Journey — not pipeline analytics */}
      <section className="mb-4">
        <Panel padding="lg">
          <div className="mb-2 flex items-center justify-between gap-3">
            <div>
              <h2 className="text-xl font-semibold tracking-tight">Your Career Journey</h2>
              <p className="mt-1 text-sm text-muted">
                Where each opportunity stands — I prepare materials; you decide when to apply.
              </p>
            </div>
            <Badge variant="info">{stats.applications_this_week} this week</Badge>
          </div>
          <div className="mt-6 grid gap-3 sm:grid-cols-5">
            {journeyStages.map((stage, index) => {
              const count =
                stage.id === "wishlist"
                  ? stats.wishlist
                  : stage.id === "applied"
                    ? stats.applied
                    : stage.id === "interview"
                      ? stats.interview
                      : stage.id === "offer"
                        ? stats.offer
                        : Math.max(0, stats.applications_this_week - stats.applied);
              const showJob = index === 0 && topJob;
              return (
                <div
                  key={stage.id}
                  className="min-h-28 rounded-2xl border border-surface-border bg-[var(--color-surface-overlay)] p-3"
                >
                  <p className="text-xs font-medium text-subtle">
                    {stage.label}
                    {count > 0 ? ` · ${count}` : ""}
                  </p>
                  {showJob ? (
                    <div className="mt-3 rounded-xl border border-accent/20 bg-accent/10 p-3">
                      <p className="text-xs text-accent-light">{topJob.company}</p>
                      <p className="mt-1 text-sm font-medium leading-5 text-foreground">{topJob.role}</p>
                      <p className="mt-2 text-xs text-muted">Next: review what I prepared</p>
                    </div>
                  ) : (
                    <p className="mt-4 text-xs text-subtle">Nothing here yet</p>
                  )}
                </div>
              );
            })}
          </div>
          <p className="mt-5 text-sm text-muted">
            Resume strength across your shortlist sits around{" "}
            <span className="font-semibold text-foreground">
              {Math.round(stats.average_match_score || briefing.interview_probability || 0) || "—"}%
            </span>
            . I&apos;ll keep refining as you decide which roles to pursue.
          </p>
        </Panel>
      </section>
    </main>
  );
}
