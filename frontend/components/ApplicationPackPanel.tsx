"use client";

import { CheckCircle2, ChevronDown, ChevronUp, Copy, Download, FileText, Loader2, RefreshCw } from "lucide-react";
import { useState } from "react";
import { getJobAssets, assetDownloadUrl, type ApplicationAsset } from "@/lib/api";
import { FormattedAssetContent } from "@/components/FormattedAssetContent";

const TAB_ORDER: ApplicationAsset["asset_type"][] = [
  "resume",
  "cover_letter",
  "linkedin_connection",
  "recruiter_dm",
  "referral_request",
  "hiring_manager_email",
];

const TAB_LABELS: Record<string, string> = {
  resume: "Resume",
  cover_letter: "Cover letter",
  linkedin_connection: "LinkedIn note",
  recruiter_dm: "Recruiter DM",
  referral_request: "Referral ask",
  hiring_manager_email: "Hiring manager email",
};

function latestAssetsByType(assets: ApplicationAsset[]): ApplicationAsset[] {
  const seen = new Set<string>();
  const result: ApplicationAsset[] = [];
  for (const asset of assets) {
    if (seen.has(asset.asset_type)) continue;
    seen.add(asset.asset_type);
    result.push(asset);
  }
  return TAB_ORDER.map((type) => result.find((asset) => asset.asset_type === type)).filter(Boolean) as ApplicationAsset[];
}

export function ApplicationPackPanel({
  jobId,
  company,
  role,
  onRegenerate,
  regenerating = false,
}: {
  jobId: string;
  company: string;
  role: string;
  onRegenerate?: () => void;
  regenerating?: boolean;
}) {
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [assets, setAssets] = useState<ApplicationAsset[] | null>(null);
  const [activeTab, setActiveTab] = useState<string>("resume");
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  async function toggle() {
    const next = !open;
    setOpen(next);
    if (next && !assets && !loading) {
      setLoading(true);
      setError(null);
      try {
        const loaded = latestAssetsByType(await getJobAssets(jobId));
        setAssets(loaded);
        if (loaded.length) setActiveTab(loaded[0].asset_type);
      } catch {
        setError("Could not load the application pack. Try again in a moment.");
      } finally {
        setLoading(false);
      }
    }
  }

  const activeAsset = assets?.find((asset) => asset.asset_type === activeTab) ?? assets?.[0];
  const hasPlaceholder = Boolean(
    assets?.some((asset) => asset.content.includes("Local LLM is not reachable yet")),
  );

  async function copyContent() {
    if (!activeAsset?.content) return;
    await navigator.clipboard.writeText(activeAsset.content);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 2000);
  }

  return (
    <div className="mt-4 rounded-2xl border border-emerald-400/20 bg-hp-success-soft/30">
      <button
        type="button"
        onClick={() => void toggle()}
        className="flex w-full items-center justify-between gap-3 px-4 py-3 text-left"
      >
        <span className="inline-flex items-center gap-2 text-sm font-semibold text-hp-text-secondary">
          <CheckCircle2 className="h-4 w-4 text-hp-success-text" />
          Application pack — {company}
        </span>
        {open ? <ChevronUp className="h-4 w-4 text-hp-muted" /> : <ChevronDown className="h-4 w-4 text-hp-muted" />}
      </button>

      {open ? (
        <div className="border-t border-hp-border px-4 py-4">
          <p className="mb-4 text-sm text-hp-muted">
            Tailored materials for <span className="font-medium text-hp-text">{role}</span>. Review, edit if needed, then use them when you apply.
          </p>

          {loading ? (
            <div className="flex items-center gap-2 text-sm text-hp-muted">
              <Loader2 className="h-4 w-4 animate-spin" />
              Loading prepared assets...
            </div>
          ) : null}

          {error ? <p className="text-sm text-red-600 dark:text-red-200">{error}</p> : null}

          {assets && assets.length > 0 ? (
            <>
              {hasPlaceholder ? (
                <div className="mb-4 rounded-xl border border-amber-400/30 bg-hp-warning-soft px-4 py-3 text-sm text-hp-warning-text">
                  <p>This pack used a placeholder because Ollama timed out. Regenerate to create real resume and outreach content with your local AI model.</p>
                  {onRegenerate ? (
                    <button
                      type="button"
                      onClick={onRegenerate}
                      disabled={regenerating}
                      className="hp-btn-primary mt-3 gap-2 px-4 py-2 text-xs"
                    >
                      {regenerating ? (
                        <>
                          <Loader2 className="h-3.5 w-3.5 animate-spin" />
                          Regenerating...
                        </>
                      ) : (
                        <>
                          <RefreshCw className="h-3.5 w-3.5" />
                          Regenerate with AI
                        </>
                      )}
                    </button>
                  ) : null}
                </div>
              ) : null}
              <div className="flex flex-wrap gap-2">
                {assets.map((asset) => (
                  <button
                    key={asset.id}
                    type="button"
                    onClick={() => setActiveTab(asset.asset_type)}
                    className={`rounded-full border px-3 py-1.5 text-xs font-medium transition ${
                      activeTab === asset.asset_type
                        ? "border-hp-accent/40 bg-hp-accent-soft text-hp-accent-text"
                        : "border-hp-border bg-hp-surface-strong text-hp-muted hover:text-hp-text-secondary"
                    }`}
                  >
                    {TAB_LABELS[asset.asset_type] ?? asset.asset_type}
                  </button>
                ))}
              </div>

              {activeAsset ? (
                <div className="mt-4 rounded-xl border border-hp-border bg-hp-surface-strong">
                  <div className="flex flex-wrap items-center justify-between gap-3 border-b border-hp-border px-4 py-3">
                    <p className="inline-flex items-center gap-2 text-sm font-medium text-hp-text">
                      <FileText className="h-4 w-4 text-hp-accent-text" />
                      {activeAsset.title}
                    </p>
                    <div className="flex flex-wrap gap-2">
                      <button type="button" onClick={() => void copyContent()} className="hp-btn-secondary gap-2 px-3 py-1.5 text-xs">
                        <Copy className="h-3.5 w-3.5" />
                        {copied ? "Copied" : "Copy"}
                      </button>
                      {activeAsset.file_path ? (
                        <a
                          href={assetDownloadUrl(activeAsset.id)}
                          target="_blank"
                          rel="noreferrer"
                          className="hp-btn-secondary gap-2 px-3 py-1.5 text-xs"
                        >
                          <Download className="h-3.5 w-3.5" />
                          Download PDF
                        </a>
                      ) : null}
                    </div>
                  </div>
                  <FormattedAssetContent content={activeAsset.content} />
                </div>
              ) : null}
            </>
          ) : !loading && !error ? (
            <p className="text-sm text-hp-muted">No prepared assets found for this job yet.</p>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}
