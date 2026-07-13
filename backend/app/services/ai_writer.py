import httpx
from openai import OpenAI

from app.core.config import get_settings
from app.models.entities import Job
from app.services.markdown_format import strip_llm_preamble, strip_message_wrapper


class AIWriter:
    def __init__(self) -> None:
        settings = get_settings()
        self.settings = settings
        self.model = settings.openai_model
        self.client = OpenAI(api_key=settings.openai_api_key) if settings.llm_provider == "openai" and settings.openai_api_key else None

    PLACEHOLDER_MARKER = "Local LLM is not reachable yet"

    def generate_resume_markdown(self, job: Job, base_resume_text: str) -> tuple[str, list[str]]:
        prompt = self._base_prompt(job, base_resume_text) + """
Create a truthful ATS-optimized resume in Markdown for this job.

Output rules:
- Return ONLY the resume markdown. No intro sentence, no explanation.
- Start with the candidate name as a level-1 heading (# Name).
- Use ## section headings: Summary, Skills, Experience, Education (only sections supported by the resume).
- Use bullet lists with "- " for achievements and skills.
- Never invent metrics, dates, companies, titles, tools, or achievements.
- Preserve employment history and dates exactly from the base resume.
"""
        content = strip_llm_preamble(self._complete(prompt, num_predict=2048))
        keywords = self.extract_keywords(job.description)
        return content, keywords

    def generate_cover_letter(self, job: Job, base_resume_text: str) -> str:
        prompt = self._base_prompt(job, base_resume_text) + """
Write a personalized cover letter under 300 words.

Output rules:
- Return ONLY the cover letter text.
- Start with "Dear Hiring Manager," or a specific greeting if known.
- Mention the company and role naturally.
- Use specific, truthful experience from the resume.
- End with a professional sign-off and the candidate name.
"""
        return strip_llm_preamble(self._complete(prompt, num_predict=1024))

    def generate_recruiter_messages(self, job: Job, base_resume_text: str) -> dict[str, str]:
        base = self._base_prompt(job, base_resume_text)
        prompts = {
            "linkedin_connection": """
Write ONLY a LinkedIn connection request for this job opportunity.
Rules: under 280 characters, friendly and specific, no hashtags, no label, no quotes around the message.
Output the message text only.
""",
            "recruiter_dm": """
Write ONLY a recruiter direct message for this role.
Rules: under 120 words, specific to the company and role, professional tone, no subject line, no label.
Output the message text only.
""",
            "referral_request": """
Write ONLY a referral request message to a mutual connection at this company.
Rules: under 120 words, polite and concise, mention the role, no label.
Output the message text only.
""",
            "hiring_manager_email": """
Write ONLY a hiring manager outreach email for this role.
Rules: under 180 words, include Subject: line on the first line, then blank line, then email body with greeting and sign-off.
Output the email only.
""",
        }
        return {
            key: strip_message_wrapper(self._complete(base + prompt, num_predict=768))
            for key, prompt in prompts.items()
        }

    def extract_keywords(self, description: str) -> list[str]:
        lower = description.lower()
        common_terms = [
            "python", "javascript", "typescript", "java", "go", "react", "node.js", "aws", "azure", "gcp",
            "kubernetes", "terraform", "figma", "design systems", "product management", "data science",
            "machine learning", "security", "qa", "automation", "leadership", "research", "writing",
        ]
        return [term for term in common_terms if term in lower]

    def _base_prompt(self, job: Job, base_resume_text: str) -> str:
        return f"""
You are SiliconRoots HirePilot, a truthful local AI career engineer.

Job:
Company: {job.company}
Role: {job.role}
Location: {job.location}
Description:
{job.description[:6000]}

Base resume:
{base_resume_text[:8000]}
"""

    def _complete(self, prompt: str, *, num_predict: int = 1024) -> str:
        if self.settings.llm_provider == "ollama":
            response = self._complete_with_ollama(prompt, num_predict=num_predict)
            if response:
                return response
            return self._deterministic_fallback()
        if not self.client:
            return self._deterministic_fallback()
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You write precise, truthful job application material. Follow output format rules exactly."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.35,
        )
        return response.choices[0].message.content or ""

    def _complete_with_ollama(self, prompt: str, *, num_predict: int = 1024) -> str | None:
        for attempt in range(2):
            try:
                response = httpx.post(
                    f"{self.settings.ollama_base_url}/api/generate",
                    json={
                        "model": self.settings.ollama_model,
                        "prompt": "You write precise, truthful job application material. Follow output format rules exactly.\n\n" + prompt,
                        "stream": False,
                        "options": {"temperature": 0.35, "num_predict": num_predict},
                    },
                    timeout=httpx.Timeout(240.0, connect=20.0),
                )
                response.raise_for_status()
                text = (response.json().get("response") or "").strip()
                if text:
                    return text
            except Exception:
                if attempt == 0:
                    continue
                return None
        return None

    def _deterministic_fallback(self) -> str:
        return (
            f"{self.PLACEHOLDER_MARKER}. HirePilot prepared this deterministic placeholder. "
            "Start Ollama and pull the configured model to enable local AI generation."
        )

    @classmethod
    def is_placeholder(cls, content: str | None) -> bool:
        return bool(content and cls.PLACEHOLDER_MARKER in content)
