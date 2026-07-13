# HirePilot Image Assets

Branded placeholder images for the public README, social preview, and documentation.

**License:** Part of the HirePilot repository, released under the [MIT License](../LICENSE).

---

## Regenerate placeholders

```bash
python3 scripts/generate_placeholder_assets.py
```

This writes all files below with SiliconRoots dark-navy branding. Replace with real product captures before the launch announcement.

---

## Files

| File | Resolution | Purpose |
|------|------------|---------|
| `hero.png` | 1600×900 | README banner — first visual on GitHub |
| `social-preview.png` | 1280×640 | GitHub Open Graph / social sharing card |
| `demo.gif` | 1280×720 | Animated walkthrough placeholder |
| `dashboard.png` | 1440×900 | Morning briefing |
| `onboarding.png` | 1440×900 | Four-step onboarding |
| `resume-upload.png` | 1440×900 | Resume upload |
| `career-command-center.png` | 1440×900 | Daily recommendations |
| `job-discovery.png` | 1440×900 | Job list with filters |
| `resume-intelligence.png` | 1440×900 | Evidence engine |
| `company-research.png` | 1440×900 | Company intelligence |
| `interview-preparation.png` | 1440×900 | Interview prep |
| `tailored-resume.png` | 1440×900 | Tailored output |
| `application-dashboard.png` | 1440×900 | Application pipeline |
| `career-report.png` | 1440×900 | Weekly career report |

Architecture diagram: `docs/images/architecture.png` (1600×1000)

---

## Production specs

Full design specifications — palette, content, generation tips: [docs/IMAGE_ASSETS.md](../docs/IMAGE_ASSETS.md)

---

## GitHub setup

1. Upload `social-preview.png` under **Settings → General → Social preview**
2. Ensure README renders hero and screenshots correctly on `main`
3. Replace placeholders with real captures from `localhost:3000` before announcing

See also: [docs/REPOSITORY.md](../docs/REPOSITORY.md)
