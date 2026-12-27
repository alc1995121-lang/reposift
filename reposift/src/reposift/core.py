"""Repository discovery, ranking, redaction, and rendering."""

from __future__ import annotations

import json
import math
import os
import re
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

DEFAULT_EXCLUDED_DIRS = {
    ".git",
    ".hg",
    ".idea",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    ".vscode",
    "__pycache__",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "target",
    "vendor",
}

EXCLUDED_FILENAMES = {
    ".env",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    "id_rsa",
}

TEXT_EXTENSIONS = {
    ".c", ".cc", ".cfg", ".conf", ".cpp", ".cs", ".css", ".csv",
    ".dockerfile", ".editorconfig", ".env.example", ".go", ".graphql",
    ".h", ".hpp", ".html", ".ini", ".java", ".js", ".json", ".jsx",
    ".kt", ".kts", ".lock", ".lua", ".md", ".mjs", ".php", ".properties",
    ".proto", ".ps1", ".py", ".rb", ".rs", ".rst", ".scss", ".sh",
    ".sql", ".svelte", ".swift", ".toml", ".ts", ".tsx", ".txt", ".vue",
    ".xml", ".yaml", ".yml", ".zig",
}

LANGUAGE_BY_SUFFIX = {
    ".c": "c", ".cc": "cpp", ".cpp": "cpp", ".cs": "csharp",
    ".css": "css", ".go": "go", ".h": "c", ".hpp": "cpp",
    ".html": "html", ".java": "java", ".js": "javascript",
    ".json": "json", ".jsx": "jsx", ".kt": "kotlin", ".lua": "lua",
    ".md": "markdown", ".php": "php", ".proto": "protobuf",
    ".ps1": "powershell", ".py": "python", ".rb": "ruby", ".rs": "rust",
    ".scss": "scss", ".sh": "bash", ".sql": "sql", ".svelte": "svelte",
    ".swift": "swift", ".toml": "toml", ".ts": "typescript",
    ".tsx": "tsx", ".vue": "vue", ".xml": "xml", ".yaml": "yaml",
    ".yml": "yaml", ".zig": "zig",
}

SECRET_PATTERNS = (
    re.compile(r"(?<![A-Za-z0-9_])sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"(?<![A-Za-z0-9_])(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}"),
    re.compile(r"(?<![A-Z0-9])AKIA[A-Z0-9]{16}(?![A-Z0-9])"),
    re.compile(
        r"(?i)(\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|password|secret)\b"
        r"\s*[:=]\s*[\"']?)([^\s\"'#]{8,})"
    ),
    # JSON Web Tokens (header.payload.signature, base64url)
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"),
    # Slack tokens
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    # Authorization: Bearer <token>
    re.compile(r"(?i)(\bBearer\s+)([A-Za-z0-9._~+/=-]{16,})"),
    # PEM private key blocks
    re.compile(
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",
        re.DOTALL,
    ),
)


@dataclass(frozen=True)
class BundleFile:
    path: str
    score: int
    reason: str
    estimated_tokens: int
    redactions: int
    content: str
    truncated: bool = False


@dataclass(frozen=True)
class Bundle:
    root: str
    query: str
    token_budget: int
    estimated_tokens: int
    discovered_files: int
    skipped_files: int
    redactions: int
    files: tuple[BundleFile, ...]


@dataclass(frozen=True)
class _Candidate:
    path: str
    content: str
    score: int
    reason: str
    redactions: int


def estimate_tokens(text: str) -> int:
    """Return a conservative, tokenizer-free token estimate."""
    return max(1, math.ceil(len(text.encode("utf-8")) / 4))


def _git_files(root: Path) -> list[Path] | None:
    if not (root / ".git").exists():
        return None
    try:
        result = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=root,
            check=True,
            capture_output=True,
            timeout=10,
        )
    except (FileNotFoundError, subprocess.SubprocessError):
        return None

    paths = []
    for raw_path in result.stdout.split(b"\0"):
        if raw_path:
            paths.append(root / os.fsdecode(raw_path))
    return paths


def _walk_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for current_root, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in DEFAULT_EXCLUDED_DIRS)
        current = Path(current_root)
        files.extend(current / name for name in sorted(names))
    return files


def discover_files(root: Path) -> list[Path]:
    """Discover repository files, honoring .gitignore when Git is available."""
    files = _git_files(root)
    return files if files is not None else _walk_files(root)


def _is_sensitive_path(relative: Path) -> bool:
    name = relative.name.lower()
    if name in EXCLUDED_FILENAMES or name.endswith((".pem", ".key", ".p12", ".pfx")):
        return True
    return name.startswith(".env.") and name != ".env.example"


def _looks_textual(path: Path, sample: bytes) -> bool:
    suffix = path.suffix.lower()
    if suffix in TEXT_EXTENSIONS or path.name.lower() in {
        "dockerfile", "gemfile", "makefile", "procfile", "readme", "license"
    }:
        return b"\0" not in sample
    if b"\0" in sample:
        return False
    if not sample:
        return True
    printable = sum(byte in b"\t\n\r" or 32 <= byte <= 126 or byte >= 128 for byte in sample)
    return printable / len(sample) >= 0.85


def redact_secrets(content: str) -> tuple[str, int]:
    count = 0
    redacted = content
    for pattern in SECRET_PATTERNS:
        if pattern.groups == 2:
            redacted, matches = pattern.subn(r"\1[REDACTED]", redacted)
        else:
            redacted, matches = pattern.subn("[REDACTED]", redacted)
        count += matches
    return redacted, count


def _query_terms(query: str) -> list[str]:
    terms = {term.lower() for term in re.findall(r"[A-Za-z0-9_./-]{2,}", query)}
    # CJK text has no word spaces, so index character bigrams (and the full
    # run when short) to let Chinese/Japanese/Korean queries rank files.
    for run in re.findall(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]+", query):
        if len(run) <= 4:
            terms.add(run)
        terms.update(run[i : i + 2] for i in range(len(run) - 1))
    return sorted(terms, key=len, reverse=True)


def _rank(path: str, content: str, terms: list[str]) -> tuple[int, str]:
    lower_path = path.lower()
    lower_content = content.lower()
    path_hits = sum(1 for term in terms if term in lower_path)
    content_hits = sum(min(lower_content.count(term), 8) for term in terms)

    filename = Path(path).name.lower()
    anchor = filename in {
        "agents.md", "cargo.toml", "go.mod", "package.json", "pyproject.toml",
        "readme.md", "requirements.txt",
    }
    score = path_hits * 30 + content_hits * 3 + (8 if anchor else 0)
    if "/test" in f"/{lower_path}" or filename.startswith("test_"):
        score += 2
    if not terms:
        score += 4 if anchor else 1

    reasons = []
    if path_hits:
        reasons.append(f"{path_hits} path match(es)")
    if content_hits:
        reasons.append(f"{content_hits} content match(es)")
    if anchor:
        reasons.append("repository anchor")
    return score, ", ".join(reasons) or "baseline context"


def _safe_relative(path: Path, root: Path) -> Path | None:
    try:
        resolved = path.resolve(strict=True)
        return resolved.relative_to(root)
    except (FileNotFoundError, OSError, ValueError):
        return None


def _read_candidate(
    path: Path,
    root: Path,
    terms: list[str],
    max_file_bytes: int,
) -> _Candidate | None:
    relative = _safe_relative(path, root)
    if relative is None or _is_sensitive_path(relative):
        return None
    if any(part in DEFAULT_EXCLUDED_DIRS for part in relative.parts):
        return None

    try:
        size = path.stat().st_size
        with path.open("rb") as handle:
            raw = handle.read(max_file_bytes + 1)
    except (OSError, PermissionError):
        return None

    sample = raw[:4096]
    if not _looks_textual(path, sample):
        return None

    truncated = size > max_file_bytes
    raw = raw[:max_file_bytes]
    content = raw.decode("utf-8", errors="replace")
    if truncated:
        content += "\n[RepoSift truncated this file]\n"
    content, redactions = redact_secrets(content)
    relative_text = relative.as_posix()
    score, reason = _rank(relative_text, content, terms)
    return _Candidate(relative_text, content, score, reason, redactions)


def build_bundle(
    root: str | Path = ".",
    *,
    query: str = "",
    token_budget: int = 8_000,
    max_files: int = 40,
    max_file_bytes: int = 128_000,
) -> Bundle:
    """Build a ranked context bundle from a repository directory."""
    if token_budget < 512:
        raise ValueError("token_budget must be at least 512")
    if max_files < 1:
        raise ValueError("max_files must be at least 1")
    if max_file_bytes < 1_024:
        raise ValueError("max_file_bytes must be at least 1024")

    root_path = Path(root).expanduser().resolve(strict=True)
    if not root_path.is_dir():
        raise ValueError(f"not a directory: {root_path}")

    terms = _query_terms(query)
    discovered = discover_files(root_path)
    candidates = [
        candidate
        for path in discovered
        if (candidate := _read_candidate(path, root_path, terms, max_file_bytes)) is not None
    ]
    candidates.sort(key=lambda item: (-item.score, item.path))

    # Reserve room for the manifest and rendering syntax.
    remaining = max(1, token_budget - min(600, token_budget // 5))
    selected: list[BundleFile] = []
    for candidate in candidates:
        if len(selected) >= max_files or remaining < 32:
            break
        overhead = estimate_tokens(candidate.path + candidate.reason) + 12
        available = remaining - overhead
        if available < 16:
            continue
        content = candidate.content
        content_tokens = estimate_tokens(content)
        truncated = content.endswith("[RepoSift truncated this file]\n")
        if content_tokens > available:
            byte_limit = max(1, available * 4)
            encoded = content.encode("utf-8")[:byte_limit]
            content = encoded.decode("utf-8", errors="ignore").rstrip()
            content += "\n[RepoSift truncated this file to fit the token budget]\n"
            content_tokens = estimate_tokens(content)
            truncated = True
        selected.append(
            BundleFile(
                path=candidate.path,
                score=candidate.score,
                reason=candidate.reason,
                estimated_tokens=content_tokens,
                redactions=candidate.redactions,
                content=content,
                truncated=truncated,
            )
        )
        remaining -= overhead + content_tokens

    estimated = sum(item.estimated_tokens for item in selected)
    return Bundle(
        root=str(root_path),
        query=query,
        token_budget=token_budget,
        estimated_tokens=estimated,
        discovered_files=len(discovered),
        skipped_files=len(discovered) - len(candidates),
        redactions=sum(item.redactions for item in selected),
        files=tuple(selected),
    )


def _fence_for(content: str) -> str:
    return "````" if "```" in content else "```"


def render_markdown(bundle: Bundle) -> str:
    lines = [
        "# Repository context",
        "",
        f"- Root: `{bundle.root}`",
        f"- Task: {bundle.query or '(not specified)'}",
        f"- Selected: {len(bundle.files)} of {bundle.discovered_files} discovered files",
        f"- Estimated content tokens: {bundle.estimated_tokens} / {bundle.token_budget}",
        f"- Secret redactions: {bundle.redactions}",
        "",
        "## Selection",
        "",
        "| File | Score | Why | Tokens |",
        "| --- | ---: | --- | ---: |",
    ]
    for item in bundle.files:
        lines.append(f"| `{item.path}` | {item.score} | {item.reason} | {item.estimated_tokens} |")

    for item in bundle.files:
        language = LANGUAGE_BY_SUFFIX.get(Path(item.path).suffix.lower(), "text")
        fence = _fence_for(item.content)
        lines.extend(["", f"## `{item.path}`", "", f"{fence}{language}", item.content, fence])
    return "\n".join(lines).rstrip() + "\n"


def render_json(bundle: Bundle) -> str:
    return json.dumps(asdict(bundle), ensure_ascii=False, indent=2) + "\n"
