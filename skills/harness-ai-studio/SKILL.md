---
name: harness-ai-studio
description: Initialize or upgrade a software repository with the Harness AI Studio v3.7 Spec-Driven Development framework. Use for project bootstrapping, Codex-native multi-agent roles, engineering skills, governance gates, CodeGraph/OpenSpec setup, or supported Claude Code, Trae, Reasonix, Hermes, ZCode, and DeepSeek Harness variants. Do not use for ordinary feature implementation in an already initialized repository.
metadata:
  short-description: Initialize Harness SDD projects across Codex and other agents
  version: "3.7.1"
---

# Harness AI Studio v3.7

Initialize a repository with Spec-Driven Development, role separation, reusable
engineering skills, verification gates, and optional V7 governance. The v3.7
release makes current Codex clients a first-class multi-agent platform.

## Scope and safety

- Treat this skill's directory as immutable release content. Write only to the
  target project the user selected.
- Default to a non-destructive initialization. If managed files already exist,
  show the conflicts and stop. Use an update mode only when the user asked to
  update an existing Harness project; back up every overwritten file first.
- Do not initialize Git, commit, install external packages, enable MCP executable
  commands, or change user-level configuration without explicit authorization.
- Never put real secrets in `PROJECT_CONFIG.md`; use environment or secret-manager
  references.
- For maintenance of this skill itself, read
  [references/release-maintenance.md](references/release-maintenance.md).

## Platform routing

After identifying the target platform, read only the applicable platform guide:

| Platform | Required guide | Native output |
|---|---|---|
| Codex | [references/codex-platform.md](references/codex-platform.md) | `AGENTS.md`, `.agents/skills/`, `.codex/agents/`, `.codex/config.toml` |
| Claude Code / Trae | [references/other-platforms.md](references/other-platforms.md) | `CLAUDE.md`, `.claude/`, optionally `.trae/` |
| Reasonix | [references/other-platforms.md](references/other-platforms.md) | `REASONIX.md`, `.reasonix/skills/`, `.mcp.json` |
| Hermes | [references/other-platforms.md](references/other-platforms.md) | Hermes COO skill and project rules |
| ZCode | [references/other-platforms.md](references/other-platforms.md) | `.zcode/skills/`, `.zcode/config.json` |
| DeepSeek Harness | [references/other-platforms.md](references/other-platforms.md) | `.dsh/skills/`, DSH project rules |

When governance is requested, also read
[references/v7.0-governance-layer.md](references/v7.0-governance-layer.md).
For an existing Harness project that needs governance synchronization, read
[references/governance-sync-checklist.md](references/governance-sync-checklist.md).

## Gather the minimum project facts

Ask only for information that cannot be inferred safely from the target repository.
Required decisions are:

1. Target project path.
2. Platform.
3. Technology stack: Java, TypeScript, or a described custom stack.
4. Customer-facing or internal project.
5. Whether V7 governance is enabled.

Infer the project name, source directories, package manager, framework versions,
and existing build commands from the repository when possible. Ask about secrets
only by configuration key or secret-provider name; never request secret values.

For Java projects, relevant optional inputs include Java/Spring version, ORM,
database, registry/config center, authentication, service directories, and deploy
target. For TypeScript projects, relevant optional inputs include package manager,
monorepo layout, web/API frameworks, ORM/database, cache/queue, file storage,
authentication, ports, and deploy target.

## Common initialization contract

Every generated repository must have:

- One authoritative project-instruction entrypoint for the selected platform.
- A clear L1/L2/L3 change classification and Spec confirmation rule.
- Role boundaries for product, architecture, implementation, Ops, QA, and optional
  security review.
- `openspec/`, `docs/specs/`, `docs/decisions/`, `docs/test-reports/`, and
  `docs/prototypes/` locations.
- `.codegraph/` scaffolding when CodeGraph is selected or already available.
- Project configuration with no unresolved required placeholders and no real
  credentials.
- A verification summary listing created, skipped, conflicting, and backed-up
  files plus tools that were unavailable.

Keep platform-specific files out of projects that did not select that platform.
For example, a Codex-only project does not need `.claude/`, `.trae/`, or a root
`CLAUDE.md`.

## Skills, plugins, and MCP

Use each mechanism for its actual responsibility:

- Skills package reusable workflows and domain checks.
- Project instructions define persistent repository behavior.
- Custom agents isolate role-specific work and permissions.
- Plugins distribute reusable skills and connectors.
- MCP connects external tools and systems.

Do not enforce a universal numeric Skill limit. Keep names and descriptions short
and discriminating, avoid duplicate skill names, and remove capabilities the project
will not use. MCP servers and plugins still consume tool and instruction context,
so recommend them only when useful.

External installation and executable MCP commands require a separate user choice.
Do not run remote `npx`, package-manager, plugin, or installer commands merely
because a template recommends them.

## Placeholder rules

Templates use `{{UPPERCASE_NAME}}` placeholders. Before reporting success:

1. Replace every placeholder for which the repository or user supplied a value.
2. Use documented, non-secret defaults only when the selected platform guide
   explicitly defines them.
3. Represent unknown secret values as `<set-via-secret-manager>` or an equivalent
   non-secret marker.
4. Search every generated text file for remaining `{{...}}` tokens and report any
   intentionally unresolved values.

When adding or changing templates, follow
[references/template-placeholder-audit.md](references/template-placeholder-audit.md).

## Optional integrations

- CodeGraph: initialize only if the CLI is available and the user requested or
  accepted it. If a `.codegraph/` directory does not exist in an existing project,
  ask before running its initializer.
- OpenSpec: use the checked-in template if its CLI is unavailable. Do not treat a
  missing CLI as an initialization failure.
- Git: ask before initializing or committing. Never overwrite an existing history.
- Browser verification: configure Playwright or a computer-use plugin only when the
  project needs interactive UI verification.

## Completion report

Report:

- target path, platform, stack, and governance mode;
- generated project instructions, Skills, and agent roles;
- configured versus merely suggested MCP/plugin integrations;
- validation commands and results;
- backups, conflicts, or unresolved placeholders;
- the smallest useful next step, normally creating or confirming the first spec.
