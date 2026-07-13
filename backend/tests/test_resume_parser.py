from pathlib import Path

from app.services.resume_parser import ResumeParser


def test_resume_parser_extracts_generic_profile_from_text(tmp_path: Path) -> None:
    resume = tmp_path / "resume.txt"
    resume.write_text(
        """
Sarah Khan
Senior Product Designer with 7 years of experience in Figma, UX Research, Design Systems, Prototyping, and Leadership.

Experience
Led design systems and user research for SaaS products.
""",
        encoding="utf-8",
    )

    parsed = ResumeParser().parse_file(resume)
    profile = parsed["profile"]

    assert profile["name"] == "Sarah Khan"
    assert "Senior Product Designer" in profile["target_roles"]
    assert "Figma" in profile["skills"]
    assert profile["years_experience"] == 7.0
    assert parsed["graph"]["nodes"]


def test_resume_parser_avoids_false_senior_from_managers_mention(tmp_path: Path) -> None:
    resume = tmp_path / "resume.txt"
    resume.write_text(
        """
Alex Rivera
Product Designer
UX/UI Designer with 3+ years of experience in Figma and Design Systems.

Experience
Designed flows for planners, contractors, and managers.
Stakeholder Management and Project Management across cross-functional teams.
""",
        encoding="utf-8",
    )

    parsed = ResumeParser().parse_file(resume)
    profile = parsed["profile"]

    assert profile["professional_title"] == "Product Designer"
    assert profile["target_roles"] == ["Product Designer", "UI Designer"]
    assert "Senior" not in profile["target_roles"][0]


def test_resume_parser_avoids_substring_skill_false_positives(tmp_path: Path) -> None:
    resume = tmp_path / "resume.txt"
    resume.write_text(
        """
Jamie Lee
Frontend Developer
Built dashboards with HTML, CSS, and JavaScript to align business goals with user experience.
Google UX Design certification.
""",
        encoding="utf-8",
    )

    parsed = ResumeParser().parse_file(resume)
    skills = parsed["profile"]["skills"]

    assert "JavaScript" in skills
    assert "Java" not in skills
    assert "Go" not in skills


def test_resume_parser_suggests_search_keywords_from_profile(tmp_path: Path) -> None:
    resume = tmp_path / "resume.txt"
    resume.write_text(
        """
Sarah Khan
Senior Product Designer
Experience with Figma, UX Research, and Design Systems.
""",
        encoding="utf-8",
    )

    profile = ResumeParser().parse_file(resume)["profile"]

    assert "Senior Product Designer" in profile["search_keywords"]
    assert "Figma" in profile["search_keywords"]
    assert profile["search_keywords"] == profile["suggested_search_keywords"]
