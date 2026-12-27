# Changelog

All notable changes to RepoSift are documented here.

## 0.2.0 - 2026-12-27


- Replaced the placeholder root README with full project documentation and
  moved the license, changelog, contributing, security, roadmap, and code of
  conduct documents to the repository root.
- Fixed install instructions for the `reposift/` package subdirectory and
  corrected repository links and package metadata.
- Added a GitHub Actions CI workflow running the test suite and Ruff on
  Python 3.10-3.13.
- Chinese/Japanese/Korean queries now rank files: CJK query text is indexed
  as character bigrams instead of being ignored.
- Secret redaction now also covers JWTs, Slack tokens, `Authorization:
  Bearer` tokens, and PEM private key blocks.
- Added issue and pull request templates.
- Verified locally: test suite passes, Ruff clean, CLI runs end to end.


## 0.1.0 - 2026-08-12

Initial public release.

- Added local, Git-aware repository file discovery.
- Added task-based, explainable file ranking.
- Added approximate token budgets and deterministic truncation.
- Added sensitive-path exclusions and common-secret redaction.
- Added Markdown and JSON context output.
- Added a reusable GitHub Action, tests, CI, issue templates, and contributor documentation.
