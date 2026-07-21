"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { DiscoveryControls } from "@/components/DiscoveryControls";
import { JobCard } from "@/components/JobBoardPanel";
import { JobPagination, paginateJobs } from "@/components/JobPagination";
import { LocationPreferencesFields, type LocationPreferencesValue } from "@/components/LocationPreferencesFields";
import { SearchKeywordsField, initSearchKeywords } from "@/components/SearchKeywordsField";
import { getJobs, getLocationCatalog, getProfile, updateProfile } from "@/lib/api";
import type { Job } from "@/lib/api";
import type { LocationCatalog } from "@/lib/locations";
import { sanitizePreferredCities } from "@/lib/locations";
import { Loader2 } from "lucide-react";

type JobDiscoverySectionProps = {
  initialJobs: Job[];
};

type JobTab = "all" | "excellent";

export function JobDiscoverySection({ initialJobs }: JobDiscoverySectionProps) {
  const router = useRouter();
  const [catalog, setCatalog] = useState<LocationCatalog | null>(null);
  const [filters, setFilters] = useState<LocationPreferencesValue | null>(null);
  const [jobs, setJobs] = useState<Job[]>(initialJobs);
  const [activeTab, setActiveTab] = useState<JobTab>("excellent");
  const [locationFiltersActive, setLocationFiltersActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [searchKeywords, setSearchKeywords] = useState<string[]>([]);
  const [suggestedKeywords, setSuggestedKeywords] = useState<string[]>([]);
  const [page, setPage] = useState(1);

  useEffect(() => {
    void (async () => {
      const [catalogResponse, profile] = await Promise.all([getLocationCatalog(), getProfile()]);
      setCatalog(catalogResponse);
      const preferredCountries = profile?.preferred_countries?.length
        ? profile.preferred_countries
        : [profile?.home_country || "India"];
      setFilters({
        home_country: profile?.home_country || "India",
        preferred_countries: preferredCountries,
        preferred_cities: sanitizePreferredCities(
          catalogResponse,
          profile?.preferred_cities || profile?.preferred_locations || [],
          preferredCountries,
        ),
        preferred_work_mode: profile?.preferred_work_mode || ["Remote", "Hybrid"],
        remote_only: profile?.remote_only || false,
        include_global_remote: profile?.include_global_remote ?? true,
      });
      if (profile) {
        const keywords = initSearchKeywords(profile);
        setSuggestedKeywords(keywords.suggested);
        setSearchKeywords(keywords.selected);
      }
    })();
  }, []);

  const excellentJobs = useMemo(() => jobs.filter((job) => job.is_shortlisted), [jobs]);
  const visibleJobs = activeTab === "excellent" ? excellentJobs : jobs;
  const pagination = useMemo(() => paginateJobs(visibleJobs, page), [visibleJobs, page]);

  useEffect(() => {
    setPage(1);
  }, [activeTab, jobs.length, locationFiltersActive]);

  async function handleJobPrepared(jobId: string) {
    await loadJobs(locationFiltersActive);
    router.refresh();
    const card = document.getElementById(`job-card-${jobId}`);
    card?.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  async function loadJobs(applyLocationFilters: boolean, activeFilters = filters) {
    if (!activeFilters || !catalog) return;
    setLoading(true);
    try {
      const cities = sanitizePreferredCities(
        catalog,
        activeFilters.preferred_cities,
        activeFilters.preferred_countries,
      );
      const nextJobs = applyLocationFilters
        ? await getJobs({
            apply_location_filters: true,
            home_country: activeFilters.home_country,
            countries: activeFilters.preferred_countries,
            cities,
            work_modes: activeFilters.preferred_work_mode,
            remote_only: activeFilters.remote_only,
            include_global_remote: activeFilters.include_global_remote,
          })
        : await getJobs();
      setJobs(nextJobs);
      setLocationFiltersActive(applyLocationFilters);
    } finally {
      setLoading(false);
    }
  }

  async function handleSavePreferencesOnly() {
    if (!filters) return;
    setSaving(true);
    try {
      await updateProfile({
        home_country: filters.home_country,
        preferred_countries: filters.preferred_countries,
        preferred_cities: filters.preferred_cities,
        preferred_locations: filters.preferred_cities,
        preferred_work_mode: filters.preferred_work_mode,
        remote_only: filters.remote_only,
        include_global_remote: filters.include_global_remote,
        search_keywords: searchKeywords,
        suggested_search_keywords: suggestedKeywords,
      });
    } finally {
      setSaving(false);
    }
  }

  async function handleApplyFilters() {
    if (!filters || !catalog) return;
    const cleanedCities = sanitizePreferredCities(catalog, filters.preferred_cities, filters.preferred_countries);
    const nextFilters = { ...filters, preferred_cities: cleanedCities };
    setFilters(nextFilters);
    setSaving(true);
    try {
      await updateProfile({
        home_country: nextFilters.home_country,
        preferred_countries: nextFilters.preferred_countries,
        preferred_cities: cleanedCities,
        preferred_locations: cleanedCities,
        preferred_work_mode: nextFilters.preferred_work_mode,
        remote_only: nextFilters.remote_only,
        include_global_remote: nextFilters.include_global_remote,
        search_keywords: searchKeywords,
        suggested_search_keywords: suggestedKeywords,
      });
      await loadJobs(true, nextFilters);
    } finally {
      setSaving(false);
    }
  }

  async function handleClearLocationFilters() {
    await loadJobs(false);
  }

  if (!catalog || !filters) {
    return (
      <div className="flex items-center gap-3 rounded-[2rem] border border-hp-border bg-hp-surface p-8 text-hp-text-secondary">
        <Loader2 className="h-5 w-5 animate-spin" />
        Loading location filters...
      </div>
    );
  }

  return (
    <section className="mt-10 grid gap-6 lg:grid-cols-[1.15fr_0.85fr]">
      <div className="space-y-6">
        <div className="rounded-[2rem] border border-hp-border bg-hp-surface p-7 backdrop-blur">
          <div className="mb-6 flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <h2 className="text-2xl font-semibold tracking-[-0.04em]">Roles I found for you</h2>
              <p className="mt-1 text-sm text-hp-muted">
                {excellentJobs.length} worth a closer look
                {jobs.length > excellentJobs.length ? ` · ${jobs.length} total` : ""}
                {locationFiltersActive ? " · filtered by your locations" : ""}
              </p>
            </div>
            <DiscoveryControls catalog={catalog} currentJobCount={jobs.length} filters={filters} onJobsUpdated={setJobs} />
          </div>

          <div className="mb-6 flex flex-wrap gap-2">
            <TabButton
              active={activeTab === "excellent"}
              label={`Worth your attention (${excellentJobs.length})`}
              onClick={() => {
                setActiveTab("excellent");
                setPage(1);
              }}
            />
            <TabButton
              active={activeTab === "all"}
              label={`All Jobs (${jobs.length})`}
              onClick={() => {
                setActiveTab("all");
                setPage(1);
              }}
            />
          </div>

          {locationFiltersActive ? (
            <div className="mb-4 flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-hp-accent/20 bg-hp-accent-soft px-4 py-3 text-sm text-hp-accent-text">
              <span>Showing jobs that match your saved location preferences.</span>
              <button type="button" onClick={() => void handleClearLocationFilters()} className="font-semibold underline underline-offset-2">
                Show all discovered jobs
              </button>
            </div>
          ) : (
            <p className="mb-4 rounded-2xl border border-hp-border bg-hp-surface-strong px-4 py-3 text-sm leading-6 text-hp-muted">
              Showing every discovered job. Use location filters on the right and click <strong>Apply location filters</strong> to narrow results.
            </p>
          )}

          {loading ? (
            <div className="flex items-center gap-3 rounded-2xl border border-hp-border bg-hp-surface-strong p-6 text-hp-text-secondary">
              <Loader2 className="h-5 w-5 animate-spin" />
              Updating job list...
            </div>
          ) : null}

          <div className="space-y-4">
            {visibleJobs.length === 0 ? (
              <p className="rounded-2xl border border-hp-border bg-hp-surface-strong py-12 text-center text-hp-muted">
                {activeTab === "excellent"
                  ? "Nothing in this list yet. Try All roles, or ask me to search again."
                  : "No roles in this view yet. Search again or clear location filters."}
              </p>
            ) : (
              pagination.items.map((job) => <JobCard key={job.id} job={job} onPrepared={handleJobPrepared} />)
            )}
          </div>

          <JobPagination
            page={pagination.page}
            totalPages={pagination.totalPages}
            totalItems={pagination.totalItems}
            startIndex={pagination.startIndex}
            endIndex={pagination.endIndex}
            onPageChange={setPage}
          />
        </div>
      </div>

      <aside className="space-y-6">
        <div className="rounded-[2rem] border border-hp-border bg-hp-surface p-6 backdrop-blur">
          <h2 className="text-xl font-semibold tracking-[-0.03em]">Location Filters</h2>
          <p className="mt-2 text-sm text-hp-muted">Optional. Narrow the list by country, city, and work mode — does not change the morning briefing totals.</p>
          <div className="mt-5">
            <LocationPreferencesFields catalog={catalog} value={filters} onChange={setFilters} />
          </div>
        </div>

        <div className="rounded-[2rem] border border-hp-border bg-hp-surface p-6 backdrop-blur">
          <h2 className="text-xl font-semibold tracking-[-0.03em]">Search Keywords</h2>
          <p className="mt-2 text-sm text-hp-muted">Update the terms HirePilot uses when scanning job boards.</p>
          <div className="mt-5">
            <SearchKeywordsField suggested={suggestedKeywords} selected={searchKeywords} onChange={setSearchKeywords} />
          </div>
        </div>

        <button
          type="button"
          onClick={() => void handleApplyFilters()}
          disabled={saving}
          className="hp-btn-primary w-full py-3"
        >
          {saving ? "Applying..." : "Apply location filters"}
        </button>
        <button
          type="button"
          onClick={() => void handleSavePreferencesOnly()}
          disabled={saving}
          className="hp-btn-secondary w-full py-3 disabled:opacity-60"
        >
          {saving ? "Saving..." : "Save preferences only"}
        </button>
      </aside>
    </section>
  );
}

function TabButton({ active, label, onClick }: { active: boolean; label: string; onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`rounded-2xl px-4 py-2.5 text-sm font-semibold transition ${
        active
          ? "bg-hp-accent text-white shadow-lg shadow-hp"
          : "border border-hp-border bg-hp-surface-strong text-hp-text-secondary hover:bg-hp-surface"
      }`}
    >
      {label}
    </button>
  );
}
