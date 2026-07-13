export const JOB_SOURCE_LABELS: Record<string, string> = {
  greenhouse: "Greenhouse",
  lever: "Lever",
  ashby: "Ashby",
  smartrecruiters: "SmartRecruiters",
  company_career_pages: "Career Portals",
  linkedin: "LinkedIn Jobs",
  indeed: "Indeed India",
  naukri: "Naukri",
  jobicy: "Jobicy",
  himalayas: "Himalayas",
  remotive: "Remotive",
  arbeitnow: "Arbeitnow",
  remoteok: "Remote OK",
};

export type JobSourceStat = {
  id: string;
  label: string;
  website: string;
  category: string;
  job_count: number;
};

export function jobSourceLabel(source: string, atsPlatform?: string | null): string {
  if (atsPlatform && atsPlatform !== source) return atsPlatform;
  return JOB_SOURCE_LABELS[source] || source.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

export const DISCOVERY_SOURCE_NAMES = [
  "LinkedIn Jobs",
  "Indeed India",
  "Naukri",
  "Greenhouse",
  "Lever",
  "Ashby",
  "Jobicy",
  "Himalayas",
  "Remotive",
  "Remote OK",
  "Arbeitnow",
  "Career Portals",
];
