## Release title

vX.Y.Z — Short descriptive title

## Summary

<!-- 2–3 sentences: what this release delivers and who it helps -->

## Highlights

- 

## What's new

- 

## Improvements

- 

## Fixes

- 

## Breaking changes

None.

<!-- If breaking: list changes and migration steps -->

## Upgrade

```bash
git pull origin main
docker compose down
docker compose up --build -d
```

Open http://localhost:3000 — your local PostgreSQL data persists unless you ran `docker compose down -v`.

## Full changelog

[CHANGELOG.md](https://github.com/siliconroots/hirepilot/blob/main/CHANGELOG.md)

## License

HirePilot is free and open source under the [MIT License](https://github.com/siliconroots/hirepilot/blob/main/LICENSE).

---

## Release checklist

- [ ] [CHANGELOG.md](https://github.com/siliconroots/hirepilot/blob/main/CHANGELOG.md) updated
- [ ] Version tag created (`vX.Y.Z`)
- [ ] Release notes reviewed
- [ ] Placeholder README assets replaced (if launching publicly)
- [ ] GitHub social preview set to `assets/images/social-preview.png`

## First-time users

```bash
git clone https://github.com/siliconroots/hirepilot.git
cd hirepilot
cp .env.example .env
docker compose up --build
```

Upload your resume at http://localhost:3000 — no account required.
