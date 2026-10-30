#!/usr/bin/env python3
"""Initialize a repository with the Codex-native Harness AI Studio layout."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


VERSION = "3.7"
SKILL_ROOT = Path(__file__).resolve().parents[1]
ASSETS = SKILL_ROOT / "assets"
PLACEHOLDER_RE = re.compile(r"\{\{([A-Z0-9_.-]+)\}\}")

CORE_SKILLS = (
    "engineering-architect",
    "engineering-backend-developer",
    "engineering-frontend-developer",
    "engineering-qa",
)
CORE_AGENTS = ("pm", "architect", "backend", "frontend", "ops", "qa")

STACK_DEFAULTS = {
    "java": {
        "BACKEND_TECH": "JDK 17 + Spring Boot 3.x + MyBatis-Plus 3.5+",
        "FRONTEND_TECH": "Vue 3 + Vite + Element Plus",
        "BE_DIR": "backend",
        "FE_DIR": "frontend",
        "JAVA_VERSION": "17",
        "SPRING_FRAMEWORK": "Spring Boot 3.x",
        "DATABASE": "MySQL 8.0",
        "ORM_TECH": "MyBatis-Plus 3.5+",
        "REGISTRY_TECH": "not configured",
        "DATABASE_TECH": "MySQL 8.0",
        "AUTH_METHOD": "JWT",
        "DB_HOST_PORT": "127.0.0.1:3306",
        "DB_CONTAINER_HOST": "database:3306",
        "DB_SCHEMA": "public",
        "DB_USERNAME": "<set-via-secret-manager>",
        "DB_PASSWORD": "<set-via-secret-manager>",
        "CACHE_HOST_PORT": "127.0.0.1:6379",
        "CACHE_PASSWORD": "<set-via-secret-manager>",
        "MQ_TYPE": "not configured",
        "MQ_HOST_PORT": "not configured",
        "STORAGE_TYPE": "not configured",
        "STORAGE_API": "not configured",
        "STORAGE_CONSOLE": "not configured",
        "STORAGE_ACCESS_KEY": "<set-via-secret-manager>",
        "STORAGE_SECRET_KEY": "<set-via-secret-manager>",
        "STORAGE_BUCKET": "not configured",
        "REGISTRY_URL": "not configured",
        "REGISTRY_ADDR": "not configured",
        "REGISTRY_USERNAME": "<set-via-secret-manager>",
        "REGISTRY_PASSWORD": "<set-via-secret-manager>",
        "FRONTEND_URL": "http://localhost:5173",
        "FRONTEND_USERNAME": "<set-via-secret-manager>",
        "FRONTEND_PASSWORD": "<set-via-secret-manager>",
        "GATEWAY_URL": "http://localhost:8080",
        "API_URL": "http://localhost:8080",
        "INFRA_SERVICES": "database cache",
        "JAVA_HOME": "",
        "STARTUP_ORDER": "configure project services here",
    },
    "typescript": {
        "BACKEND_TECH": "TypeScript + tRPC v11 + Prisma",
        "FRONTEND_TECH": "Next.js 15 App Router + React 19",
        "BE_DIR": "apps/api",
        "FE_DIR": "apps/web",
        "MONOREPO_TOOL": "Turborepo + pnpm",
        "UI_TECH": "Ant Design + Tailwind CSS",
        "API_TECH": "tRPC v11",
        "ORM_TECH": "Prisma + PostgreSQL",
        "DATABASE_URL": "postgresql://user:password@localhost:5432/app",
        "REDIS_URL": "redis://localhost:6379",
        "API_PORT": "3001",
        "WEB_PORT": "3000",
        "MINIO_ENDPOINT": "http://localhost:9000",
        "MINIO_ACCESS_KEY": "<set-via-secret-manager>",
        "MINIO_SECRET_KEY": "<set-via-secret-manager>",
        "MINIO_BUCKET": "app",
        "INFRA_STARTUP": "docker compose up -d database cache",
        "APP_STARTUP": "pnpm dev",
        "DB_HOST_PORT": "127.0.0.1:5432",
        "DB_CONTAINER_HOST": "database:5432",
        "DB_NAME": "app",
        "DB_USERNAME": "<set-via-secret-manager>",
        "DB_PASSWORD": "<set-via-secret-manager>",
        "CACHE_HOST_PORT": "127.0.0.1:6379",
        "MQ_TYPE": "BullMQ",
        "MQ_HOST_PORT": "127.0.0.1:6379",
        "STORAGE_TYPE": "not configured",
        "STORAGE_API": "not configured",
        "STORAGE_CONSOLE": "not configured",
        "STORAGE_ACCESS_KEY": "<set-via-secret-manager>",
        "STORAGE_SECRET_KEY": "<set-via-secret-manager>",
        "STORAGE_BUCKET": "not configured",
        "FRONTEND_URL": "http://localhost:3000",
        "FRONTEND_USERNAME": "<set-via-secret-manager>",
        "FRONTEND_PASSWORD": "<set-via-secret-manager>",
        "API_URL": "http://localhost:3001",
        "INFRA_SERVICES": "database cache",
    },
}


@dataclass(frozen=True)
class Artifact:
    destination: Path
    content: str
    executable: bool = False


def parse_assignment(raw: str) -> tuple[str, str]:
    if "=" not in raw:
        raise argparse.ArgumentTypeError("--set requires KEY=VALUE")
    key, value = raw.split("=", 1)
    key = key.strip().upper()
    if not key or not re.fullmatch(r"[A-Z0-9_.-]+", key):
        raise argparse.ArgumentTypeError(f"invalid placeholder key: {key!r}")
    return key, value


def render(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def read_rendered(source: Path, values: dict[str, str]) -> str:
    if not source.is_file():
        raise FileNotFoundError(f"required template is missing: {source}")
    return render(source.read_text(encoding="utf-8"), values)


def add_file(
    artifacts: list[Artifact],
    source: Path,
    destination: Path,
    values: dict[str, str],
    *,
    executable: bool = False,
) -> None:
    artifacts.append(Artifact(destination, read_rendered(source, values), executable))


def add_tree(
    artifacts: list[Artifact],
    source_root: Path,
    destination_root: Path,
    values: dict[str, str],
) -> None:
    for source in sorted(path for path in source_root.rglob("*") if path.is_file()):
        relative = source.relative_to(source_root)
        add_file(artifacts, source, destination_root / relative, values)


def build_artifacts(
    target: Path,
    stack: str,
    governance: bool,
    values: dict[str, str],
) -> list[Artifact]:
    artifacts: list[Artifact] = []
    stack_assets = ASSETS / ("templates" if stack == "java" else "templates-ts")
    codex_assets = ASSETS / "codex"
    shared_assets = ASSETS / "shared"

    add_file(artifacts, codex_assets / "AGENTS.md", target / "AGENTS.md", values)
    add_file(
        artifacts,
        stack_assets / "PROJECT_CONFIG.md",
        target / "PROJECT_CONFIG.md",
        values,
    )
    add_file(
        artifacts,
        shared_assets / "openspec/config.yaml",
        target / "openspec/config.yaml",
        values,
    )
    add_file(
        artifacts,
        shared_assets / ".codegraph/.gitignore",
        target / ".codegraph/.gitignore",
        values,
    )
    add_file(
        artifacts,
        stack_assets / "docs/INDEX.md",
        target / "docs/INDEX.md",
        values,
    )
    add_file(
        artifacts,
        codex_assets / "SKILL_SELECTION_GUIDE.md",
        target / "docs/SKILL_SELECTION_GUIDE.md",
        values,
    )
    add_file(
        artifacts,
        stack_assets / "bin/env.sh",
        target / "bin/env.sh",
        values,
        executable=True,
    )
    add_file(
        artifacts,
        stack_assets / "bin/start-all.sh",
        target / "bin/start-all.sh",
        values,
        executable=True,
    )

    if not (target / ".gitignore").exists():
        add_file(artifacts, stack_assets / ".gitignore", target / ".gitignore", values)

    skill_names = list(CORE_SKILLS)
    agent_names = list(CORE_AGENTS)
    if governance:
        skill_names.append("engineering-security-auditor")
        agent_names.append("security")
        add_tree(
            artifacts,
            shared_assets / "governance",
            target / "docs/governance",
            values,
        )

    for skill_name in skill_names:
        add_file(
            artifacts,
            ASSETS / "skills" / skill_name / "SKILL.template.md",
            target / ".agents/skills" / skill_name / "SKILL.md",
            values,
        )

    for agent_name in agent_names:
        add_file(
            artifacts,
            codex_assets / "agents" / f"{agent_name}.toml",
            target / ".codex/agents" / f"{agent_name}.toml",
            values,
        )

    add_file(
        artifacts,
        codex_assets / "config.toml",
        target / ".codex/config.toml",
        values,
    )
    add_file(
        artifacts,
        codex_assets / "mcp.example.toml",
        target / ".codex/mcp.example.toml",
        values,
    )

    managed_files = sorted(
        [str(artifact.destination.relative_to(target)) for artifact in artifacts]
        + [".harness-ai-studio.json"]
    )
    manifest = {
        "generatedBy": "harness-ai-studio",
        "version": VERSION,
        "platform": "codex",
        "stack": stack,
        "governance": governance,
        "managedFiles": managed_files,
    }
    artifacts.append(
        Artifact(
            target / ".harness-ai-studio.json",
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        )
    )
    return artifacts


def validate_target(target: Path) -> None:
    forbidden = {Path("/").resolve(), Path.home().resolve()}
    if target.resolve() in forbidden:
        raise ValueError(f"refusing unsafe project target: {target}")


def unresolved_placeholders(artifacts: list[Artifact]) -> dict[Path, list[str]]:
    unresolved: dict[Path, list[str]] = {}
    for artifact in artifacts:
        names = sorted(set(PLACEHOLDER_RE.findall(artifact.content)))
        if names:
            unresolved[artifact.destination] = names
    return unresolved


def install(
    artifacts: list[Artifact],
    target: Path,
    *,
    update_existing: bool,
    dry_run: bool,
) -> tuple[int, int, Path | None]:
    conflicts = [
        artifact
        for artifact in artifacts
        if artifact.destination.exists()
        and artifact.destination.read_text(encoding="utf-8") != artifact.content
    ]
    if conflicts and not update_existing:
        print("Refusing to overwrite existing files. Re-run with --update-existing:")
        for artifact in conflicts:
            print(f"  - {artifact.destination.relative_to(target)}")
        return 0, len(conflicts), None

    changed = [
        artifact
        for artifact in artifacts
        if not artifact.destination.exists()
        or artifact.destination.read_text(encoding="utf-8") != artifact.content
    ]
    if dry_run:
        for artifact in changed:
            action = "update" if artifact.destination.exists() else "create"
            print(f"{action}: {artifact.destination.relative_to(target)}")
        return len(changed), 0, None

    backup_root: Path | None = None
    if conflicts:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup_root = target / ".harness-backups" / timestamp
        for artifact in conflicts:
            relative = artifact.destination.relative_to(target)
            backup = backup_root / relative
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(artifact.destination, backup)

    for artifact in changed:
        artifact.destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = artifact.destination.with_name(f".{artifact.destination.name}.harness-tmp")
        temporary.write_text(artifact.content, encoding="utf-8")
        os.chmod(temporary, 0o755 if artifact.executable else 0o644)
        temporary.replace(artifact.destination)

    for directory in (
        "docs/specs/feature-specs",
        "docs/specs/api-contracts",
        "docs/decisions",
        "docs/test-reports",
        "docs/prototypes",
        "logs",
    ):
        (target / directory).mkdir(parents=True, exist_ok=True)

    if backup_root is not None:
        gitignore = target / ".gitignore"
        marker = ".harness-backups/"
        current = gitignore.read_text(encoding="utf-8") if gitignore.exists() else ""
        if marker not in current.splitlines():
            with gitignore.open("a", encoding="utf-8") as handle:
                if current and not current.endswith("\n"):
                    handle.write("\n")
                handle.write("\n# Harness AI Studio local update backups\n.harness-backups/\n")

    return len(changed), 0, backup_root


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path, help="target project path")
    parser.add_argument("--stack", choices=sorted(STACK_DEFAULTS), required=True)
    parser.add_argument("--project-name", help="defaults to the target directory name")
    parser.add_argument(
        "--project-type",
        choices=("internal", "customer"),
        default="internal",
        help="project delivery type used by governance templates (default: internal)",
    )
    parser.add_argument("--governance", action="store_true", help="enable V7 security gates")
    parser.add_argument(
        "--set",
        dest="assignments",
        action="append",
        default=[],
        type=parse_assignment,
        metavar="KEY=VALUE",
        help="override a template placeholder; may be repeated",
    )
    parser.add_argument(
        "--update-existing",
        action="store_true",
        help="back up and replace conflicting Harness-managed files",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    target = args.project.expanduser().resolve()
    try:
        validate_target(target)
    except ValueError as error:
        parser.error(str(error))

    values = dict(STACK_DEFAULTS[args.stack])
    values["PROJECT_NAME"] = args.project_name or target.name
    values["PROJECT_PATH"] = str(target)
    values["DB_NAME"] = target.name
    values["MINIO_BUCKET"] = target.name
    values["GOVERNANCE_MODE"] = "enabled (V7 gates)" if args.governance else "disabled"
    values["TOKEN_EFFICIENCY_BLOCK"] = ""
    values["V7.0_GOVERNANCE_BLOCK"] = ""
    values.update(dict(args.assignments))
    values.setdefault("PROJECT_OWNER", "TBD")
    values.setdefault("PROJECT_TYPE", f"{args.project_type} project")
    values.setdefault("PROJECT_POSITIONING", "To be confirmed during project specification")
    values.setdefault("DATE", datetime.now(timezone.utc).date().isoformat())
    values.setdefault("COVERAGE_THRESHOLD", "80")
    values.setdefault(
        "TECH_STACK_TABLE",
        "\n".join(
            (
                f"| Backend | {values['BACKEND_TECH']} | project-defined |",
                f"| Frontend | {values['FRONTEND_TECH']} | project-defined |",
            )
        ),
    )
    values.setdefault(
        "MODULE_BOUNDARIES",
        "- To be completed before the first L2 or L3 implementation change.",
    )
    values.setdefault(
        "KEY_INTERFACES",
        "- To be completed before the first interface-affecting change.",
    )
    values.setdefault(
        "KEY_DATA_MODELS",
        "- To be completed before the first persistent data-model change.",
    )
    values.setdefault(
        "ADDITIONAL_SECURITY_RULES",
        "- No additional project-specific security rules have been recorded.",
    )
    values.setdefault("REUSE_ASSETS", "- None recorded.")
    values.setdefault(
        "CHANGE_ZONES",
        "\n".join(
            (
                "| Zone | Paths | Default policy |",
                "|---|---|---|",
                f"| Backend | `{values['BE_DIR']}/` | Confirm scope and tests before editing |",
                f"| Frontend | `{values['FE_DIR']}/` | Confirm scope and visual checks before editing |",
            )
        ),
    )

    try:
        artifacts = build_artifacts(target, args.stack, args.governance, values)
    except (FileNotFoundError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    unresolved = unresolved_placeholders(artifacts)
    if unresolved:
        print("Unresolved placeholders:", file=sys.stderr)
        for path, names in unresolved.items():
            print(f"  - {path.relative_to(target)}: {', '.join(names)}", file=sys.stderr)
        print("Provide values with repeated --set KEY=VALUE arguments.", file=sys.stderr)
        return 2

    target.mkdir(parents=True, exist_ok=True)
    changed, conflict_count, backup_root = install(
        artifacts,
        target,
        update_existing=args.update_existing,
        dry_run=args.dry_run,
    )
    if conflict_count:
        return 3

    action = "Would change" if args.dry_run else "Changed"
    print(f"{action} {changed} files for Harness AI Studio v{VERSION} (Codex).")
    if backup_root is not None:
        print(f"Backups: {backup_root}")
    if not args.dry_run:
        print("Next: review PROJECT_CONFIG.md, trust the project, start a new Codex task, and verify /mcp if enabled.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
