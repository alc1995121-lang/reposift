import json
from pathlib import Path

import pytest

from reposift.core import build_bundle, redact_secrets, render_json, render_markdown


def write(root: Path, name: str, content: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_query_matches_rank_first(tmp_path: Path) -> None:
    write(tmp_path, "src/auth.py", "def refresh_token():\n    return 'fresh'\n")
    write(tmp_path, "src/colors.py", "BLUE = '#00f'\n")

    bundle = build_bundle(tmp_path, query="fix refresh token", token_budget=1000)

    assert bundle.files[0].path == "src/auth.py"
    assert bundle.files[0].score > bundle.files[1].score


def test_redacts_known_and_assigned_secrets() -> None:
    source = "OPENAI_KEY=sk-abcdefghijklmnopqrstuvwxyz1234\npassword: supersecret123"

    redacted, count = redact_secrets(source)

    assert "sk-" not in redacted
    assert "supersecret123" not in redacted
    assert redacted.count("[REDACTED]") == 2
    assert count == 2


def test_ignores_sensitive_paths_and_binary_files(tmp_path: Path) -> None:
    write(tmp_path, ".env", "PASSWORD=should_not_leak")
    write(tmp_path, "src/main.py", "print('ok')")
    (tmp_path / "image.png").write_bytes(b"\x89PNG\x00\x01")

    bundle = build_bundle(tmp_path, token_budget=1000)

    assert [item.path for item in bundle.files] == ["src/main.py"]
    assert bundle.skipped_files == 2


def test_budget_truncates_large_file(tmp_path: Path) -> None:
    write(tmp_path, "large.py", "important = True\n" * 2_000)

    bundle = build_bundle(tmp_path, query="important", token_budget=512)

    assert bundle.files[0].truncated is True
    assert bundle.files[0].estimated_tokens <= 420


def test_json_and_markdown_renderers(tmp_path: Path) -> None:
    write(tmp_path, "README.md", "# Example")
    bundle = build_bundle(tmp_path, token_budget=1000)

    data = json.loads(render_json(bundle))
    markdown = render_markdown(bundle)

    assert data["files"][0]["path"] == "README.md"
    assert "## `README.md`" in markdown
    assert "```markdown" in markdown


def test_rejects_invalid_options(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="token_budget"):
        build_bundle(tmp_path, token_budget=100)


def test_symlink_outside_root_is_skipped(tmp_path: Path) -> None:
    outside = tmp_path.parent / "outside-secret.txt"
    outside.write_text("do not include", encoding="utf-8")
    link = tmp_path / "linked.txt"
    try:
        link.symlink_to(outside)
    except OSError:
        pytest.skip("symlinks are unavailable")

    bundle = build_bundle(tmp_path, token_budget=1000)

    assert not bundle.files


def test_chinese_query_ranks_matching_file_first(tmp_path: Path) -> None:
    write(tmp_path, "src/login.py", "# 处理用户登录和令牌刷新\ndef login(): ...\n")
    write(tmp_path, "src/colors.py", "BLUE = '#00f'  # 颜色定义\n")

    bundle = build_bundle(tmp_path, query="修复登录令牌刷新", token_budget=1000)

    assert bundle.files[0].path == "src/login.py"
    assert bundle.files[0].score > bundle.files[1].score


def test_redacts_jwt_slack_bearer_and_pem() -> None:
    jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.signaturepart123"
    source = (
        f"token={jwt}\n"
        "slack=xoxb-1234567890-abcdefghij\n"
        "Authorization: Bearer abcdefghijklmnopqrstuvwxyz012345\n"
        "-----BEGIN RSA PRIVATE KEY-----\nMIIBOgIBAAJBAK\n-----END RSA PRIVATE KEY-----\n"
    )

    redacted, count = redact_secrets(source)

    assert jwt not in redacted
    assert "xoxb-" not in redacted
    assert "abcdefghijklmnopqrstuvwxyz012345" not in redacted
    assert "MIIBOgIBAAJBAK" not in redacted
    assert count >= 4
