#!/usr/bin/env python3
"""Generate branded placeholder images for HirePilot OSS documentation."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "images"
DOCS_IMAGES = ROOT / "docs" / "images"

BG = (8, 15, 35)
SURFACE = (15, 23, 42)
ACCENT = (59, 130, 246)
ACCENT_SOFT = (147, 197, 253)
TEXT = (226, 232, 240)
MUTED = (148, 163, 184)
BORDER = (30, 41, 59)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def gradient_bg(size: tuple[int, int]) -> Image.Image:
    img = Image.new("RGB", size, BG)
    draw = ImageDraw.Draw(img)
    w, h = size
    for y in range(h):
        ratio = y / max(h - 1, 1)
        r = int(BG[0] + (SURFACE[0] - BG[0]) * ratio * 0.35)
        g = int(BG[1] + (SURFACE[1] - BG[1]) * ratio * 0.35)
        b = int(BG[2] + (SURFACE[2] - BG[2]) * ratio * 0.35)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    return img


def draw_badge(draw: ImageDraw.ImageDraw, xy: tuple[int, int], label: str) -> None:
    x, y = xy
    f = font(18)
    bbox = draw.textbbox((0, 0), label, font=f)
    pad_x, pad_y = 14, 8
    w = bbox[2] - bbox[0] + pad_x * 2
    h = bbox[3] - bbox[1] + pad_y * 2
    draw.rounded_rectangle((x, y, x + w, y + h), radius=999, fill=(59, 130, 246, 40), outline=ACCENT, width=1)
    draw.text((x + pad_x, y + pad_y - 2), label, fill=ACCENT_SOFT, font=f)


def draw_mock_window(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], title: str) -> None:
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=24, fill=SURFACE, outline=BORDER, width=2)
    draw.rounded_rectangle((x1, y1, x2, y1 + 48), radius=24, fill=(20, 30, 55), outline=BORDER, width=1)
    for i, color in enumerate([(239, 68, 68), (250, 204, 21), (34, 197, 94)]):
        draw.ellipse((x1 + 18 + i * 22, y1 + 16, x1 + 30 + i * 22, y1 + 28), fill=color)
    draw.text((x1 + 90, y1 + 12), title, fill=MUTED, font=font(20))


def screenshot_placeholder(name: str, title: str, subtitle: str, size: tuple[int, int] = (1440, 900)) -> Image.Image:
    img = gradient_bg(size)
    draw = ImageDraw.Draw(img)
    w, h = size
    draw_badge(draw, (56, 48), "SiliconRoots · HirePilot")
    draw.text((56, 96), title, fill=TEXT, font=font(54, bold=True))
    draw.text((56, 168), subtitle, fill=MUTED, font=font(28))
    draw_mock_window(draw, (80, 240, w - 80, h - 80), name)
    draw.text((120, 320), "Placeholder screenshot", fill=ACCENT_SOFT, font=font(34, bold=True))
    draw.text((120, 380), "Replace with a real product capture before launch.", fill=MUTED, font=font(24))
    draw.text((120, h - 120), "See docs/IMAGE_ASSETS.md for production specs", fill=(100, 116, 139), font=font(20))
    return img


def hero_image() -> Image.Image:
    size = (1600, 900)
    img = gradient_bg(size)
    draw = ImageDraw.Draw(img)
    draw.ellipse((980, -120, 1580, 480), fill=(59, 130, 246, 30))
    draw_badge(draw, (80, 80), "MIT License · Open Source")
    draw.text((80, 140), "HirePilot", fill=TEXT, font=font(92, bold=True))
    draw.text((80, 250), "Your Personal AI Career Operating System", fill=ACCENT_SOFT, font=font(36))
    draw.text(
        (80, 330),
        "Parse once. Discover everywhere. Tailor with evidence. Run locally.",
        fill=MUTED,
        font=font(28),
    )
    draw_mock_window(draw, (720, 180, 1520, 820), "Career Command Center")
    draw.text((760, 260), "Morning briefing · Match scores · Next actions", fill=TEXT, font=font(26, bold=True))
    draw.rounded_rectangle((760, 320, 1480, 420), radius=16, fill=(20, 30, 55), outline=BORDER)
    draw.text((790, 350), "72 excellent matches · 1 recommended apply today", fill=ACCENT_SOFT, font=font(24))
    draw.rounded_rectangle((760, 450, 1110, 560), radius=16, fill=(20, 30, 55), outline=BORDER)
    draw.rounded_rectangle((1140, 450, 1480, 560), radius=16, fill=(20, 30, 55), outline=BORDER)
    draw.text((790, 490), "Interview prep", fill=MUTED, font=font(22))
    draw.text((1170, 490), "Salary fit", fill=MUTED, font=font(22))
    return img


def social_preview() -> Image.Image:
    size = (1280, 640)
    img = gradient_bg(size)
    draw = ImageDraw.Draw(img)
    draw_badge(draw, (72, 72), "MIT License")
    draw.text((72, 130), "HirePilot", fill=TEXT, font=font(78, bold=True))
    draw.text((72, 230), "Local-first AI Career OS", fill=ACCENT_SOFT, font=font(34))
    draw.text((72, 300), "Docker · FastAPI · Next.js · PostgreSQL", fill=MUTED, font=font(24))
    draw_mock_window(draw, (700, 90, 1210, 550), "github.com/siliconroots/hirepilot")
    return img


def architecture_diagram() -> Image.Image:
    size = (1600, 1000)
    img = gradient_bg(size)
    draw = ImageDraw.Draw(img)
    draw.text((80, 60), "HirePilot Architecture", fill=TEXT, font=font(48, bold=True))
    draw.text((80, 120), "Local-first stack running on your machine via Docker Compose", fill=MUTED, font=font(24))

    boxes = [
        (120, 220, 320, 300, "User"),
        (420, 220, 680, 300, "Next.js Frontend"),
        (780, 220, 1040, 300, "FastAPI Backend"),
        (120, 420, 380, 500, "PostgreSQL"),
        (420, 420, 680, 500, "Redis"),
        (780, 420, 1040, 500, "Celery Workers"),
        (120, 620, 380, 700, "Ollama LLM"),
        (420, 620, 680, 700, "Playwright"),
        (780, 620, 1100, 700, "Job Sources"),
    ]
    for x1, y1, x2, y2, label in boxes:
        draw.rounded_rectangle((x1, y1, x2, y2), radius=16, fill=SURFACE, outline=ACCENT, width=2)
        tw = draw.textlength(label, font=font(22, bold=True))
        draw.text(((x1 + x2 - tw) / 2, y1 + 28), label, fill=TEXT, font=font(22, bold=True))

    arrows = [
        ((320, 260), (420, 260)),
        ((680, 260), (780, 260)),
        ((910, 300), (910, 420)),
        ((910, 500), (910, 620)),
        ((250, 500), (250, 620)),
        ((530, 500), (530, 620)),
    ]
    for start, end in arrows:
        draw.line([start, end], fill=ACCENT_SOFT, width=3)
    return img


def demo_gif() -> None:
    frames = []
    titles = ["Upload resume", "Review profile", "Run discovery", "Prepare application"]
    for i, title in enumerate(titles):
        frame = screenshot_placeholder("demo", f"Demo · Step {i + 1}/4", title, (1280, 720))
        draw = ImageDraw.Draw(frame)
        draw.rounded_rectangle((80, 620, 1200, 680), radius=12, fill=SURFACE, outline=ACCENT)
        progress = (i + 1) / len(titles)
        draw.rounded_rectangle((80, 620, 80 + int(1120 * progress), 680), radius=12, fill=ACCENT)
        frames.append(frame.convert("P", palette=Image.ADAPTIVE))
    out = ASSETS / "demo.gif"
    frames[0].save(
        out,
        save_all=True,
        append_images=frames[1:],
        duration=900,
        loop=0,
        disposal=2,
    )


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    DOCS_IMAGES.mkdir(parents=True, exist_ok=True)

    hero_image().save(ASSETS / "hero.png", optimize=True)
    social_preview().save(ASSETS / "social-preview.png", optimize=True)
    architecture_diagram().save(DOCS_IMAGES / "architecture.png", optimize=True)

    screenshots = {
        "dashboard.png": ("Dashboard", "Morning briefing with match scores and next actions"),
        "onboarding.png": ("Onboarding", "Four-step setup from resume upload to discovery"),
        "resume-upload.png": ("Resume Upload", "Drag-and-drop parsing for PDF, DOCX, TXT, Markdown"),
        "career-command-center.png": ("Career Command Center", "What to apply to today and why"),
        "job-discovery.png": ("Job Discovery", "Multi-source listings with location filters"),
        "resume-intelligence.png": ("Resume Intelligence", "Evidence mapping with confidence scores"),
        "company-research.png": ("Company Research", "Local company intelligence per role"),
        "interview-preparation.png": ("Interview Preparation", "Role-specific questions and talking points"),
        "tailored-resume.png": ("Tailored Resume", "Job-specific resume and cover letter output"),
        "application-dashboard.png": ("Application Pipeline", "Wishlist through offer — you stay in control"),
        "career-report.png": ("Career Report", "Weekly insights and learning recommendations"),
    }
    for filename, (title, subtitle) in screenshots.items():
        screenshot_placeholder(filename.replace(".png", ""), title, subtitle).save(ASSETS / filename, optimize=True)

    demo_gif()
    print(f"Generated {len(screenshots) + 4} assets in {ASSETS} and {DOCS_IMAGES}")


if __name__ == "__main__":
    main()
