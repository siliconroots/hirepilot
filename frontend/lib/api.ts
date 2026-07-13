const API_URL = process.env.INTERNAL_API_URL || process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export type Job = {
  id: string;
  source: string;
  company: string;
  role: string;
  location: string | null;
  salary_min_lpa: number | null;
  salary_max_lpa: number | null;
  url: string;
  official_apply_url: string | null;
  official_career_page: string | null;
  source_priority: number;
  ats_platform: string | null;
  work_mode: string | null;
  visa_support: boolean;
  relocation_support: boolean;
  international_hiring: boolean;
  remote_from_india: boolean;
  eligibility_status: string;
  application_deadline: string | null;
  expected_salary_lpa: number | null;
  interview_probability: number;
  match_score: number;
  technical_match: number;
  salary_match: number;
  location_match: number;
  career_growth: number;
  technology_match: number;
  company_reputation: number;
  work_life_balance: number;
  remote_score: number;
  learning_opportunity: number;
  is_shortlisted: boolean;
  date_found: string;
  application_status?: string | null;
  is_application_prepared?: boolean;
  is_application_preparing?: boolean;
  application_has_placeholder?: boolean;
};

export type Application = {
  id: string;
  job_id: string;
  status: string;
  recruiter_contact: string | null;
  interview_stage: string | null;
  notes: string | null;
  feedback: string | null;
  offer_details: Record<string, unknown>;
  follow_up_date: string | null;
  prepared_payload?: {
    preparation_status?: string;
    preparation_error?: string;
    next_step?: string;
  };
};

export type PrepareApplicationResult = {
  status: "ready" | "queued";
  job_id?: string;
  application?: Application;
};

export type ApplicationAsset = {
  id: string;
  asset_type: string;
  title: string;
  content: string;
  file_path: string | null;
  keywords: string[];
  created_at: string;
};

export function assetDownloadUrl(assetId: string): string {
  return `${API_URL}/assets/${assetId}/download`;
}

export async function getJobAssets(jobId: string): Promise<ApplicationAsset[]> {
  const response = await fetch(`${API_URL}/assets?job_id=${jobId}`);
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export type DashboardStats = {
  applied: number;
  interview: number;
  rejected: number;
  offer: number;
  wishlist: number;
  saved_jobs: number;
  average_match_score: number;
  jobs_found_today: number;
  applications_this_week: number;
  interview_ratio: number;
  salary_pipeline_lpa: number;
};

export type PersonalProfile = {
  id: string;
  name: string;
  professional_title: string | null;
  summary: string | null;
  years_experience: number | null;
  target_roles: string[];
  skills: string[];
  preferred_locations: string[];
  preferred_companies: string[];
  preferred_skills: string[];
  preferred_work_mode: string[];
  expected_ctc_lpa: number | null;
  target_ctc_lpa: number | null;
  confirmed: boolean;
  home_country: string | null;
  preferred_countries: string[];
  preferred_cities: string[];
  remote_only: boolean;
  include_global_remote: boolean;
  search_keywords: string[];
  suggested_search_keywords: string[];
};

export type ParsedResume = {
  resume_id: string;
  filename: string;
  parsed_text_preview: string;
  profile: Record<string, any>;
  graph: { nodes: Array<Record<string, any>>; edges: Array<Record<string, any>> };
};

export type MorningBriefing = {
  greeting: string;
  jobs_analyzed: number;
  new_jobs: number;
  excellent_matches: number;
  dream_companies: number;
  recruiter_opportunities: number;
  interview_reminders: number;
  followups_due_today: number;
  recommended_job: Job | null;
  recommendation_reason: string;
  fit_reasons: string[];
  already_done: string[];
  interview_probability: number | null;
  estimated_salary: string | null;
  recommended_action: string;
  command_center: Record<string, string>;
  evidence_report: Array<{ requirement: string; evidence: string; confidence: number }>;
  ai_insights: string[];
  prepared_assets_ready: boolean;
  next_actions: string[];
  configured_sources: Array<{ id: string; label: string; website: string; category: string }>;
  job_source_stats: Array<{ id: string; label: string; website: string; category: string; job_count: number }>;
};

export type CompanyOverview = {
  company: string;
  summary: string | null;
  employee_experience: string | null;
  salary_insights: string | null;
  work_life_notes: string | null;
  glassdoor_rating: number | null;
  review_links: Array<{ source: string; label: string; url: string; category: string }>;
  job_salary_note: string | null;
  data_sources: string[];
};

export async function getCompanyOverview(jobId: string): Promise<CompanyOverview> {
  return safeJson(`${API_URL}/jobs/${jobId}/company-overview`, {
    company: "",
    summary: null,
    employee_experience: null,
    salary_insights: null,
    work_life_notes: null,
    glassdoor_rating: null,
    review_links: [],
    job_salary_note: null,
    data_sources: [],
  });
}

export async function getMorningBriefing(): Promise<MorningBriefing> {
  return safeJson(`${API_URL}/assistant/morning`, fallbackBriefing());
}

export async function getProfile(): Promise<PersonalProfile | null> {
  return safeJson<PersonalProfile | null>(`${API_URL}/profile`, null);
}

export async function getStats(): Promise<DashboardStats> {
  return safeJson(`${API_URL}/dashboard/stats`, fallbackStats());
}

export async function getJobs(filters?: {
  home_country?: string | null;
  countries?: string[];
  cities?: string[];
  work_modes?: string[];
  remote_only?: boolean;
  include_global_remote?: boolean;
  shortlisted?: boolean;
  apply_location_filters?: boolean;
}): Promise<Job[]> {
  const params = new URLSearchParams();
  if (filters?.home_country) params.set("home_country", filters.home_country);
  filters?.countries?.forEach((country) => params.append("countries", country));
  filters?.cities?.forEach((city) => params.append("cities", city));
  filters?.work_modes?.forEach((mode) => params.append("work_modes", mode));
  if (filters?.remote_only) params.set("remote_only", "true");
  if (filters?.include_global_remote === false) params.set("include_global_remote", "false");
  if (filters?.shortlisted != null) params.set("shortlisted", String(filters.shortlisted));
  if (filters?.apply_location_filters) params.set("apply_location_filters", "true");
  const query = params.toString();
  return safeJson<Job[]>(`${API_URL}/jobs${query ? `?${query}` : ""}`, []);
}

export async function getLocationCatalog(): Promise<import("@/lib/locations").LocationCatalog> {
  return safeJson(`${API_URL}/locations/catalog`, { countries: [], work_modes: ["Remote", "Hybrid", "On-site"] });
}

export async function updateProfile(payload: Record<string, unknown>): Promise<PersonalProfile> {
  const response = await fetch(`${API_URL}/profile`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export type SearchResult = {
  found: number;
  shortlisted: number;
  status?: string;
};

export async function runSearch(): Promise<SearchResult> {
  const response = await fetch(`${API_URL}/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: "{}",
    signal: AbortSignal.timeout(15000),
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export async function waitForNewJobs(
  previousCount: number,
  filters?: Parameters<typeof getJobs>[0],
  timeoutMs = 180000,
): Promise<Job[]> {
  const started = Date.now();
  while (Date.now() - started < timeoutMs) {
    const jobs = await getJobs(filters);
    if (jobs.length > previousCount) return jobs;
    await new Promise((resolve) => setTimeout(resolve, 4000));
  }
  return getJobs(filters);
}

export async function prepareApplication(jobId: string): Promise<PrepareApplicationResult> {
  const response = await fetch(`${API_URL}/jobs/${jobId}/prepare`, { method: "POST" });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export async function getJobApplication(jobId: string): Promise<Application | null> {
  const response = await fetch(`${API_URL}/jobs/${jobId}/application`);
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export async function waitForPreparedApplication(jobId: string, timeoutMs = 600000): Promise<Application> {
  const started = Date.now();
  while (Date.now() - started < timeoutMs) {
    const application = await getJobApplication(jobId);
    if (application?.prepared_payload?.preparation_status === "failed") {
      throw new Error(application.prepared_payload.preparation_error || "Application preparation failed.");
    }
    if (application?.status === "pending_review") return application;
    await new Promise((resolve) => setTimeout(resolve, 3000));
  }
  throw new Error("Preparation is taking longer than expected. Ensure the worker container is running, then refresh the page.");
}

export async function uploadResume(file: File): Promise<ParsedResume> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`${API_URL}/onboarding/resume`, { method: "POST", body: formData });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export async function confirmProfile(payload: Record<string, any>): Promise<PersonalProfile> {
  const response = await fetch(`${API_URL}/onboarding/confirm`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

async function safeJson<T>(url: string, fallback: T, timeoutMs = 8000): Promise<T> {
  try {
    const response = await fetch(url, {
      cache: "no-store",
      signal: AbortSignal.timeout(timeoutMs),
    });
    if (!response.ok) return fallback;
    return response.json();
  } catch {
    return fallback;
  }
}

function fallbackStats(): DashboardStats {
  return {
    applied: 0,
    interview: 0,
    rejected: 0,
    offer: 0,
    wishlist: 0,
    saved_jobs: 0,
    average_match_score: 0,
    jobs_found_today: 0,
    applications_this_week: 0,
    interview_ratio: 0,
    salary_pipeline_lpa: 0,
  };
}

function fallbackBriefing(): MorningBriefing {
  return {
    greeting: "Hello.",
    jobs_analyzed: 0,
    new_jobs: 0,
    excellent_matches: 0,
    dream_companies: 0,
    recruiter_opportunities: 0,
    interview_reminders: 0,
    followups_due_today: 0,
    recommended_job: null,
    recommendation_reason: "HirePilot is starting up. The backend, agents, and local model may still be booting.",
    fit_reasons: [],
    already_done: [],
    interview_probability: null,
    estimated_salary: null,
    recommended_action: "Wait for the background agents to finish startup, then refresh.",
    command_center: {
      "What should I do today?": "Upload or confirm your resume, then let HirePilot begin discovery.",
      "What is the highest paying opportunity today?": "Not available until discovery completes.",
      "Which application has the highest probability of interview?": "Not available until scoring completes.",
      "What should I learn this week?": "HirePilot will recommend learning priorities after it parses your resume and target roles.",
      "What action will most improve my chances?": "Keep HirePilot running locally so agents can discover and prepare opportunities.",
    },
    evidence_report: [],
    ai_insights: ["The local backend is not reachable yet. This is usually temporary during Docker startup."],
    prepared_assets_ready: false,
    next_actions: ["Wait for backend startup.", "Wait for Ollama model pull to complete.", "Refresh the page."],
    configured_sources: [],
    job_source_stats: [],
  };
}
