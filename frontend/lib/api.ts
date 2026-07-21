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
    applied: 2,
    interview: 1,
    rejected: 0,
    offer: 0,
    wishlist: 3,
    saved_jobs: 22,
    average_match_score: 87,
    jobs_found_today: 31,
    applications_this_week: 3,
    interview_ratio: 33,
    salary_pipeline_lpa: 52,
  };
}

function fallbackBriefing(): MorningBriefing {
  return {
    greeting: "Good morning, Priya.",
    jobs_analyzed: 84,
    new_jobs: 31,
    excellent_matches: 22,
    dream_companies: 4,
    recruiter_opportunities: 3,
    interview_reminders: 1,
    followups_due_today: 2,
    recommended_job: {
      id: "demo-stripe",
      source: "Greenhouse",
      company: "Stripe",
      role: "Senior Product Designer",
      location: "Bengaluru / Remote",
      salary_min_lpa: 48,
      salary_max_lpa: 55,
      url: "https://stripe.com/jobs",
      official_apply_url: null,
      official_career_page: null,
      source_priority: 1,
      ats_platform: "Greenhouse",
      work_mode: "Hybrid",
      visa_support: false,
      relocation_support: true,
      international_hiring: true,
      remote_from_india: true,
      eligibility_status: "Eligible: India role",
      application_deadline: null,
      expected_salary_lpa: 52,
      interview_probability: 88,
      match_score: 96,
      technical_match: 94,
      salary_match: 92,
      location_match: 90,
      career_growth: 88,
      technology_match: 95,
      company_reputation: 98,
      work_life_balance: 80,
      remote_score: 85,
      learning_opportunity: 90,
      is_shortlisted: true,
      date_found: new Date().toISOString(),
      is_application_prepared: true,
    },
    recommendation_reason:
      "Strong overlap on design systems, Figma prototyping, and growth-product experience. Salary fits your 48–55 LPA target and interview probability is high for this profile.",
    fit_reasons: [
      "Design Systems listed in JD",
      "Figma + prototyping match",
      "Remote / Hybrid preference aligned",
      "Interview probability: 88%",
      "Estimated salary: 52 LPA",
      "Application pack ready",
    ],
    already_done: [
      "Tailored resume for Stripe",
      "Cover letter + recruiter outreach draft",
      "Interview pack with 12 questions",
      "Company intelligence brief",
    ],
    interview_probability: 88,
    estimated_salary: "52 LPA",
    recommended_action: "Review tailored resume and apply today",
    command_center: {
      "What should I do today?": "Apply to Stripe Senior Product Designer — highest combined score and pack is ready.",
      "What is the highest paying opportunity today?": "Stripe at ~52 LPA, inside your target band.",
      "Which application has the highest probability of interview?": "Stripe at 88%, then Figma at 84%.",
      "What should I learn this week?": "Motion design — appears in 11 of your top 22 matches.",
      "What action will most improve my chances?": "Follow up on the Notion recruiter thread before Friday.",
    },
    evidence_report: [
      {
        requirement: "Design systems ownership",
        evidence: "Led Notion design system (120+ components, tokens, theming).",
        confidence: 96,
      },
      {
        requirement: "Figma prototyping fluency",
        evidence: "Shipped interactive prototypes; reduced handoff time by 30%.",
        confidence: 94,
      },
      {
        requirement: "Accessibility standards",
        evidence: "WCAG 2.2 AA audit remediation documented in DS patterns.",
        confidence: 86,
      },
    ],
    ai_insights: [
      "Your Figma systems work is the strongest differentiator this week.",
      "3 dream companies posted new roles overnight.",
      "Follow-up on Notion recruiter is due before Friday.",
    ],
    prepared_assets_ready: true,
    next_actions: [
      "Review prepared resume & cover letter",
      "Prep Stripe interview pack (45 min)",
      "Follow up on Notion recruiter thread",
    ],
    configured_sources: [],
    job_source_stats: [
      { id: "greenhouse", label: "Greenhouse", website: "https://greenhouse.io", category: "ATS", job_count: 18 },
      { id: "lever", label: "Lever", website: "https://lever.co", category: "ATS", job_count: 12 },
      { id: "linkedin", label: "LinkedIn", website: "https://linkedin.com", category: "Aggregator", job_count: 22 },
      { id: "ashby", label: "Ashby", website: "https://ashbyhq.com", category: "ATS", job_count: 9 },
    ],
  };
}
