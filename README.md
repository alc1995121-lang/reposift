<div align="center">

# RepoSift

**Give AI coding agents the right repository context, not the whole repository.**

[![CI](https://github.com/alc1995121-lang/reposift/actions/workflows/ci.yml/badge.svg)](https://github.com/alc1995121-lang/reposift/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-2ea44f)](LICENSE)

[中文说明](README.zh-CN.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md)

</div>

RepoSift is a small, local-first CLI that turns a repository and a task description into a compact Markdown or JSON context bundle. It ranks useful files, stays inside a token budget, skips binary and sensitive files, and redacts common secrets before anything reaches an AI coding agent.

It sends no data anywhere and has zero runtime dependencies.

## Why RepoSift?

Pasting an entire repository into an AI tool is slow, expensive, and risky. Selecting files by hand is tedious and easy to get wrong. RepoSift creates a reviewable middle layer:

```text
repository + task
        |
        v
 discover -> filter -> rank -> redact -> fit budget
                                            |
                                            v
                               context.md or context.json
```

## Quick start

The Python package lives in the [`reposift/`](reposift/) subdirectory of this repository.

Requires Python 3.10 or newer.

```bash
pipx install "git+https://github.com/alc1995121-lang/reposift.git#subdirectory=reposift"
reposift . --query "fix OAuth refresh token race" --budget 12000 -o context.md
```

After the package is published to PyPI, use `pipx install reposift`. For development:

```bash
git clone https://github.com/alc1995121-lang/reposift.git
cd reposift/reposift
python -m pip install -e .
reposift . -q "add JSON output" -o context.md
```

The output starts with a transparent selection manifest:

```markdown
## Selection

| File | Score | Why | Tokens |
| --- | ---: | --- | ---: |
| `src/auth/session.py` | 72 | 1 path match, 11 content matches | 834 |
| `tests/test_session.py` | 35 | 8 content matches | 621 |
```

Review `context.md`, then attach or paste it into the coding agent you already use.
Write generated context outside the scanned repository, or add its path to your ignore rules, so an old bundle does not become input to the next run.

## Commands

```text
reposift [PATH] [options]

  -q, --query TEXT          Task used to rank files
  -b, --budget TOKENS       Approximate token budget (default: 8000)
      --max-files N         Maximum selected files (default: 40)
      --max-file-bytes N    Read limit per file (default: 128000)
  -f, --format FORMAT       markdown or json
  -o, --output FILE         Write to a file instead of stdout
      --version             Print the installed version
```

Examples:

```bash
# Pipe context to another local tool
reposift ~/code/my-app -q "why does checkout retry twice?" | your-agent

# Produce structured context for automation
reposift . -q "review authorization boundaries" -f json -o context.json

# Inspect a small, deterministic bundle
reposift . -q "release workflow" -b 4000 --max-files 12
```

## GitHub Actions

Use RepoSift from a workflow in the same repository:

```yaml
- uses: actions/checkout@v4
- uses: alc1995121-lang/reposift/reposift@main
  with:
    query: "${{ github.event.issue.title }} ${{ github.event.issue.body }}"
    budget: "8000"
    output: reposift-context.md
- uses: actions/upload-artifact@v4
  with:
    name: reposift-context
    path: reposift-context.md
```

Treat generated bundles as sensitive build artifacts. Review them before sending them to any third-party service.

## Safety defaults

RepoSift skips common dependency, build, cache, and VCS directories. It also:

- uses `git ls-files` when available, so `.gitignore` is honored;
- excludes `.env`, private keys, certificates, and common credential filenames;
- skips binary files and symlinks that resolve outside the repository;
- redacts common OpenAI, GitHub, AWS, Slack, JWT, Bearer-token, PEM private-key, password, and secret patterns;
- processes everything locally and performs no network requests.

Redaction is a backstop, not a formal secret-scanning guarantee. Always review generated context before sharing it.

## How ranking works

RepoSift deliberately uses an explainable lexical ranker rather than an embedding service. Query terms found in paths receive the strongest weight, content matches add relevance, and repository anchors such as `README.md`, `pyproject.toml`, and `package.json` receive a small baseline boost. Ties resolve by path, making output deterministic.

Token counts are dependency-free estimates based on UTF-8 byte length. They are useful for setting a rough ceiling but will differ from model-specific tokenizers.

## Project status

RepoSift is an alpha release. The current focus is reliable local context selection; the public [roadmap](ROADMAP.md) covers ignore rules, language-aware symbol extraction, and integrations. Bugs and small, testable contributions are welcome.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution workflow and [SECURITY.md](SECURITY.md) for private vulnerability reporting guidance.

## License

[MIT](LICENSE)
