# Contributing to RepoSift

Thanks for improving RepoSift. Small, focused pull requests with tests are the easiest to review and merge.

## Set up the project

```bash
git clone https://github.com/alc1995121-lang/reposift.git
cd reposift/reposift
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"
pytest
```

## Before opening a pull request

1. Open an issue first for behavior changes or features larger than a small fix.
2. Keep the change focused and include tests for observable behavior.
3. Run `ruff check src tests` and `pytest`.
4. Update user-facing documentation when flags or behavior change.
5. Never commit real credentials or generated context containing private code.

## Design principles

- Local-first: core operation must not require a network connection.
- Reviewable: users should understand why each file was selected.
- Safe defaults: sensitive files stay out unless a future explicit mechanism says otherwise.
- Lightweight: optional sophistication must not make basic installation heavy.
- Deterministic: the same repository, task, and options should produce the same selection.

## Reporting issues

Use the bug template and include your operating system, Python version, command, expected result, and a minimal public reproduction. Follow [SECURITY.md](SECURITY.md) for vulnerabilities or accidental secret exposure.
