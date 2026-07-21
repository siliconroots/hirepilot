"use client";

import { Loader2, RefreshCw } from "lucide-react";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { runSearch, waitForNewJobs, type Job } from "@/lib/api";
import type { LocationPreferencesValue } from "@/components/LocationPreferencesFields";
import { sanitizePreferredCities } from "@/lib/locations";
import type { LocationCatalog } from "@/lib/locations";

type DiscoveryControlsProps = {
  catalog?: LocationCatalog | null;
  currentJobCount?: number;
  filters?: LocationPreferencesValue | null;
  onJobsUpdated?: (jobs: Job[]) => void;
};

export function DiscoveryControls({ catalog, currentJobCount = 0, filters, onJobsUpdated }: DiscoveryControlsProps) {
  const router = useRouter();
  const [running, setRunning] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  async function handleRunSearch() {
    setRunning(true);
    setMessage(null);
    try {
      const result = await runSearch();
      if (result.status === "queued") {
        setMessage("I'm searching in the background. Updating your list...");
        const jobFilters = filters
          ? {
              home_country: filters.home_country,
              countries: filters.preferred_countries,
              cities: catalog
                ? sanitizePreferredCities(catalog, filters.preferred_cities, filters.preferred_countries)
                : filters.preferred_cities,
              work_modes: filters.preferred_work_mode,
              remote_only: filters.remote_only,
              include_global_remote: filters.include_global_remote,
            }
          : undefined;
        const jobs = await waitForNewJobs(currentJobCount, jobFilters);
        onJobsUpdated?.(jobs);
        router.refresh();
        setMessage(`Done. I found ${jobs.length} roles that match your preferences.`);
      } else {
        setMessage(`Done. Found ${result.found} roles (${result.shortlisted} worth a closer look).`);
        router.refresh();
      }
    } catch {
      setMessage("Search couldn't finish. Make sure HirePilot is running, then try again.");
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="flex flex-wrap items-center gap-3">
      <button type="button" onClick={() => void handleRunSearch()} disabled={running} className="hp-btn-primary gap-2">
        {running ? <Loader2 className="h-4 w-4 animate-spin" /> : <RefreshCw className="h-4 w-4" />}
        {running ? "Searching for you..." : "Search again"}
      </button>
      {message ? <p className="text-sm text-hp-muted">{message}</p> : null}
    </div>
  );
}
