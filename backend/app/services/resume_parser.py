import re
from pathlib import Path

from docx import Document
from pypdf import PdfReader


ROLE_KEYWORDS = (
    "Software Engineer",
    "Backend Engineer",
    "Frontend Engineer",
    "Full Stack Engineer",
    "Platform Engineer",
    "Cloud Engineer",
    "DevOps Engineer",
    "Site Reliability Engineer",
    "Data Engineer",
    "Data Scientist",
    "Machine Learning Engineer",
    "AI Engineer",
    "Security Engineer",
    "QA Engineer",
    "Automation Engineer",
    "Embedded Engineer",
    "Mobile Developer",
    "Game Developer",
    "Blockchain Engineer",
    "Product Manager",
    "Engineering Manager",
    "Technical Program Manager",
    "Product Designer",
    "UX Designer",
    "UI Designer",
    "Graphic Designer",
    "Researcher",
    "Solutions Architect",
    "Cloud Architect",
    "Consultant",
    "Business Analyst",
    "Technical Writer",
)

SKILL_TERMS = (
    "Python", "JavaScript", "TypeScript", "Java", "Go", "Rust", "C++", "C#", "React", "Next.js",
    "Node.js", "Django", "FastAPI", "Spring", "AWS", "Azure", "GCP", "Docker", "Kubernetes",
    "Terraform", "Linux", "GitHub Actions", "GitLab CI", "Jenkins", "SQL", "PostgreSQL", "MySQL",
    "MongoDB", "Redis", "Kafka", "Spark", "Airflow", "TensorFlow", "PyTorch", "Figma", "Sketch",
    "Design Systems", "UX Research", "Prototyping", "Product Strategy", "Roadmapping", "Agile",
    "Scrum", "Leadership", "Mentoring", "Stakeholder Management", "Technical Writing", "Testing",
    "Selenium", "Playwright", "Cypress", "Security", "Observability", "Prometheus", "Grafana",
)


class ResumeParser:
    def parse_file(self, path: Path) -> dict:
        text = self.extract_text(path)
        profile = self.extract_profile(text)
        graph = self.build_graph(profile)
        return {"text": text, "profile": profile, "graph": graph}

    def extract_text(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            reader = PdfReader(str(path))
            return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        if suffix == ".docx":
            document = Document(str(path))
            return "\n".join(paragraph.text for paragraph in document.paragraphs).strip()
        if suffix in {".txt", ".md", ".markdown"}:
            return path.read_text(encoding="utf-8", errors="ignore").strip()
        raise ValueError("Unsupported resume format. Upload PDF, DOCX, TXT, or Markdown.")

    def extract_profile(self, text: str) -> dict:
        normalized = re.sub(r"\s+", " ", text).strip()
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        name = self.infer_name(lines)
        skills = self.extract_terms(normalized, SKILL_TERMS)
        target_roles = self.infer_target_roles(normalized, lines)
        professional_title = self.infer_title(lines) or (target_roles[0] if target_roles else None)
        years = self.infer_years_experience(normalized)
        expected_salary = self.estimate_salary_lpa(years, target_roles)
        summary = self.infer_summary(lines, professional_title, skills)
        profile = {
            "name": name,
            "professional_title": professional_title,
            "summary": summary,
            "years_experience": years,
            "skills": skills,
            "target_roles": target_roles,
            "preferred_locations": self.infer_locations(normalized),
            "preferred_work_mode": self.infer_work_modes(normalized),
            "expected_ctc_lpa": expected_salary[0],
            "target_ctc_lpa": expected_salary[1],
            "raw_sections": self.extract_sections(text),
        }
        suggested = self.suggest_search_keywords(profile)
        profile["suggested_search_keywords"] = suggested
        profile["search_keywords"] = suggested
        return profile

    def suggest_search_keywords(self, profile: dict) -> list[str]:
        candidates: list[str] = []
        if profile.get("professional_title"):
            candidates.append(str(profile["professional_title"]).strip())
        candidates.extend(str(role).strip() for role in profile.get("target_roles") or [])
        candidates.extend(str(skill).strip() for skill in (profile.get("skills") or [])[:6])
        seen: set[str] = set()
        keywords: list[str] = []
        for candidate in candidates:
            normalized = re.sub(r"\s+", " ", candidate).strip()
            if not normalized:
                continue
            key = normalized.lower()
            if key in seen:
                continue
            seen.add(key)
            keywords.append(normalized)
        return keywords[:12]

    def infer_name(self, lines: list[str]) -> str:
        for line in lines[:8]:
            if "@" in line or re.search(r"https?://|linkedin|github|\+?\d", line, re.I):
                continue
            words = line.split()
            if 1 < len(words) <= 5 and all(word[:1].isupper() for word in words if word[:1].isalpha()):
                return line
        return "HirePilot User"

    def infer_title(self, lines: list[str]) -> str | None:
        for line in lines[:12]:
            if any(role.lower() in line.lower() for role in ROLE_KEYWORDS):
                return line[:120]
        return None

    def infer_target_roles(self, text: str, lines: list[str]) -> list[str]:
        found = self.extract_terms(text, ROLE_KEYWORDS)
        if found:
            senior = self.infer_senior_level(lines)
            return [f"Senior {role}" if senior and not role.lower().startswith(("senior", "lead", "staff", "principal")) else role for role in found[:5]]
        title = self.infer_title(lines)
        return [title] if title else ["Professional"]

    def infer_senior_level(self, lines: list[str]) -> bool:
        header = "\n".join(lines[:15])
        if re.search(r"\b(senior|lead|staff|principal|sr\.?)\b", header, flags=re.I):
            return True
        return bool(
            re.search(
                r"\b(engineering|product|program|technical|design)\s+manager\b",
                header,
                flags=re.I,
            )
        )

    def infer_years_experience(self, text: str) -> float | None:
        matches = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)", text, flags=re.I)
        if not matches:
            return None
        return max(float(match) for match in matches)

    def infer_locations(self, text: str) -> list[str]:
        locations = ["India", "Remote India", "Hybrid India"]
        for city in ("Bengaluru", "Bangalore", "Gurgaon", "Noida", "Delhi NCR", "Hyderabad", "Pune", "Mumbai", "Chennai"):
            if city.lower() in text.lower():
                locations.insert(0, city)
        return list(dict.fromkeys(locations))

    def infer_work_modes(self, text: str) -> list[str]:
        modes = []
        for mode in ("Remote", "Hybrid", "On-site"):
            if mode.lower() in text.lower():
                modes.append(mode)
        return modes or ["Remote", "Hybrid"]

    def extract_terms(self, text: str, terms: tuple[str, ...]) -> list[str]:
        found: list[str] = []
        for term in sorted(terms, key=len, reverse=True):
            if self._term_pattern(term).search(text):
                found.append(term)
        return found

    def _term_pattern(self, term: str) -> re.Pattern[str]:
        escaped = re.escape(term)
        if re.search(r"[^\w\s]", term):
            return re.compile(rf"(?<![\w#+./-]){escaped}(?![\w#+./-])", flags=re.I)
        return re.compile(rf"\b{escaped}\b", flags=re.I)

    def extract_sections(self, text: str) -> dict[str, str]:
        sections: dict[str, str] = {}
        current = "profile"
        sections[current] = []
        headings = {"experience", "projects", "education", "skills", "certifications", "awards", "publications", "summary"}
        for line in text.splitlines():
            key = line.strip().lower().rstrip(":")
            if key in headings:
                current = key
                sections[current] = []
                continue
            sections.setdefault(current, []).append(line)
        return {key: "\n".join(value).strip() for key, value in sections.items() if "\n".join(value).strip()}

    def infer_summary(self, lines: list[str], title: str | None, skills: list[str]) -> str:
        for line in lines[:20]:
            if len(line) > 90 and not re.search(r"@|https?://", line):
                return line[:500]
        skill_text = ", ".join(skills[:6]) if skills else "cross-functional professional experience"
        return f"{title or 'Professional'} with experience across {skill_text}."

    def estimate_salary_lpa(self, years: float | None, roles: list[str]) -> tuple[float | None, float | None]:
        if years is None:
            return None, None
        senior_role = any(term in " ".join(roles).lower() for term in ("senior", "lead", "staff", "principal", "manager"))
        base = 12 + years * 3
        if senior_role:
            base += 8
        return round(base, 1), round(base + 8, 1)

    def build_graph(self, profile: dict) -> dict[str, list[dict]]:
        nodes = []
        for role in profile.get("target_roles", []):
            nodes.append({"type": "role", "label": role, "evidence": ["Inferred from resume title and experience."]})
        for skill in profile.get("skills", []):
            nodes.append({"type": "skill", "label": skill, "evidence": ["Appears in uploaded resume."]})
        edges = [
            {"source": profile.get("name", "User"), "target": node["label"], "relationship": f"has_{node['type']}"}
            for node in nodes
        ]
        return {"nodes": nodes, "edges": edges}
