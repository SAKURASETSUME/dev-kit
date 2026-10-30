#!/usr/bin/env python3
"""Validate the Harness AI Studio skill source and Codex smoke fixtures."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
ROOT_SKILL = SKILL_ROOT / "SKILL.md"


def fail(message: str) -> None:
    raise AssertionError(message)


def validate_source() -> None:
    nested = [
        path.relative_to(SKILL_ROOT)
        for path in SKILL_ROOT.rglob("SKILL.md")
        if path != ROOT_SKILL
    ]
    if nested:
        fail("nested SKILL.md files would leak as installed skills: " + ", ".join(map(str, nested)))

    skill_text = ROOT_SKILL.read_text(encoding="utf-8")
    if not skill_text.startswith("---\n"):
        fail("SKILL.md is missing YAML frontmatter")
    if "name: harness-ai-studio" not in skill_text:
        fail("SKILL.md has the wrong name")
    if "v3.7" not in skill_text:
        fail("SKILL.md does not identify v3.7")

    required = [
        SKILL_ROOT / "agents/openai.yaml",
        SKILL_ROOT / "references/codex-platform.md",
        SKILL_ROOT / "scripts/init_codex.py",
        SKILL_ROOT / "assets/codex/config.toml",
    ]
    required.extend(
        SKILL_ROOT / "assets/skills" / name / "SKILL.template.md"
        for name in (
            "engineering-architect",
            "engineering-backend-developer",
            "engineering-frontend-developer",
            "engineering-qa",
            "engineering-security-auditor",
        )
    )
    missing = [str(path.relative_to(SKILL_ROOT)) for path in required if not path.is_file()]
    if missing:
        fail("missing required files: " + ", ".join(missing))

    for path in SKILL_ROOT.rglob("*.toml"):
        tomllib.loads(path.read_text(encoding="utf-8"))

    agent_names: set[str] = set()
    for path in sorted((SKILL_ROOT / "assets/codex/agents").glob("*.toml")):
        agent = tomllib.loads(path.read_text(encoding="utf-8"))
        missing_keys = {
            "name",
            "description",
            "developer_instructions",
        }.difference(agent)
        if missing_keys:
            fail(
                f"{path.relative_to(SKILL_ROOT)} is missing custom-agent keys: "
                + ", ".join(sorted(missing_keys))
            )
        if agent["name"] in agent_names:
            fail(f"duplicate custom-agent name: {agent['name']}")
        agent_names.add(agent["name"])

    for path in (SKILL_ROOT / "scripts").glob("*.py"):
        compile(path.read_text(encoding="utf-8"), str(path), "exec")


def validate_smoke(stack: str, governance: bool) -> None:
    with tempfile.TemporaryDirectory(prefix=f"harness-{stack}-") as temporary:
        project = Path(temporary) / "sample-project"
        command = [
            sys.executable,
            str(SKILL_ROOT / "scripts/init_codex.py"),
            "--project",
            str(project),
            "--stack",
            stack,
        ]
        if governance:
            command.append("--governance")
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            fail(f"{stack} smoke init failed:\n{result.stdout}\n{result.stderr}")

        expected = [
            project / "AGENTS.md",
            project / "PROJECT_CONFIG.md",
            project / ".agents/skills/engineering-architect/SKILL.md",
            project / ".codex/agents/pm.toml",
            project / ".codex/agents/backend.toml",
            project / ".codex/config.toml",
            project / ".codex/mcp.example.toml",
            project / ".harness-ai-studio.json",
        ]
        missing = [str(path.relative_to(project)) for path in expected if not path.is_file()]
        if missing:
            fail(f"{stack} smoke init missing: {', '.join(missing)}")
        if (project / ".codex/skills").exists():
            fail("deprecated .codex/skills was generated")
        security_skill = project / ".agents/skills/engineering-security-auditor/SKILL.md"
        security_agent = project / ".codex/agents/security.toml"
        if governance != (security_skill.is_file() and security_agent.is_file()):
            fail(f"{stack} governance assets do not match the selected mode")

        unresolved: list[str] = []
        for path in project.rglob("*"):
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if re.search(r"\{\{[A-Z0-9_.-]+\}\}", text):
                unresolved.append(str(path.relative_to(project)))
        if unresolved:
            fail(f"{stack} smoke init left placeholders: {', '.join(unresolved)}")


def validate_update_safety() -> None:
    with tempfile.TemporaryDirectory(prefix="harness-update-") as temporary:
        project = Path(temporary) / "sample-project"
        base_command = [
            sys.executable,
            str(SKILL_ROOT / "scripts/init_codex.py"),
            "--project",
            str(project),
            "--stack",
            "java",
            "--governance",
        ]
        initial = subprocess.run(
            [*base_command, "--project-name", "Alpha"],
            capture_output=True,
            text=True,
            check=False,
        )
        if initial.returncode != 0:
            fail(f"update-safety setup failed:\n{initial.stdout}\n{initial.stderr}")

        refused = subprocess.run(
            [*base_command, "--project-name", "Beta"],
            capture_output=True,
            text=True,
            check=False,
        )
        if refused.returncode != 3 or "Refusing to overwrite" not in refused.stdout:
            fail("initializer did not refuse a conflicting update")

        updated = subprocess.run(
            [*base_command, "--project-name", "Beta", "--update-existing"],
            capture_output=True,
            text=True,
            check=False,
        )
        if updated.returncode != 0:
            fail(f"safe update failed:\n{updated.stdout}\n{updated.stderr}")
        backup_root = project / ".harness-backups"
        backups = list(backup_root.rglob("AGENTS.md"))
        if not backups or "Alpha" not in backups[0].read_text(encoding="utf-8"):
            fail("safe update did not retain the prior AGENTS.md")
        if "Beta" not in (project / "AGENTS.md").read_text(encoding="utf-8"):
            fail("safe update did not install the replacement AGENTS.md")


def main() -> int:
    try:
        validate_source()
        validate_smoke("java", governance=True)
        validate_smoke("typescript", governance=False)
        validate_update_safety()
    except (AssertionError, OSError, tomllib.TOMLDecodeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(
        "PASS: source layout, custom agents, TOML, Python, Java/TypeScript smoke, "
        "and safe update behavior"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
