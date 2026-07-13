import html
import re


def strip_llm_preamble(text: str) -> str:
    lines = [line.rstrip() for line in text.strip().splitlines()]
    if not lines:
        return text.strip()

    start = 0
    for index, line in enumerate(lines):
        stripped = line.strip()
        lower = stripped.lower()
        if stripped.startswith("#"):
            start = index
            break
        if stripped.startswith("**") and stripped.endswith("**") and len(stripped) < 80:
            start = index
            break
        if lower.startswith(("dear ", "hi ", "hello ")):
            start = index
            break
        if re.match(r"^[A-Z][a-z]+ [A-Z][a-z]+$", stripped):
            start = index
            break

    cleaned = "\n".join(lines[start:]).strip()
    return cleaned or text.strip()


def strip_message_wrapper(text: str) -> str:
    cleaned = strip_llm_preamble(text).strip()
    cleaned = re.sub(r'^["\']|["\']$', "", cleaned.strip())
    cleaned = re.sub(r"^(LinkedIn connection request|Recruiter DM|Referral request|Hiring manager email)\s*:?\s*",
                     "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip()


def inline_markdown(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)
    return escaped


def markdown_to_html(markdown: str) -> str:
    body = strip_llm_preamble(markdown)
    lines = body.splitlines()
    html_parts: list[str] = []
    in_ul = False

    def close_ul() -> None:
        nonlocal in_ul
        if in_ul:
            html_parts.append("</ul>")
            in_ul = False

    for raw_line in lines:
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped:
            close_ul()
            continue

        if stripped.startswith("# "):
            close_ul()
            html_parts.append(f"<h1>{inline_markdown(stripped[2:])}</h1>")
        elif stripped.startswith("## "):
            close_ul()
            html_parts.append(f"<h2>{inline_markdown(stripped[3:])}</h2>")
        elif stripped.startswith("### "):
            close_ul()
            html_parts.append(f"<h3>{inline_markdown(stripped[4:])}</h3>")
        elif stripped.startswith("- ") or stripped.startswith("* "):
            if not in_ul:
                html_parts.append("<ul>")
                in_ul = True
            html_parts.append(f"<li>{inline_markdown(stripped[2:])}</li>")
        else:
            close_ul()
            html_parts.append(f"<p>{inline_markdown(stripped)}</p>")

    close_ul()

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @page {{ size: A4; margin: 18mm 16mm; }}
  body {{
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 10.5pt;
    line-height: 1.45;
    color: #111827;
  }}
  h1 {{
    font-size: 22pt;
    font-weight: 700;
    margin: 0 0 4pt;
    letter-spacing: -0.02em;
  }}
  h2 {{
    font-size: 11pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #1d4ed8;
    margin: 16pt 0 6pt;
    border-bottom: 1px solid #dbeafe;
    padding-bottom: 4pt;
  }}
  h3 {{ font-size: 11pt; margin: 10pt 0 4pt; }}
  p {{ margin: 0 0 6pt; }}
  ul {{ margin: 0 0 8pt 16pt; padding: 0; }}
  li {{ margin: 0 0 4pt; }}
  strong {{ font-weight: 700; }}
</style>
</head>
<body>
{"".join(html_parts)}
</body>
</html>"""
