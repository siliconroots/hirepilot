#!/usr/bin/env python3
"""Generate HirePilot marketing screenshots matching SiliconRoots design language."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGES = ROOT / "pages"
OUT = ROOT / "out"
ASSETS = Path("/home/ceai/siliconroots/hirepilot/assets/images")
WEB_SHOTS = Path("/home/ceai/siliconroots/siliconroots.github.io/assets/screenshots")
CSS = (ROOT / "base.css").read_text()

PAGES.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)
ASSETS.mkdir(parents=True, exist_ok=True)
WEB_SHOTS.mkdir(parents=True, exist_ok=True)


def nav(active: str = "Dashboard") -> str:
    return f"""
    <nav class="nav">
      <div class="flex items-center">
        <div class="brand">
          <div class="brand-row">
            <span class="brand-name">SiliconRoots</span>
            <span class="brand-sep">/</span>
            <span class="brand-name">HirePilot</span>
          </div>
          <div class="brand-sub">Your Personal AI Career Engineer</div>
        </div>
        <div class="nav-links">
          <span>Ecosystem Home</span><span>|</span><span>StackPilot</span>
        </div>
      </div>
      <div class="nav-right">
        <span class="ghost-btn">☁ Update resume</span>
        <span class="ghost-btn">☀ Light</span>
        <span class="muted">You approve every apply</span>
      </div>
    </nav>
    """


def shell(body: str, title: str = "HirePilot") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>{title}</title>
<style>{CSS}</style>
</head>
<body>
{body}
</body>
</html>"""


SCREENS: dict[str, str] = {}


SCREENS["dashboard"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex items-center gap-3 mb-3">
    <div class="icon-box">✦</div>
    <div>
      <div class="sm fw6">Your AI Career Engineer</div>
      <div class="tiny muted">Working locally · Always pauses before you apply</div>
    </div>
  </div>
  <div class="panel grow" style="display:flex;flex-direction:column">
    <h1 class="h1">Good morning, Priya 👋</h1>
    <p class="text-2 lg mt-3" style="max-width:720px;line-height:1.6">
      While you were away I analyzed <strong style="color:var(--text)">84</strong> jobs and found
      <strong style="color:var(--text)">31</strong> new roles.
      <strong style="color:var(--text)">22</strong> are worth your attention.
    </p>
    <div class="card mt-5" style="background:var(--accent-soft);border-color:rgba(0,123,255,0.35);flex:1">
      <div class="sm fw5" style="color:var(--accent-text)">The best opportunity today is</div>
      <div class="h2 mt-2">Senior Product Designer</div>
      <div class="text-2 mt-1">Stripe · <span style="color:var(--accent-text);font-weight:700">96% Match</span></div>
      <p class="sm text-2 mt-3" style="line-height:1.55;max-width:640px">
        Strong overlap on design systems, Figma prototyping, and growth-product experience.
        Salary fits your 48–55 LPA target and interview probability is high for this profile.
      </p>
      <div class="sm fw6 mt-4">Already prepared</div>
      <div class="grid-2 mt-3" style="grid-template-columns:1fr 1fr;gap:10px">
        <div class="card" style="padding:12px"><span class="sm text-2">✓ Tailored resume for Stripe</span></div>
        <div class="card" style="padding:12px"><span class="sm text-2">✓ Cover letter + recruiter outreach</span></div>
        <div class="card" style="padding:12px"><span class="sm text-2">✓ Interview pack with 12 questions</span></div>
        <div class="card" style="padding:12px"><span class="sm text-2">✓ Company research brief</span></div>
      </div>
      <div class="flex justify-between items-center mt-5">
        <div>
          <div class="tiny muted" style="letter-spacing:.06em;text-transform:uppercase">Recommended action</div>
          <div class="sm fw6 mt-1">Review tailored resume and apply today</div>
        </div>
        <span class="primary-btn">Review Application →</span>
      </div>
    </div>
    <div class="grid-3 mt-4">
      <div class="card"><div class="tiny" style="color:var(--accent-text)">Next step 1</div><div class="sm mt-2 text-2">Review the prepared application pack</div></div>
      <div class="card"><div class="tiny" style="color:var(--accent-text)">Next step 2</div><div class="sm mt-2 text-2">Confirm the salary range looks right</div></div>
      <div class="card"><div class="tiny" style="color:var(--accent-text)">Next step 3</div><div class="sm mt-2 text-2">Ask me to prep interview answers</div></div>
    </div>
  </div>
</div>
""")

SCREENS["career-command-center"] = SCREENS["dashboard"]



SCREENS["onboarding"] = shell(f"""
<div class="page">
  {nav()}
  <div class="panel grow" style="display:flex;flex-direction:column">
    <div class="flex justify-between items-center mb-3">
      <div>
        <div class="pill">Guided setup · 4 steps</div>
        <h1 class="h2 mt-3">Get HirePilot ready in minutes</h1>
        <p class="sm muted mt-2">No account. No email wall. Upload once and start discovery.</p>
      </div>
      <div class="sm muted">Step 2 of 4 · Review profile</div>
    </div>
    <div class="flex gap-2 mb-4">
      <div class="chip">1 · Upload ✓</div>
      <div class="chip active">2 · Review profile</div>
      <div class="chip">3 · Discover jobs</div>
      <div class="chip">4 · Open dashboard</div>
    </div>
    <div class="grid-2 grow" style="grid-template-columns:1fr 1fr">
      <div class="card" style="padding:20px">
        <div class="h3 mb-3">Parsed profile</div>
        <div class="flex-col gap-3">
          <div><div class="tiny muted">Full name</div><div class="md fw6 mt-1">Priya Sharma</div></div>
          <div><div class="tiny muted">Professional title</div><div class="md fw6 mt-1">Senior Product Designer</div></div>
          <div class="grid-2" style="grid-template-columns:1fr 1fr;gap:12px">
            <div><div class="tiny muted">Experience</div><div class="md fw6 mt-1">7 years</div></div>
            <div><div class="tiny muted">Expected CTC</div><div class="md fw6 mt-1">48 LPA</div></div>
          </div>
          <div><div class="tiny muted">Target roles</div>
            <div class="flex gap-2 mt-2" style="flex-wrap:wrap">
              <span class="chip active">Product Designer</span>
              <span class="chip active">Design Systems</span>
              <span class="chip">UX Lead</span>
            </div>
          </div>
          <div><div class="tiny muted">Skills extracted</div>
            <div class="flex gap-2 mt-2" style="flex-wrap:wrap">
              <span class="chip">Figma</span><span class="chip">Design Systems</span>
              <span class="chip">Prototyping</span><span class="chip">User Research</span>
              <span class="chip">Accessibility</span><span class="chip">FigJam</span>
            </div>
          </div>
        </div>
      </div>
      <div class="card" style="padding:20px">
        <div class="h3 mb-3">Search preferences</div>
        <div class="flex-col gap-3">
          <div><div class="tiny muted">Home country</div><div class="md fw6 mt-1">India</div></div>
          <div><div class="tiny muted">Preferred countries</div>
            <div class="flex gap-2 mt-2"><span class="chip active">India</span><span class="chip active">United States</span><span class="chip">Singapore</span></div>
          </div>
          <div><div class="tiny muted">Cities</div>
            <div class="flex gap-2 mt-2"><span class="chip active">Bengaluru</span><span class="chip">Hyderabad</span><span class="chip">Remote</span></div>
          </div>
          <div><div class="tiny muted">Work mode</div>
            <div class="flex gap-2 mt-2"><span class="chip active">Remote</span><span class="chip active">Hybrid</span><span class="chip">On-site</span></div>
          </div>
          <div><div class="tiny muted">Keywords</div>
            <div class="flex gap-2 mt-2"><span class="chip active">Product Designer</span><span class="chip active">Design Systems</span><span class="chip">Staff Designer</span></div>
          </div>
          <div class="flex gap-2 mt-4">
            <span class="primary-btn">Confirm & run discovery →</span>
            <span class="ghost-btn">Edit profile</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
""")


SCREENS["resume-upload"] = shell(f"""
<div class="page" style="justify-content:center;align-items:center">
  <div style="width:860px">
    <div class="center mb-4">
      <div class="pill">SiliconRoots · HirePilot</div>
      <h1 class="h1 mt-4">Upload your resume once</h1>
      <p class="text-2 mt-3" style="max-width:520px;margin:12px auto 0;line-height:1.55">
        HirePilot parses roles, skills, and salary signals locally — then builds your career graph.
      </p>
    </div>
    <div class="panel" style="padding:36px;border-style:dashed;border-width:1.5px;text-align:center">
      <div style="font-size:42px;margin-bottom:12px;opacity:.85">☁</div>
      <div class="h2">Drop PDF, DOCX, TXT, or Markdown</div>
      <p class="sm muted mt-2">Max 10 MB · Parsed on your machine · Never uploaded to SiliconRoots cloud</p>
      <div class="flex gap-2 mt-5" style="justify-content:center;flex-wrap:wrap">
        <span class="chip active">PDF</span>
        <span class="chip active">DOCX</span>
        <span class="chip active">TXT</span>
        <span class="chip active">MD</span>
      </div>
      <div class="mt-5">
        <span class="primary-btn" style="padding:12px 22px;font-size:14px">Choose resume file</span>
      </div>
    </div>
    <div class="grid-3 mt-4">
      <div class="card center"><div class="sm fw6">Evidence Engine</div><div class="tiny muted mt-1">Claims map to resume lines</div></div>
      <div class="card center"><div class="sm fw6">13+ job sources</div><div class="tiny muted mt-1">ATS + remote boards</div></div>
      <div class="card center"><div class="sm fw6">Manual approval</div><div class="tiny muted mt-1">Nothing auto-submits</div></div>
    </div>
  </div>
</div>
""")


SCREENS["job-discovery"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex justify-between items-center mb-3">
    <div>
      <h1 class="h2">Roles I found for you</h1>
      <p class="sm muted mt-1">22 worth a closer look · 84 total · Last search 6 minutes ago</p>
    </div>
    <div class="flex gap-2">
      <span class="chip active">Worth your attention (22)</span>
      <span class="chip">All roles (84)</span>
      <span class="primary-btn">↻ Search again</span>
    </div>
  </div>
  <div class="grid-2 grow" style="grid-template-columns:1.55fr 0.75fr">
    <div class="flex-col gap-3" style="overflow:hidden">
      {"".join(f'''
      <div class="panel panel-sm">
        <div class="flex justify-between items-center">
          <div class="flex items-center gap-3">
            <div class="icon-box">{c[0]}</div>
            <div>
              <div class="flex items-center gap-2">
                <span class="sm fw6">{c}</span>
                <span class="tiny muted">via {src}</span>
                <span class="badge badge-green">Excellent match</span>
              </div>
              <div class="md fw6 mt-1">{role}</div>
              <div class="tiny muted mt-1">{loc}</div>
            </div>
          </div>
          <span class="score">{score}%</span>
        </div>
        <div class="grid-3 mt-3">
          <div class="card" style="padding:10px"><div class="tiny muted">Technical</div><div class="sm fw6 mt-1">{tech}%</div></div>
          <div class="card" style="padding:10px"><div class="tiny muted">Expected</div><div class="sm fw6 mt-1">{sal}</div></div>
          <div class="card" style="padding:10px"><div class="tiny muted">Interview</div><div class="sm fw6 mt-1">{iv}%</div></div>
        </div>
        <div class="flex justify-between items-center mt-3">
          <span class="sm muted">Eligibility: India + remote OK</span>
          <span class="primary-btn" style="padding:6px 12px">{"Prepared ✓" if prepared else "Prepare application"}</span>
        </div>
      </div>
      ''' for c, src, role, loc, score, tech, sal, iv, prepared in [
        ("Stripe", "Greenhouse", "Senior Product Designer", "Bengaluru / Remote · Hybrid", 96, 94, "52 LPA", 88, True),
        ("Adobe", "LinkedIn Jobs", "Product Designer, Adobe Express", "Noida · On-site", 94, 91, "45 LPA", 82, False),
        ("Figma", "Ashby", "Product Designer, Growth", "Remote · Global", 91, 89, "48 LPA", 84, False),
      ])}
    </div>
    <div class="panel">
      <div class="h3">Location filters</div>
      <div class="tiny muted mt-3">Countries you want jobs in</div>
      <div class="flex gap-2 mt-2" style="flex-wrap:wrap">
        <span class="chip active">India</span><span class="chip active">United States</span>
        <span class="chip">UK</span><span class="chip">Singapore</span>
      </div>
      <div class="tiny muted mt-3">Cities / regions</div>
      <div class="flex gap-2 mt-2" style="flex-wrap:wrap">
        <span class="chip active">Bengaluru</span><span class="chip">Hyderabad</span>
        <span class="chip">Gurgaon</span><span class="chip active">Remote</span>
      </div>
      <div class="tiny muted mt-3">Work mode</div>
      <div class="flex gap-2 mt-2"><span class="chip active">Remote</span><span class="chip active">Hybrid</span><span class="chip">On-site</span></div>
      <div class="divider"></div>
      <div class="h3">Search keywords</div>
      <div class="flex gap-2 mt-3" style="flex-wrap:wrap">
        <span class="chip active">Product Designer ×</span>
        <span class="chip active">Design Systems ×</span>
        <span class="chip active">Staff Designer ×</span>
      </div>
      <div class="primary-btn mt-4" style="width:100%;justify-content:center">Apply location filters</div>
      <div class="ghost-btn mt-2" style="width:100%;justify-content:center">Save preferences only</div>
    </div>
  </div>
</div>
""")


SCREENS["resume-intelligence"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex justify-between items-center mb-3">
    <div>
      <div class="pill">Evidence Engine</div>
      <h1 class="h2 mt-3">Resume Intelligence</h1>
      <p class="sm muted mt-1">Requirement → resume evidence mapping for Stripe · Senior Product Designer</p>
    </div>
    <div class="flex gap-2"><span class="badge badge-green">Overall evidence 92%</span><span class="ghost-btn">Export report</span></div>
  </div>
  <div class="grid-2 grow">
    <div class="panel">
      <div class="h3 mb-3">Evidence map</div>
      <div class="flex-col gap-3">
        {"".join(f'''
        <div class="card">
          <div class="flex justify-between items-center">
            <div class="sm fw6">{req}</div>
            <div class="sm fw7" style="color:var(--accent-text)">{conf}%</div>
          </div>
          <div class="bar mt-2"><span style="width:{conf}%"></span></div>
          <p class="sm text-2 mt-2" style="line-height:1.45">{ev}</p>
          <div class="tiny muted mt-2 mono">Source: {src}</div>
        </div>
        ''' for req, conf, ev, src in [
          ("Design systems ownership", 96, "Led Notion design system (120+ components, tokens, theming). Mentored 4 designers on contribution model.", "Resume · Experience · Notion, 2022–2025"),
          ("Figma prototyping fluency", 94, "Shipped interactive prototypes for Express growth experiments; reduced design-eng handoff time by 30%.", "Resume · Skills + Adobe Express project"),
          ("Cross-functional collaboration", 90, "Partnered with PMs and researchers on 8 launch cycles; facilitated weekly critique.", "Resume · Summary + Roles"),
          ("Accessibility standards", 86, "Delivered WCAG 2.2 AA audit remediation for billing flows; documented patterns in DS.", "Resume · Project · Billing redesign"),
          ("Motion / micro-interactions", 72, "Portfolio shows 2 motion studies; JD emphasizes motion — recommend adding case study.", "Gap · Learning Engine suggestion"),
        ])}
      </div>
    </div>
    <div class="flex-col gap-4">
      <div class="panel">
        <div class="h3">Profile snapshot</div>
        <div class="metric-sm mt-3">Priya Sharma</div>
        <div class="sm text-2 mt-1">Senior Product Designer · 7 yrs</div>
        <div class="grid-2 mt-4" style="grid-template-columns:1fr 1fr;gap:10px">
          <div class="card"><div class="tiny muted">Skills</div><div class="sm fw6 mt-1">28 extracted</div></div>
          <div class="card"><div class="tiny muted">Roles</div><div class="sm fw6 mt-1">4 positions</div></div>
          <div class="card"><div class="tiny muted">Evidence nodes</div><div class="sm fw6 mt-1">146</div></div>
          <div class="card"><div class="tiny muted">Fabricated claims</div><div class="sm fw6 mt-1" style="color:var(--success)">0</div></div>
        </div>
      </div>
      <div class="panel grow">
        <div class="h3">Guardrails</div>
        <div class="flex-col gap-2 mt-4">
          <div class="card sm text-2">✓ Every tailored bullet traces to uploaded resume</div>
          <div class="card sm text-2">✓ Confidence below 70% flagged for review</div>
          <div class="card sm text-2">✓ No invented employers, titles, or metrics</div>
          <div class="card sm text-2">✓ Gap skills routed to Learning Engine</div>
        </div>
      </div>
    </div>
  </div>
</div>
""")


SCREENS["career-knowledge-graph"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex justify-between items-center mb-3">
    <div>
      <div class="pill">Career Profile</div>
      <h1 class="h2 mt-3">How I understand your career</h1>
      <p class="sm muted mt-1">Skills, roles, and evidence from your resume — linked to opportunities I found</p>
    </div>
    <div class="flex gap-2">
      <span class="chip active">Skills</span><span class="chip">Roles</span><span class="chip">Evidence</span><span class="chip">Jobs</span>
    </div>
  </div>
  <div class="panel grow" style="position:relative;overflow:hidden">
    <svg width="100%" height="100%" viewBox="0 0 1340 700" style="position:absolute;inset:0;width:100%;height:100%">
      <defs>
        <radialGradient id="g1" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#3b82f6" stop-opacity=".35"/><stop offset="100%" stop-color="#3b82f6" stop-opacity="0"/></radialGradient>
      </defs>
      <circle cx="670" cy="340" r="180" fill="url(#g1)"/>
      <!-- edges -->
      <g stroke="rgba(148,163,184,0.35)" stroke-width="1.5" fill="none">
        <line x1="670" y1="340" x2="320" y2="180"/><line x1="670" y1="340" x2="420" y2="520"/>
        <line x1="670" y1="340" x2="980" y2="160"/><line x1="670" y1="340" x2="1080" y2="420"/>
        <line x1="670" y1="340" x2="880" y2="560"/><line x1="670" y1="340" x2="240" y2="360"/>
        <line x1="320" y1="180" x2="180" y2="280"/><line x1="980" y1="160" x2="1120" y2="240"/>
        <line x1="420" y1="520" x2="280" y2="600"/><line x1="1080" y1="420" x2="1220" y2="520"/>
      </g>
      <!-- center -->
      <rect x="560" y="300" width="220" height="80" rx="18" fill="rgba(59,130,246,0.2)" stroke="#3b82f6"/>
      <text x="670" y="335" text-anchor="middle" fill="#f8fafc" font-size="15" font-weight="600" font-family="Inter">Priya Sharma</text>
      <text x="670" y="358" text-anchor="middle" fill="#94a3b8" font-size="12" font-family="Inter">Senior Product Designer</text>
      <!-- nodes -->
      {"".join(f'<g><rect x="{x}" y="{y}" width="{w}" height="44" rx="12" fill="rgba(255,255,255,0.06)" stroke="rgba(255,255,255,0.12)"/><text x="{x+w/2}" y="{y+27}" text-anchor="middle" fill="#e2e8f0" font-size="12" font-family="Inter" font-weight="500">{label}</text></g>' for x,y,w,label in [
        (250,158,140,"Figma"),
        (360,498,140,"Design Systems"),
        (910,138,150,"Prototyping"),
        (1010,398,150,"Accessibility"),
        (810,538,150,"User Research"),
        (160,338,140,"Notion DS"),
        (150,258,120,"WCAG 2.2"),
        (1090,218,140,"Stripe 96%"),
        (250,578,140,"Adobe 94%"),
        (1180,498,140,"Figma 91%"),
      ])}
    </svg>
    <div style="position:absolute;left:24px;bottom:20px;display:flex;gap:10px">
      <span class="chip active">146 evidence nodes</span>
      <span class="chip">28 skills</span>
      <span class="chip">22 linked jobs</span>
      <span class="chip">Local only</span>
    </div>
  </div>
</div>
""")


SCREENS["company-intelligence"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex justify-between items-center mb-3">
    <div>
      <div class="pill">Company Intelligence</div>
      <h1 class="h2 mt-3">Stripe · Company brief</h1>
      <p class="sm muted mt-1">Stored locally for Senior Product Designer · Prepared with application pack</p>
    </div>
    <span class="ghost-btn">Open application pack</span>
  </div>
  <div class="grid-4" style="margin-bottom:14px">
    <div class="panel panel-sm"><div class="tiny muted">Stage</div><div class="md fw6 mt-2">Public · Fintech infra</div></div>
    <div class="panel panel-sm"><div class="tiny muted">HQ</div><div class="md fw6 mt-2">San Francisco · Global</div></div>
    <div class="panel panel-sm"><div class="tiny muted">India presence</div><div class="md fw6 mt-2">Bengaluru hub</div></div>
    <div class="panel panel-sm"><div class="tiny muted">Interview rounds</div><div class="md fw6 mt-2">4–5 typical</div></div>
  </div>
  <div class="grid-2 grow">
    <div class="panel">
      <div class="h3">Overview</div>
      <p class="sm text-2 mt-3" style="line-height:1.55">
        Stripe builds financial infrastructure for the internet. Design teams own merchant-facing products,
        developer docs experiences, and internal ops tools. Growth and platform design orgs hire heavily
        for systems thinkers who can partner with research and eng.
      </p>
      <div class="h3 mt-5">Tech & design stack signals</div>
      <div class="flex gap-2 mt-3" style="flex-wrap:wrap">
        <span class="chip active">Figma</span><span class="chip active">Design tokens</span>
        <span class="chip">React</span><span class="chip">Storybook</span>
        <span class="chip">Amplitude</span><span class="chip">Linear</span>
      </div>
      <div class="h3 mt-5">Culture signals</div>
      <div class="flex-col gap-2 mt-3">
        <div class="card sm text-2">High bar for written communication and design critique</div>
        <div class="card sm text-2">Operators who ship with ambiguous problem statements</div>
        <div class="card sm text-2">Strong preference for systems thinking over one-off screens</div>
      </div>
    </div>
    <div class="panel">
      <div class="h3">Interview process</div>
      <div class="flex-col gap-3 mt-4">
        <div class="card"><div class="sm fw6">1 · Recruiter screen</div><div class="tiny muted mt-1">30 min · Motivation, scope, compensation</div></div>
        <div class="card"><div class="sm fw6">2 · Portfolio deep dive</div><div class="tiny muted mt-1">60 min · 2 case studies, systems thinking</div></div>
        <div class="card"><div class="sm fw6">3 · Design exercise</div><div class="tiny muted mt-1">Take-home or live whiteboard</div></div>
        <div class="card"><div class="sm fw6">4 · Cross-functional</div><div class="tiny muted mt-1">PM + Eng collaboration scenarios</div></div>
        <div class="card"><div class="sm fw6">5 · Hiring manager</div><div class="tiny muted mt-1">Team fit, leveling, offer discussion</div></div>
      </div>
      <div class="card mt-4" style="background:var(--accent-soft);border-color:rgba(59,130,246,0.3)">
        <div class="sm fw6" style="color:var(--accent-text)">Talking point ready</div>
        <p class="sm text-2 mt-2">Lead with Notion DS contribution model — maps to Stripe's platform design values.</p>
      </div>
    </div>
  </div>
</div>
""")


SCREENS["salary-intelligence"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex justify-between items-center mb-3">
    <div>
      <div class="pill">Salary Intelligence</div>
      <h1 class="h2 mt-3">Compensation fit for your shortlist</h1>
      <p class="sm muted mt-1">Compared against your 48–55 LPA target · India product design market</p>
    </div>
    <div class="flex gap-2"><span class="badge badge-green">Target band healthy</span><span class="ghost-btn">Update CTC prefs</span></div>
  </div>
  <div class="grid-4" style="margin-bottom:14px">
    <div class="panel panel-sm"><div class="tiny muted">Your target</div><div class="metric-sm mt-2">48–55</div><div class="sm muted mt-1">LPA</div></div>
    <div class="panel panel-sm"><div class="tiny muted">Shortlist median</div><div class="metric-sm mt-2">49</div><div class="sm muted mt-1">LPA</div></div>
    <div class="panel panel-sm"><div class="tiny muted">In-band roles</div><div class="metric-sm mt-2">16</div><div class="sm muted mt-1">of 22 excellent</div></div>
    <div class="panel panel-sm"><div class="tiny muted">Below target</div><div class="metric-sm mt-2">4</div><div class="sm muted mt-1">flagged</div></div>
  </div>
  <div class="grid-2 grow">
    <div class="panel">
      <div class="h3">Role salary bands</div>
      <div class="flex-col gap-3 mt-4">
        {"".join(f'''
        <div class="card">
          <div class="flex justify-between"><span class="sm fw6">{co} · {role}</span><span class="sm fw7" style="color:var(--accent-text)">{band}</span></div>
          <div class="bar mt-2"><span style="width:{pct}%;background:{color}"></span></div>
          <div class="flex justify-between tiny muted mt-2"><span>Fit: {fit}</span><span>{note}</span></div>
        </div>
        ''' for co, role, band, pct, color, fit, note in [
          ("Stripe", "Senior PD", "48–55 LPA", 92, "var(--success)", "Excellent", "Top of your band"),
          ("Adobe", "Express PD", "42–50 LPA", 78, "var(--accent)", "Good", "Negotiate toward 50"),
          ("Figma", "Growth PD", "46–54 LPA", 88, "var(--success)", "Excellent", "Remote USD equity upside"),
          ("Notion", "Product Designer", "40–48 LPA", 62, "var(--warning)", "Borderline", "Ask about leveling"),
          ("Razorpay", "Staff Designer", "45–52 LPA", 80, "var(--accent)", "Good", "Strong India cash"),
        ])}
      </div>
    </div>
    <div class="panel">
      <div class="h3">Market context</div>
      <p class="sm text-2 mt-3" style="line-height:1.55">
        For Senior Product Designers with systems experience in Bengaluru / remote-India,
        mid-market cash sits near 45–52 LPA. Your evidence strength supports aiming at the upper half.
      </p>
      <div class="grid-2 mt-4" style="grid-template-columns:1fr 1fr;gap:10px">
        <div class="card"><div class="tiny muted">P25 market</div><div class="md fw6 mt-1">38 LPA</div></div>
        <div class="card"><div class="tiny muted">P50 market</div><div class="md fw6 mt-1">46 LPA</div></div>
        <div class="card"><div class="tiny muted">P75 market</div><div class="md fw6 mt-1">54 LPA</div></div>
        <div class="card"><div class="tiny muted">Your ask</div><div class="md fw6 mt-1">52 LPA</div></div>
      </div>
      <div class="card mt-4" style="background:var(--accent-soft);border-color:rgba(59,130,246,0.3)">
        <div class="sm fw6" style="color:var(--accent-text)">Negotiation note</div>
        <p class="sm text-2 mt-2">Lead with Stripe and Figma offers as anchors. Keep Notion as stretch only if leveling clears Senior+.</p>
      </div>
    </div>
  </div>
</div>
""")


SCREENS["resume-tailoring"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex justify-between items-center mb-3">
    <div>
      <div class="pill">Resume Tailoring</div>
      <h1 class="h2 mt-3">Stripe · tailored resume variant</h1>
      <p class="sm muted mt-1">Evidence-backed rewrite · Diff vs base resume · Ready to download</p>
    </div>
    <div class="flex gap-2"><span class="primary-btn">Download PDF</span><span class="ghost-btn">Copy text</span></div>
  </div>
  <div class="grid-2 grow">
    <div class="panel" style="opacity:.85">
      <div class="flex justify-between mb-3"><div class="h3">Base resume</div><span class="chip">Original</span></div>
      <div class="card" style="height:100%;min-height:520px">
        <div class="md fw7">Priya Sharma</div>
        <div class="sm muted mt-1">Senior Product Designer · Bengaluru</div>
        <div class="divider"></div>
        <div class="sm fw6">Summary</div>
        <p class="sm text-2 mt-2" style="line-height:1.5">Product designer with 7 years across SaaS and fintech. Experienced in design systems, research, and shipping growth features.</p>
        <div class="sm fw6 mt-4">Experience · Notion</div>
        <p class="sm text-2 mt-2">• Owned design system components and documentation</p>
        <p class="sm text-2 mt-1">• Partnered with PMs on workspace features</p>
        <p class="sm text-2 mt-1">• Mentored junior designers</p>
        <div class="sm fw6 mt-4">Skills</div>
        <p class="sm text-2 mt-2">Figma, Prototyping, Research, Accessibility, FigJam</p>
      </div>
    </div>
    <div class="panel" style="border-color:rgba(59,130,246,0.35);box-shadow:0 0 0 1px rgba(59,130,246,0.15)">
      <div class="flex justify-between mb-3"><div class="h3">Tailored for Stripe</div><span class="badge badge-blue">96% evidence</span></div>
      <div class="card" style="height:100%;min-height:520px;background:rgba(59,130,246,0.06)">
        <div class="md fw7">Priya Sharma</div>
        <div class="sm muted mt-1">Senior Product Designer · Design Systems & Growth</div>
        <div class="divider"></div>
        <div class="sm fw6">Summary</div>
        <p class="sm text-2 mt-2" style="line-height:1.5">Systems-oriented product designer specializing in multi-product design platforms, contribution models, and high-clarity collaboration with eng and research — aligned to Stripe-scale design orgs.</p>
        <div class="sm fw6 mt-4">Experience · Notion</div>
        <p class="sm text-2 mt-2">• Led 120+ component design system with tokens/theming used across 6 product surfaces</p>
        <p class="sm text-2 mt-1">• Reduced design–eng handoff time 30% via prototype specs and Storybook parity</p>
        <p class="sm text-2 mt-1">• Established contribution model mentoring 4 designers on DS PRs</p>
        <div class="sm fw6 mt-4">Highlighted skills</div>
        <p class="sm text-2 mt-2">Design Systems · Figma · Tokens · Prototyping · Accessibility (WCAG 2.2) · Critique</p>
        <div class="tiny mt-4" style="color:var(--success-text)">All claims mapped to Evidence Engine · 0 fabricated bullets</div>
      </div>
    </div>
  </div>
</div>
""")


SCREENS["cover-letter-generation"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex justify-between items-center mb-3">
    <div>
      <div class="pill">Cover Letter & Outreach</div>
      <h1 class="h2 mt-3">Application writing pack</h1>
      <p class="sm muted mt-1">Stripe · Senior Product Designer · Separate AI calls per asset type</p>
    </div>
    <div class="flex gap-2">
      <span class="chip active">Cover letter</span>
      <span class="chip">Recruiter note</span>
      <span class="chip">Referral ask</span>
    </div>
  </div>
  <div class="grid-2 grow">
    <div class="panel">
      <div class="flex justify-between items-center">
        <div class="h3">Cover letter draft</div>
        <span class="badge badge-green">Ready for review</span>
      </div>
      <div class="card mt-4" style="min-height:560px;line-height:1.65" >
        <p class="sm text-2">Dear Stripe Design Hiring Team,</p>
        <p class="sm text-2 mt-3">I'm applying for the Senior Product Designer role. Over seven years I've focused on the same problem Stripe's platform teams solve daily: making complex systems feel clear, trustworthy, and shippable.</p>
        <p class="sm text-2 mt-3">At Notion I led a 120+ component design system with tokens and theming across six product surfaces, and cut design–engineering handoff time by 30% with prototype specs. That work maps directly to owning coherent experiences across Stripe's merchant and developer surfaces.</p>
        <p class="sm text-2 mt-3">I'd welcome the chance to walk through two case studies — design system contribution models and growth experimentation — and how I'd approach leveling design quality at Stripe's pace.</p>
        <p class="sm text-2 mt-3">Thank you for your time,<br/>Priya Sharma</p>
      </div>
    </div>
    <div class="flex-col gap-4">
      <div class="panel grow">
        <div class="h3">Recruiter outreach</div>
        <div class="card mt-3 sm text-2" style="line-height:1.55">
          Hi Alex — I saw the Senior Product Designer opening on Greenhouse. I lead design systems work (Notion DS, 120+ components) and recently shipped growth prototypes that improved handoff speed 30%. Happy to share a tailored resume and two case studies if useful this week.
        </div>
        <div class="h3 mt-4">Referral request</div>
        <div class="card mt-3 sm text-2" style="line-height:1.55">
          Hey Sam — hoping you can refer me for Senior PD on the platform design team. I've attached a tailored resume grounded in my Notion systems work. Happy to jump on a quick call if helpful.
        </div>
      </div>
      <div class="panel panel-sm">
        <div class="sm fw6" style="color:var(--accent-text)">Safety</div>
        <p class="sm muted mt-2">Drafts stay local. HirePilot never sends email or submits applications unless you explicitly enable submission.</p>
        <div class="flex gap-2 mt-3"><span class="primary-btn">Copy cover letter</span><span class="ghost-btn">Regenerate</span></div>
      </div>
    </div>
  </div>
</div>
""")


SCREENS["interview-preparation"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex justify-between items-center mb-3">
    <div>
      <div class="pill">Interview Preparation</div>
      <h1 class="h2 mt-3">Stripe interview pack</h1>
      <p class="sm muted mt-1">12 questions · talking points grounded in JD + your evidence</p>
    </div>
    <div class="flex gap-2"><span class="chip active">Behavioral</span><span class="chip">Systems</span><span class="chip">Portfolio</span><span class="chip">Cross-func</span></div>
  </div>
  <div class="grid-2 grow">
    <div class="panel">
      <div class="h3">Likely questions</div>
      <div class="flex-col gap-3 mt-4">
        {"".join(f'''
        <div class="card">
          <div class="flex justify-between"><span class="sm fw6">Q{i}. {q}</span><span class="badge badge-blue">{tag}</span></div>
          <p class="sm text-2 mt-2" style="line-height:1.45"><span class="fw6" style="color:var(--accent-text)">Talking point: </span>{tp}</p>
        </div>
        ''' for i,(q,tag,tp) in enumerate([
          ("Tell me about a design system you owned end-to-end.", "Systems", "Notion DS — 120 components, tokens, contribution model, mentorship of 4 designers."),
          ("How do you partner with PMs when requirements are ambiguous?", "Cross-func", "Frame problem statement → riskiest assumption → prototype loop with research."),
          ("Walk through a project that improved handoff quality.", "Portfolio", "Prototype specs + Storybook parity cut handoff time 30% on Express growth work."),
          ("How do you handle accessibility under launch pressure?", "Behavioral", "WCAG 2.2 AA remediation on billing flows; patterns documented back into DS."),
          ("Why Stripe, and why this leveling?", "Behavioral", "Platform-scale systems thinking; Senior scope matches multi-surface ownership."),
        ], 1))}
      </div>
    </div>
    <div class="flex-col gap-4">
      <div class="panel">
        <div class="h3">STAR story bank</div>
        <div class="flex-col gap-2 mt-3">
          <div class="card sm"><span class="fw6">S</span> <span class="text-2">Notion DS inconsistent across surfaces</span></div>
          <div class="card sm"><span class="fw6">T</span> <span class="text-2">Unify tokens + contribution model</span></div>
          <div class="card sm"><span class="fw6">A</span> <span class="text-2">Audit → tokens → governance → mentoring</span></div>
          <div class="card sm"><span class="fw6">R</span> <span class="text-2">6 surfaces aligned · handoff −30%</span></div>
        </div>
      </div>
      <div class="panel grow">
        <div class="h3">Prep checklist</div>
        <div class="flex-col gap-2 mt-3">
          <div class="card sm text-2">✓ Portfolio: DS case study + growth experiment</div>
          <div class="card sm text-2">✓ Company brief reviewed</div>
          <div class="card sm text-2">✓ Salary anchors set (52 LPA ask)</div>
          <div class="card sm text-2">○ Practice 2 mock questions aloud</div>
          <div class="card sm text-2">○ Prepare questions for hiring manager</div>
        </div>
      </div>
    </div>
  </div>
</div>
""")


SCREENS["application-tracker"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex justify-between items-center mb-3">
    <div>
      <h1 class="h2">Your Career Journey</h1>
      <p class="sm muted mt-1">Where each opportunity stands · I prepare; you decide when to apply</p>
    </div>
    <div class="flex gap-2"><span class="badge badge-warn">You approve every apply</span><span class="ghost-btn">+ Add manually</span></div>
  </div>
  <div class="panel grow" style="overflow:hidden">
    <div class="flex gap-3" style="height:100%;overflow:hidden">
      {"".join(f'''
      <div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:8px">
        <div class="tiny muted fw6" style="letter-spacing:.04em">{stage.upper()} · {count}</div>
        <div class="card" style="flex:1;min-height:0;background:rgba(0,0,0,0.18)">
          {cards}
        </div>
      </div>
      ''' for stage, count, cards in [
        ("Considering", "3", '''
          <div class="card mb-2" style="background:var(--surface)"><div class="tiny" style="color:var(--accent-text)">Adobe</div><div class="sm fw6 mt-1">Express PD</div><div class="tiny muted mt-1">94% · pack ready</div></div>
          <div class="card mb-2" style="background:var(--surface)"><div class="tiny" style="color:var(--accent-text)">Figma</div><div class="sm fw6 mt-1">Growth PD</div><div class="tiny muted mt-1">91%</div></div>
          <div class="card" style="background:var(--surface)"><div class="tiny" style="color:var(--accent-text)">Razorpay</div><div class="sm fw6 mt-1">Staff Designer</div><div class="tiny muted mt-1">89%</div></div>
        '''),
        ("Preparing", "1", '''
          <div class="card" style="background:var(--surface);border-color:rgba(0,123,255,0.35)"><div class="tiny" style="color:var(--accent-text)">Stripe</div><div class="sm fw6 mt-1">Senior PD</div><div class="tiny muted mt-1">Review what I prepared</div></div>
        '''),
        ("Applied", "2", '''
          <div class="card mb-2" style="background:var(--surface)"><div class="tiny" style="color:var(--accent-text)">Notion</div><div class="sm fw6 mt-1">Product Designer</div><div class="tiny muted mt-1">Sent Mon</div></div>
          <div class="card" style="background:var(--surface)"><div class="tiny" style="color:var(--accent-text)">Linear</div><div class="sm fw6 mt-1">Product Designer</div><div class="tiny muted mt-1">Sent Tue</div></div>
        '''),
        ("Interviewing", "1", '''
          <div class="card" style="background:var(--surface)"><div class="tiny" style="color:var(--success-text)">Atlassian</div><div class="sm fw6 mt-1">Senior PD</div><div class="tiny muted mt-1">Thu 4:00 PM</div></div>
        '''),
        ("Offer", "0", '<div class="tiny muted" style="padding:8px">Nothing here yet</div>'),
      ])}
    </div>
  </div>
</div>
""")


SCREENS["career-memory"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex justify-between items-center mb-3">
    <div>
      <div class="pill">Career Memory</div>
      <h1 class="h2 mt-3">What HirePilot remembers</h1>
      <p class="sm muted mt-1">Local career context that compounds recommendations over time</p>
    </div>
    <span class="ghost-btn">Export memory JSON</span>
  </div>
  <div class="grid-2 grow">
    <div class="panel">
      <div class="h3">Memory timeline</div>
      <div class="flex-col gap-3 mt-4">
        {"".join(f'''
        <div class="card">
          <div class="flex justify-between"><span class="tiny muted">{when}</span><span class="badge badge-blue">{kind}</span></div>
          <div class="sm fw6 mt-2">{title}</div>
          <p class="sm text-2 mt-1" style="line-height:1.45">{detail}</p>
        </div>
        ''' for when, kind, title, detail in [
          ("Today · 07:12", "Briefing", "Morning Command Center refreshed", "Prioritized Stripe; flagged Notion follow-up; suggested Motion UI learning."),
          ("Yesterday", "Decision", "You skipped 2 roles under 42 LPA", "Salary preference reinforced — future shortlists will de-rank low bands."),
          ("3 days ago", "Insight", "Design systems is your strongest signal", "Evidence Engine saw DS keywords in 14/22 excellent matches."),
          ("1 week ago", "Outcome", "Atlassian moved to HR Round", "Interview pack reused; Career Memory linked talking points."),
          ("2 weeks ago", "Profile", "Resume re-parsed after update", "Added accessibility project → +6% avg match on a11y-heavy roles."),
        ])}
      </div>
    </div>
    <div class="flex-col gap-4">
      <div class="panel">
        <div class="h3">Preferences learned</div>
        <div class="flex-col gap-2 mt-3">
          <div class="card sm text-2">Prefers Remote / Hybrid over on-site Bengaluru</div>
          <div class="card sm text-2">Avoids roles below 42 LPA unless dream company</div>
          <div class="card sm text-2">Responds faster to Greenhouse/Ashby sources</div>
          <div class="card sm text-2">Engages most with design-systems heavy JDs</div>
        </div>
      </div>
      <div class="panel grow">
        <div class="h3">Compounding effect</div>
        <div class="grid-2 mt-4" style="grid-template-columns:1fr 1fr;gap:10px">
          <div class="card"><div class="tiny muted">Weeks active</div><div class="metric-sm mt-2">6</div></div>
          <div class="card"><div class="tiny muted">Memory events</div><div class="metric-sm mt-2">128</div></div>
          <div class="card"><div class="tiny muted">Avg match ↑</div><div class="metric-sm mt-2">+9%</div></div>
          <div class="card"><div class="tiny muted">False leads ↓</div><div class="metric-sm mt-2">−34%</div></div>
        </div>
        <p class="sm muted mt-4" style="line-height:1.5">All memory stays in your local PostgreSQL volume. Clear anytime from Settings.</p>
      </div>
    </div>
  </div>
</div>
""")


SCREENS["weekly-report"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex justify-between items-center mb-3">
    <div>
      <div class="pill">Weekly Career Report</div>
      <h1 class="h2 mt-3">Week of Jul 14 – Jul 20</h1>
      <p class="sm muted mt-1">Discovery, applications, skills, and learning signals</p>
    </div>
    <span class="ghost-btn">Download PDF report</span>
  </div>
  <div class="grid-4" style="margin-bottom:14px">
    <div class="panel panel-sm"><div class="tiny muted">Jobs analyzed</div><div class="metric-sm mt-2">84</div><div class="tiny" style="color:var(--success)">↑ 18 vs last week</div></div>
    <div class="panel panel-sm"><div class="tiny muted">Excellent matches</div><div class="metric-sm mt-2">22</div><div class="tiny" style="color:var(--success)">↑ 5</div></div>
    <div class="panel panel-sm"><div class="tiny muted">Packs prepared</div><div class="metric-sm mt-2">7</div><div class="tiny muted">manual submits: 3</div></div>
    <div class="panel panel-sm"><div class="tiny muted">Interviews</div><div class="metric-sm mt-2">1</div><div class="tiny muted">Atlassian HR</div></div>
  </div>
  <div class="grid-2 grow">
    <div class="panel">
      <div class="h3">Trending skills in your shortlist</div>
      <div class="flex-col gap-3 mt-4">
        {"".join(f'''
        <div>
          <div class="flex justify-between sm"><span class="fw5">{skill}</span><span class="muted">{n} roles</span></div>
          <div class="bar mt-2"><span style="width:{pct}%"></span></div>
        </div>
        ''' for skill, n, pct in [
          ("Design Systems", 14, 90),
          ("Figma / Prototyping", 18, 96),
          ("Motion / Micro-interactions", 11, 72),
          ("Accessibility", 9, 60),
          ("Growth experimentation", 8, 55),
        ])}
      </div>
      <div class="card mt-4" style="background:var(--accent-soft);border-color:rgba(59,130,246,0.3)">
        <div class="sm fw6" style="color:var(--accent-text)">Learning Engine</div>
        <p class="sm text-2 mt-2">Add a 1-week motion case study. It appears in 11 excellent matches and is your largest evidence gap.</p>
      </div>
    </div>
    <div class="panel">
      <div class="h3">AI observations this week</div>
      <div class="flex-col gap-2 mt-4">
        <div class="card sm text-2">Dream-company postings from Stripe, Figma, and Adobe spiked mid-week.</div>
        <div class="card sm text-2">Your Notion follow-up is the highest-ROI action still open.</div>
        <div class="card sm text-2">Roles mentioning “design tokens” correlate with +12% match for your profile.</div>
        <div class="card sm text-2">Submission remains disabled — 7 packs waiting on your review.</div>
      </div>
      <div class="h3 mt-5">Next week focus</div>
      <div class="grid-3 mt-3">
        <div class="card center sm fw6">Apply Stripe</div>
        <div class="card center sm fw6">Notion follow-up</div>
        <div class="card center sm fw6">Motion study</div>
      </div>
    </div>
  </div>
</div>
""")


SCREENS["settings"] = shell(f"""
<div class="page">
  {nav()}
  <div class="flex gap-4 grow">
    <div class="sidebar-nav">
      <div class="label">Workspace</div>
      <div class="item">Profile</div>
      <div class="item">Preferences</div>
      <div class="item active">Settings</div>
      <div class="item">Career Memory</div>
      <div class="label">System</div>
      <div class="item">LLM Provider</div>
      <div class="item">Job Sources</div>
      <div class="item">Privacy</div>
      <div class="item">About</div>
    </div>
    <div class="panel grow">
      <div class="pill">Settings</div>
      <h1 class="h2 mt-3">Local runtime controls</h1>
      <p class="sm muted mt-1">Everything runs on your machine. Changes apply to this Docker stack only.</p>
      <div class="grid-2 mt-5" style="grid-template-columns:1fr 1fr;gap:14px">
        <div class="card">
          <div class="sm fw6">LLM provider</div>
          <div class="flex gap-2 mt-3"><span class="chip active">Ollama · llama3.1:8b</span><span class="chip">OpenAI</span></div>
          <p class="tiny muted mt-2">Default is fully local. OpenAI optional via API key.</p>
        </div>
        <div class="card">
          <div class="sm fw6">Application submission</div>
          <div class="flex gap-2 mt-3"><span class="chip">Enabled</span><span class="chip active">Disabled (safe)</span></div>
          <p class="tiny muted mt-2">APPLICATION_SUBMISSION_ENABLED=false</p>
        </div>
        <div class="card">
          <div class="sm fw6">Discovery schedule</div>
          <div class="md fw6 mt-2">Daily · 07:00 local</div>
          <p class="tiny muted mt-2">Celery Beat morning career OS automation</p>
        </div>
        <div class="card">
          <div class="sm fw6">Data locations</div>
          <div class="tiny mono mt-2 text-2">./data/uploads<br/>PostgreSQL volume · Redis broker</div>
        </div>
        <div class="card">
          <div class="sm fw6">Theme</div>
          <div class="flex gap-2 mt-3"><span class="chip active">Dark</span><span class="chip">Light</span><span class="chip">System</span></div>
        </div>
        <div class="card">
          <div class="sm fw6">Danger zone</div>
          <div class="flex gap-2 mt-3"><span class="ghost-btn">Clear Career Memory</span><span class="ghost-btn">Reset onboarding</span></div>
        </div>
      </div>
    </div>
  </div>
</div>
""")


def write_pages() -> None:
    for name, html in SCREENS.items():
        (PAGES / f"{name}.html").write_text(html)
    print(f"Wrote {len(SCREENS)} HTML pages")


def chrome_shot(html_path: Path, png_path: Path, w: int = 1440, h: int = 900) -> None:
    png_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        f"--window-size={w},{h}",
        f"--screenshot={png_path}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"  ✓ {png_path.name}")


def compose_hero(dashboard_png: Path, out: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    W, H = 1600, 900
    img = Image.new("RGB", (W, H), "#06070a")
    draw = ImageDraw.Draw(img, "RGBA")
    # soft glows
    for cx, cy, r, col in [
        (200, 120, 420, (29, 78, 216, 55)),
        (1400, 160, 380, (125, 92, 255, 40)),
        (900, 800, 400, (59, 130, 246, 30)),
    ]:
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        od.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
        draw = ImageDraw.Draw(img, "RGBA")

    try:
        font_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54)
        font_md = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
        font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except OSError:
        font_lg = font_md = font_sm = ImageFont.load_default()

    draw.text((80, 70), "SiliconRoots", fill="#94a3b8", font=font_sm)
    draw.text((80, 110), "HirePilot", fill="#f8fafc", font=font_lg)
    draw.text((80, 185), "Your Personal AI Career Engineer", fill="#cbd5e1", font=font_md)
    draw.text((80, 230), "Local-first  ·  Evidence-backed  ·  MIT License", fill="#64748b", font=font_sm)

    # browser chrome around scaled dashboard
    dash = Image.open(dashboard_png).convert("RGB")
    frame_w, frame_h = 980, 620
    dash = dash.resize((frame_w, frame_h - 36), Image.Resampling.LANCZOS)
    fx, fy = 560, 200
    # shadow
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([fx - 8, fy + 12, fx + frame_w + 8, fy + frame_h + 20], 18, fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB")
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([fx, fy, fx + frame_w, fy + frame_h], 16, fill="#0b0d12", outline=(255, 255, 255, 40))
    draw.rounded_rectangle([fx, fy, fx + frame_w, fy + 36], 16, fill="#10131a")
    # traffic lights
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        draw.ellipse([fx + 14 + i * 18, fy + 13, fx + 24 + i * 18, fy + 23], fill=c)
    draw.rounded_rectangle([fx + 80, fy + 10, fx + frame_w - 16, fy + 26], 6, fill="#06070a")
    draw.text((fx + 90, fy + 11), "localhost:3000", fill="#64748b", font=font_sm)
    img.paste(dash, (fx, fy + 36))
    img.save(out, "PNG", optimize=True)
    print(f"  ✓ {out.name} (hero)")


def compose_social(dashboard_png: Path, out: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    W, H = 1280, 640
    img = Image.new("RGB", (W, H), "#06070a")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([-100, -80, 420, 400], fill=(29, 78, 216, 70))
    od.ellipse([900, 200, 1500, 800], fill=(125, 92, 255, 50))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)
    try:
        font_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
        font_md = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
        font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    except OSError:
        font_lg = font_md = font_sm = ImageFont.load_default()
    draw.text((64, 160), "HirePilot", fill="#f8fafc", font=font_lg)
    draw.text((64, 250), "Local-first AI Career Engineer", fill="#cbd5e1", font=font_md)
    draw.text((64, 300), "Parse · Discover · Tailor · Prepare · Decide", fill="#64748b", font=font_sm)
    draw.rounded_rectangle([64, 360, 210, 400], 10, fill="#3b82f6")
    draw.text((88, 370), "MIT License", fill="#ffffff", font=font_sm)
    draw.text((64, 540), "Part of the SiliconRoots ecosystem", fill="#64748b", font=font_sm)

    dash = Image.open(dashboard_png).convert("RGB").resize((620, 390), Image.Resampling.LANCZOS)
    fx, fy = 600, 120
    draw.rounded_rectangle([fx - 6, fy - 6, fx + 620 + 6, fy + 390 + 6], 14, fill="#0b0d12", outline=(255, 255, 255, 30))
    img.paste(dash, (fx, fy))
    img.save(out, "PNG", optimize=True)
    print(f"  ✓ {out.name} (social)")


def make_demo_gif(frames: list[Path], out: Path) -> None:
    from PIL import Image

    imgs = []
    for p in frames:
        im = Image.open(p).convert("RGB").resize((1280, 800), Image.Resampling.LANCZOS)
        imgs.append(im)
    # hold each frame ~1.2s
    imgs[0].save(
        out,
        save_all=True,
        append_images=imgs[1:],
        duration=1400,
        loop=0,
        optimize=True,
    )
    print(f"  ✓ {out.name} (demo gif, {len(imgs)} frames)")


def main() -> None:
    write_pages()
    print("Capturing screenshots…")
    for name in SCREENS:
        chrome_shot(PAGES / f"{name}.html", OUT / f"{name}.png")
        time.sleep(0.15)

    # Compose marketing banners
    compose_hero(OUT / "dashboard.png", OUT / "hero.png")
    compose_social(OUT / "dashboard.png", OUT / "social-preview.png")
    make_demo_gif(
        [
            OUT / "resume-upload.png",
            OUT / "onboarding.png",
            OUT / "dashboard.png",
            OUT / "job-discovery.png",
            OUT / "resume-tailoring.png",
            OUT / "interview-preparation.png",
            OUT / "application-tracker.png",
            OUT / "weekly-report.png",
        ],
        OUT / "demo.gif",
    )

    # Copy all required assets to hirepilot + website
    required = [
        "hero.png",
        "dashboard.png",
        "resume-upload.png",
        "career-command-center.png",
        "job-discovery.png",
        "resume-intelligence.png",
        "career-knowledge-graph.png",
        "company-intelligence.png",
        "salary-intelligence.png",
        "resume-tailoring.png",
        "cover-letter-generation.png",
        "interview-preparation.png",
        "application-tracker.png",
        "career-memory.png",
        "weekly-report.png",
        "settings.png",
        "onboarding.png",
        "demo.gif",
        "social-preview.png",
    ]
    # light-mode is generated separately via CSS override of dashboard.html
    for name in required:
        src = OUT / name
        if not src.exists():
            raise SystemExit(f"Missing {src}")
        dest = ASSETS / name
        dest.write_bytes(src.read_bytes())
        if name.endswith(".png") and name not in {"hero.png", "social-preview.png"}:
            (WEB_SHOTS / name).write_bytes(src.read_bytes())
        if name == "demo.gif":
            (WEB_SHOTS / name).write_bytes(src.read_bytes())
        if name == "hero.png":
            (WEB_SHOTS / name).write_bytes(src.read_bytes())

    # Canonical + compatibility aliases
    aliases = {
        "company-research.png": "company-intelligence.png",
        "tailored-resume.png": "resume-tailoring.png",
        "application-dashboard.png": "application-tracker.png",
        "career-report.png": "weekly-report.png",
        "salary-analysis.png": "salary-intelligence.png",
        "career-profile.png": "career-knowledge-graph.png",
        "career-timeline.png": "application-tracker.png",
        "dark-mode.png": "dashboard.png",
    }
    for old, new in aliases.items():
        data = (ASSETS / new).read_bytes()
        (ASSETS / old).write_bytes(data)
        (WEB_SHOTS / old).write_bytes(data)

    # Light mode (prefer existing override capture if present)
    light_src = OUT / "light-mode.png"
    if not light_src.exists() and (PAGES / "light-mode.html").exists():
        chrome_shot(PAGES / "light-mode.html", light_src)
    if light_src.exists():
        data = light_src.read_bytes()
        (ASSETS / "light-mode.png").write_bytes(data)
        (WEB_SHOTS / "light-mode.png").write_bytes(data)

    # Also publish social preview to website
    (WEB_SHOTS / "social-preview.png").write_bytes((ASSETS / "social-preview.png").read_bytes())

    print(f"\nCopied {len(required)} assets → {ASSETS}")
    print(f"Synced website screenshots → {WEB_SHOTS}")


if __name__ == "__main__":
    main()
