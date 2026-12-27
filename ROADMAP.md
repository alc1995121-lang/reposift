# Roadmap

RepoSift's scope is intentionally narrow: produce compact, reviewable repository context without a hosted service.

## 0.1 - Foundation

- [x] Git-aware file discovery
- [x] Explainable task-based ranking
- [x] Approximate token budgets
- [x] Secret redaction and sensitive-path exclusions
- [x] Markdown and JSON output
- [x] Reusable GitHub Action

## 0.2 - Repository controls

- [ ] Add `.reposiftignore` with documented precedence
- [ ] Add explicit include and exclude patterns
- [ ] Add a `--dry-run` selection table without file content
- [ ] Publish packages to PyPI and Homebrew

## 0.3 - Smarter local selection

- [ ] Extract symbols with optional Tree-sitter support
- [ ] Follow imports to include direct dependencies
- [ ] Let users pin architectural and policy files
- [ ] Add model-specific tokenizers as optional extras

## 0.4 - Maintainer workflows

- [ ] Add a pull request review bundle preset
- [ ] Add an issue triage bundle preset
- [ ] Add release-note context generation
- [ ] Publish reusable workflows for GitHub and GitLab

Priorities are shaped through issues and real usage. Please open a proposal before starting a large feature.
