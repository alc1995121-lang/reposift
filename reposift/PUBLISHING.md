# Publishing RepoSift 0.1.0

Replace the placeholders in these files before the first public push:

- `pyproject.toml`: `YOUR_NAME`, `YOUR_GITHUB_USERNAME`
- `LICENSE`: `YOUR_NAME`
- `README.md`: `YOUR_GITHUB_USERNAME`
- `action.yml`: `YOUR_GITHUB_USERNAME`
- `CODE_OF_CONDUCT.md`: `YOUR_CONTACT_EMAIL`

## Create the GitHub repository

Create a new public GitHub repository named `reposift` with no README, license, or `.gitignore`, then run:

```bash
cd reposift
git init -b main
git add .
git commit -m "feat: initial RepoSift release"
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/reposift.git
git push -u origin main
```

In GitHub repository settings, enable Issues, Discussions, private vulnerability reporting, and the Actions workflow permissions required by the CI badge. Add the topics `ai`, `llm`, `coding-agent`, `developer-tools`, `context-engineering`, and `python`.

## Make the first release

1. Run `python -m build` and test the artifacts in a clean virtual environment.
2. Create a GitHub release named `v0.1.0` using the contents of `CHANGELOG.md`.
3. Attach `dist/reposift-0.1.0-py3-none-any.whl` and `dist/reposift-0.1.0.tar.gz`.
4. Publish to TestPyPI, install from TestPyPI in a clean environment, then publish to PyPI only after the installation test passes.
5. Replace the GitHub Action reference in the README with a tagged immutable release when the repository owner is known.

## First 30 days of legitimate traction

1. Publish a 60-second terminal demo showing a task, the generated manifest, and a redacted example.
2. Open three well-scoped issues from `ROADMAP.md` and label them `good first issue`, `help wanted`, and `documentation` only where accurate.
3. Share the announcement in communities where local developer tooling and AI coding workflows are already discussed. Ask for a concrete workflow to test, not a star.
4. Submit to relevant curated lists only when their submission rules fit the project.
5. Respond to issues and pull requests promptly, keep a public changelog, and release fixes with clear notes.
6. Track real GitHub Stars, forks, unique contributors, issues, merged pull requests, package downloads, and workflow users. Use only these live numbers in grant applications.

No number of stars guarantees selection for Codex for Open Source. The application is stronger when it presents real maintenance work, adoption, and ecosystem value.
