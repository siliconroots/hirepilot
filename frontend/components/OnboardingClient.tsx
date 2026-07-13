"use client";

import { useEffect, useState } from "react";
import { ArrowRight, Loader2, Sparkles, UploadCloud, FileText } from "lucide-react";
import { confirmProfile, getLocationCatalog, getProfile, ParsedResume, runSearch, uploadResume } from "@/lib/api";
import { LocationPreferencesFields, type LocationPreferencesValue } from "@/components/LocationPreferencesFields";
import { SearchKeywordsField, initSearchKeywords } from "@/components/SearchKeywordsField";
import { ThemeToggle } from "@/components/ThemeToggle";
import { DISCOVERY_SOURCE_NAMES } from "@/lib/jobSources";
import type { LocationCatalog } from "@/lib/locations";

type Stage = "welcome" | "uploading" | "confirming" | "discovering" | "done";

type ProfileForm = {
  name: string;
  professional_title: string;
  years_experience: string;
  expected_ctc_lpa: string;
  target_ctc_lpa: string;
  target_roles: string;
  skills: string;
};

const STEPS = [
  { id: "upload", label: "Upload resume" },
  { id: "review", label: "Review profile" },
  { id: "discover", label: "Discover jobs" },
  { id: "dashboard", label: "Open dashboard" },
] as const;

function profileToForm(profile: Record<string, any>): ProfileForm {
  const expected = profile.expected_ctc_lpa;
  const target = profile.target_ctc_lpa ?? (expected != null ? expected + 8 : null);
  return {
    name: profile.name || "",
    professional_title: profile.professional_title || "",
    years_experience: profile.years_experience != null ? String(profile.years_experience) : "",
    expected_ctc_lpa: expected != null ? String(expected) : "",
    target_ctc_lpa: target != null ? String(target) : "",
    target_roles: (profile.target_roles || []).join(", "),
    skills: (profile.skills || []).join(", "),
  };
}

function splitList(value: string): string[] {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

function parseOptionalNumber(value: string): number | null {
  const trimmed = value.trim();
  if (!trimmed) return null;
  const parsed = Number(trimmed);
  return Number.isFinite(parsed) ? parsed : null;
}

function defaultLocationPrefs(profile: Record<string, any>): LocationPreferencesValue {
  const home = profile.home_country || "India";
  return {
    home_country: home,
    preferred_countries: profile.preferred_countries?.length ? profile.preferred_countries : [home],
    preferred_cities: profile.preferred_cities || profile.preferred_locations || [],
    preferred_work_mode: profile.preferred_work_mode || ["Remote", "Hybrid"],
    remote_only: profile.remote_only || false,
    include_global_remote: profile.include_global_remote ?? true,
  };
}

function stepIndex(stage: Stage): number {
  if (stage === "welcome" || stage === "uploading") return 0;
  if (stage === "confirming") return 1;
  if (stage === "discovering") return 2;
  return 3;
}

function profileFromExisting(profile: Awaited<ReturnType<typeof getProfile>>): ParsedResume | null {
  if (!profile) return null;
  return {
    resume_id: "",
    filename: "Current profile",
    parsed_text_preview: profile.summary || "",
    profile: {
      name: profile.name,
      professional_title: profile.professional_title,
      years_experience: profile.years_experience,
      expected_ctc_lpa: profile.expected_ctc_lpa,
      target_ctc_lpa: profile.target_ctc_lpa,
      target_roles: profile.target_roles,
      skills: profile.skills,
      summary: profile.summary,
      home_country: profile.home_country,
      preferred_countries: profile.preferred_countries,
      preferred_cities: profile.preferred_cities,
      preferred_locations: profile.preferred_locations,
      preferred_work_mode: profile.preferred_work_mode,
      remote_only: profile.remote_only,
      include_global_remote: profile.include_global_remote,
      search_keywords: profile.search_keywords,
      suggested_search_keywords: profile.suggested_search_keywords,
    },
    graph: { nodes: [], edges: [] },
  };
}

export function OnboardingClient({ mode = "new" }: { mode?: "new" | "update" }) {
  const [stage, setStage] = useState<Stage>("welcome");
  const [parsed, setParsed] = useState<ParsedResume | null>(null);
  const [form, setForm] = useState<ProfileForm | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [confirming, setConfirming] = useState(false);
  const [discoveryNote, setDiscoveryNote] = useState<string | null>(null);
  const [catalog, setCatalog] = useState<LocationCatalog | null>(null);
  const [locationPrefs, setLocationPrefs] = useState<LocationPreferencesValue | null>(null);
  const [searchKeywords, setSearchKeywords] = useState<string[]>([]);
  const [suggestedKeywords, setSuggestedKeywords] = useState<string[]>([]);

  function applyKeywordState(profile: Record<string, any>) {
    const { suggested, selected } = initSearchKeywords(profile);
    setSuggestedKeywords(suggested);
    setSearchKeywords(selected);
  }

  useEffect(() => {
    void getLocationCatalog().then(setCatalog);
  }, []);

  useEffect(() => {
    if (mode !== "update") return;
    void getProfile().then((profile) => {
      if (!profile) return;
      const existing = profileFromExisting(profile);
      if (!existing) return;
      setParsed(existing);
      setForm(profileToForm(existing.profile));
      setLocationPrefs(defaultLocationPrefs(existing.profile));
      applyKeywordState(existing.profile);
      setStage("confirming");
    });
  }, [mode]);

  function updateForm<K extends keyof ProfileForm>(key: K, value: ProfileForm[K]) {
    setForm((current) => (current ? { ...current, [key]: value } : current));
  }

  async function handleFile(file: File | undefined) {
    if (!file) return;
    setError(null);
    setStage("uploading");
    try {
      const response = await uploadResume(file);
      setParsed(response);
      setForm(profileToForm(response.profile));
      setLocationPrefs(defaultLocationPrefs(response.profile));
      applyKeywordState(response.profile);
      setStage("confirming");
    } catch (exc) {
      setError(exc instanceof Error ? exc.message : "Resume parsing failed.");
      setStage("welcome");
    }
  }

  async function handleConfirm() {
    if (!parsed || !form || !locationPrefs) return;
    setError(null);

    const expectedCtc = parseOptionalNumber(form.expected_ctc_lpa);
    const targetCtc = parseOptionalNumber(form.target_ctc_lpa);
    if (form.expected_ctc_lpa.trim() && expectedCtc == null) {
      setError("Expected salary minimum must be a valid number.");
      return;
    }
    if (form.target_ctc_lpa.trim() && targetCtc == null) {
      setError("Expected salary maximum must be a valid number.");
      return;
    }
    if (expectedCtc != null && targetCtc != null && targetCtc < expectedCtc) {
      setError("Maximum salary must be greater than or equal to minimum salary.");
      return;
    }
    if (searchKeywords.length === 0) {
      setError("Select at least one job search keyword.");
      return;
    }

    setConfirming(true);
    try {
      await confirmProfile({
        resume_id: parsed.resume_id || null,
        name: form.name.trim() || parsed.profile.name || "HirePilot User",
        professional_title: form.professional_title.trim() || null,
        years_experience: parseOptionalNumber(form.years_experience),
        expected_ctc_lpa: expectedCtc,
        target_ctc_lpa: targetCtc,
        target_roles: splitList(form.target_roles),
        skills: splitList(form.skills),
        summary: parsed.profile.summary,
        preferred_locations: locationPrefs.preferred_cities,
        preferred_work_mode: locationPrefs.preferred_work_mode,
        home_country: locationPrefs.home_country,
        preferred_countries: locationPrefs.preferred_countries,
        preferred_cities: locationPrefs.preferred_cities,
        remote_only: locationPrefs.remote_only,
        include_global_remote: locationPrefs.include_global_remote,
        search_keywords: searchKeywords,
        suggested_search_keywords: suggestedKeywords,
      });
      setStage("discovering");
      setDiscoveryNote("Profile saved. Searching LinkedIn, Naukri, Indeed, Greenhouse, and other boards...");
      try {
        const result = await runSearch();
        if (result.status === "queued") {
          setDiscoveryNote("Discovery started in the background. Opening your dashboard...");
        } else {
          setDiscoveryNote("Discovery complete. Opening your dashboard...");
        }
      } catch {
        setDiscoveryNote("Profile saved. Background discovery is still running — opening your dashboard...");
      }
      setStage("done");
      window.setTimeout(() => {
        window.location.href = "/";
      }, 1200);
    } catch (exc) {
      setError(exc instanceof Error ? exc.message : "Profile confirmation failed.");
    } finally {
      setConfirming(false);
    }
  }

  const currentStep = stepIndex(stage);

  return (
    <main className="hp-page max-w-6xl">
      <div className="mb-6 flex justify-end">
        <ThemeToggle />
      </div>
      <section className="w-full rounded-[2.5rem] border border-hp-border bg-hp-surface p-6 shadow-2xl shadow-hp backdrop-blur lg:p-10">
        <div className="mb-8 inline-flex items-center gap-2 rounded-full border border-blue-400/20 bg-blue-400/10 px-4 py-2 text-sm font-medium text-hp-accent-text">
          <Sparkles className="h-4 w-4" />
          SiliconRoots HirePilot
        </div>

        <StepIndicator currentStep={currentStep} />

        {stage === "welcome" || stage === "uploading" ? (
          <div className="grid gap-10 lg:grid-cols-[1fr_0.9fr] lg:items-center">
            <div>
              <p className="text-sm font-medium text-hp-accent-text">Step 1 of 4</p>
              <h1 className="mt-3 max-w-3xl text-5xl font-semibold tracking-[-0.06em] text-hp-text lg:text-6xl">
                Upload your resume to begin.
              </h1>
              <p className="mt-6 max-w-2xl text-lg leading-8 text-hp-text-secondary">
                HirePilot will parse your profile, then automatically search LinkedIn, Naukri, Indeed, Greenhouse, Lever, Ashby, and remote job boards for matching roles.
              </p>
            </div>

            <label
              onDragOver={(event) => event.preventDefault()}
              onDrop={(event) => {
                event.preventDefault();
                void handleFile(event.dataTransfer.files?.[0]);
              }}
              className="group flex min-h-80 cursor-pointer flex-col items-center justify-center rounded-[2rem] border border-dashed border-blue-300/30 bg-hp-surface-strong p-8 text-center transition hover:border-blue-300/70 hover:bg-blue-500/10"
            >
              {stage === "uploading" ? (
                <Loader2 className="h-12 w-12 animate-spin text-hp-accent-text" />
              ) : (
                <UploadCloud className="h-14 w-14 text-hp-accent-text transition group-hover:scale-110" />
              )}
              <p className="mt-6 text-2xl font-semibold tracking-[-0.04em] text-hp-text">
                {stage === "uploading" ? "Parsing your career story..." : "Drop your resume here"}
              </p>
              <p className="mt-3 max-w-sm text-sm leading-6 text-hp-muted">PDF, DOCX, TXT, and Markdown are supported.</p>
              <span className="mt-6 inline-flex rounded-2xl bg-hp-accent px-5 py-3 text-sm font-semibold text-white">
                Choose file
              </span>
              <input
                type="file"
                accept=".pdf,.docx,.txt,.md,.markdown"
                className="hidden"
                onChange={(event) => void handleFile(event.target.files?.[0])}
              />
            </label>
          </div>
        ) : null}

        {stage === "confirming" && parsed && form && locationPrefs && catalog ? (
          <>
            <div className="grid gap-8 lg:grid-cols-[0.9fr_1.1fr]">
              <div>
                <p className="text-sm font-medium text-hp-accent-text">Step 2 of 4 · Review profile</p>
                <h1 className="mt-3 text-4xl font-semibold tracking-[-0.06em] text-hp-text lg:text-5xl">
                  Hi {form.name || "there"}, check the parsed details.
                </h1>
                <p className="mt-5 text-lg leading-8 text-hp-text-secondary">
                  Edit anything that looks off. When you continue, HirePilot searches every configured job board automatically.
                </p>
                <div className="mt-8 rounded-3xl border border-hp-border bg-hp-surface-strong p-5">
                  <div className="flex items-center gap-3 text-hp-accent-text">
                    <FileText className="h-5 w-5" />
                    {parsed.filename}
                  </div>
                  <p className="mt-4 line-clamp-6 text-sm leading-6 text-hp-muted">{parsed.parsed_text_preview}</p>
                </div>
                <div className="mt-6 rounded-3xl border border-hp-border bg-hp-surface-strong p-5">
                  <p className="text-sm font-medium text-hp-accent-text">Boards searched automatically next</p>
                  <div className="mt-3 flex flex-wrap gap-2">
                    {DISCOVERY_SOURCE_NAMES.map((name) => (
                      <span key={name} className="hp-badge-accent px-3 py-1">
                        {name}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              <div className="rounded-[2rem] border border-hp-border bg-hp-surface p-6">
                <div className="grid gap-4">
                  <EditableField label="Name" value={form.name} onChange={(value) => updateForm("name", value)} placeholder="Your full name" />
                  <EditableField label="Current Role" value={form.professional_title} onChange={(value) => updateForm("professional_title", value)} placeholder="e.g. Product Designer" />
                  <EditableField label="Experience (years)" value={form.years_experience} onChange={(value) => updateForm("years_experience", value)} placeholder="e.g. 3" inputMode="decimal" />
                  <div className="rounded-2xl bg-hp-surface-strong p-4">
                    <p className="text-xs uppercase tracking-[0.18em] text-hp-faint">Expected Salary (LPA)</p>
                    <div className="mt-3 grid grid-cols-2 gap-3">
                      <div>
                        <label className="mb-1 block text-xs text-hp-muted">Minimum</label>
                        <input type="number" min="0" step="0.5" value={form.expected_ctc_lpa} onChange={(event) => updateForm("expected_ctc_lpa", event.target.value)} placeholder="e.g. 21" className={inputClassName} />
                      </div>
                      <div>
                        <label className="mb-1 block text-xs text-hp-muted">Maximum</label>
                        <input type="number" min="0" step="0.5" value={form.target_ctc_lpa} onChange={(event) => updateForm("target_ctc_lpa", event.target.value)} placeholder="e.g. 29" className={inputClassName} />
                      </div>
                    </div>
                  </div>
                </div>
                <div className="mt-6">
                  <EditableField label="Target Roles" value={form.target_roles} onChange={(value) => updateForm("target_roles", value)} placeholder="Product Designer, UI Designer" hint="Separate multiple roles with commas." />
                </div>
                <div className="mt-6">
                  <EditableField label="Primary Skills" value={form.skills} onChange={(value) => updateForm("skills", value)} placeholder="Figma, Design Systems, Prototyping" hint="Separate multiple skills with commas." />
                </div>
                <div className="mt-6">
                  <SearchKeywordsField
                    suggested={suggestedKeywords}
                    selected={searchKeywords}
                    onChange={setSearchKeywords}
                  />
                </div>
                <div className="mt-6 rounded-2xl border border-hp-border bg-hp-surface-strong p-4">
                  <p className="mb-4 text-sm font-medium text-hp-accent-text">Where do you want to work?</p>
                  <LocationPreferencesFields catalog={catalog} value={locationPrefs} onChange={setLocationPrefs} />
                </div>
              </div>
            </div>

            <div className="sticky bottom-4 z-20 mt-8 rounded-[1.5rem] border border-hp-border bg-hp-surface p-4 shadow-2xl backdrop-blur lg:static lg:mt-8">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <p className="text-sm text-hp-text-secondary">Next: search all job boards and open your dashboard.</p>
                <button
                  type="button"
                  onClick={() => void handleConfirm()}
                  disabled={confirming}
                  className="hp-btn-primary w-full gap-2 px-6 py-4 sm:w-auto"
                >
                  {confirming ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                  {confirming ? "Saving profile..." : "Continue to job discovery"}
                  {!confirming ? <ArrowRight className="h-4 w-4" /> : null}
                </button>
              </div>
            </div>
          </>
        ) : null}

        {stage === "discovering" || stage === "done" ? (
          <div className="mx-auto max-w-3xl py-10 text-center">
            <Loader2 className="mx-auto h-12 w-12 animate-spin text-hp-accent-text" />
            <h1 className="mt-6 text-4xl font-semibold tracking-[-0.06em] text-hp-text">
              {stage === "done" ? "Opening your dashboard" : "Searching job boards"}
            </h1>
            <p className="mt-4 text-lg leading-8 text-hp-text-secondary">{discoveryNote || "This can take up to a couple of minutes on the first run."}</p>
            <div className="mt-8 flex flex-wrap justify-center gap-2">
              {DISCOVERY_SOURCE_NAMES.map((name) => (
                <span key={name} className="hp-badge-accent px-3 py-1">
                  {name}
                </span>
              ))}
            </div>
          </div>
        ) : null}

        {error ? <p className="mt-6 rounded-2xl border border-red-400/30 bg-red-500/10 p-4 text-sm text-red-600 dark:text-red-200">{error}</p> : null}
      </section>
    </main>
  );
}

function StepIndicator({ currentStep }: { currentStep: number }) {
  return (
    <ol className="mb-10 grid gap-3 md:grid-cols-4">
      {STEPS.map((step, index) => {
        const active = index === currentStep;
        const complete = index < currentStep;
        return (
          <li
            key={step.id}
            className={`rounded-2xl border px-4 py-3 text-sm ${
              active
                ? "border-hp-accent/30 bg-hp-accent-soft text-hp-accent-text"
                : complete
                  ? "border-emerald-400/20 bg-hp-success-soft text-hp-success-text"
                  : "border-hp-border bg-hp-surface-strong text-hp-faint"
            }`}
          >
            <p className="font-medium">{index + 1}. {step.label}</p>
          </li>
        );
      })}
    </ol>
  );
}

const inputClassName = "hp-input";

function EditableField({
  label,
  value,
  onChange,
  placeholder,
  hint,
  inputMode,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  hint?: string;
  inputMode?: "text" | "decimal" | "numeric";
}) {
  return (
    <div className="rounded-2xl bg-hp-surface-strong p-4">
      <label className="text-xs uppercase tracking-[0.18em] text-hp-faint">{label}</label>
      <input
        type={inputMode === "decimal" || inputMode === "numeric" ? "number" : "text"}
        inputMode={inputMode}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder={placeholder}
        className={`${inputClassName} mt-2`}
      />
      {hint ? <p className="mt-2 text-xs text-hp-faint">{hint}</p> : null}
    </div>
  );
}
