# Codex-native initialization

Use this guide only when the selected platform is Codex. It targets current Codex
desktop, CLI, and IDE clients rather than the legacy single-agent CLI model.

## Current capability model

- Codex reads repository instructions from `AGENTS.md` files.
- Repository-scoped Skills live under `.agents/skills/`.
- Repository-scoped custom agents live under `.codex/agents/*.toml`.
- Project configuration and trusted project-scoped MCP servers may live in
  `.codex/config.toml`.
- Current clients support subagent workflows. Use them for bounded role work and
  independent review; avoid concurrent writes to overlapping files.
- Plugins are installed through the desktop Plugins directory or the Codex CLI
  `/plugins` browser. Do not emit `codex plugin install <name>` as a presumed API.

## Generated layout

```text
project/
├── AGENTS.md
├── PROJECT_CONFIG.md
├── .harness-ai-studio.json
├── .agents/
│   └── skills/
│       ├── engineering-architect/SKILL.md
│       ├── engineering-backend-developer/SKILL.md
│       ├── engineering-frontend-developer/SKILL.md
│       ├── engineering-qa/SKILL.md
│       └── engineering-security-auditor/SKILL.md  # governance only
├── .codex/
│   ├── config.toml
│   ├── mcp.example.toml
│   └── agents/
│       ├── pm.toml
│       ├── architect.toml
│       ├── backend.toml
│       ├── frontend.toml
│       ├── ops.toml
│       ├── qa.toml
│       └── security.toml                         # governance only
├── .codegraph/.gitignore
├── openspec/config.yaml
├── docs/
│   ├── INDEX.md
│   ├── SKILL_SELECTION_GUIDE.md
│   ├── specs/{feature-specs,api-contracts}/
│   ├── decisions/
│   ├── test-reports/
│   ├── prototypes/
│   └── governance/                               # governance only
├── bin/{env.sh,start-all.sh}
└── logs/
```

Codex-only initialization must not generate `.codex/skills/`, `.claude/`, `.trae/`,
or a root `CLAUDE.md`.

## Preferred execution

After collecting project facts, run the deterministic initializer from this skill:

```bash
python3 <skill-root>/scripts/init_codex.py \
  --project /absolute/path/to/project \
  --stack java
```

For TypeScript:

```bash
python3 <skill-root>/scripts/init_codex.py \
  --project /absolute/path/to/project \
  --stack typescript
```

Useful options:

- `--project-name NAME`
- `--governance`
- repeated `--set KEY=VALUE` for stack-specific replacements
- `--dry-run` to preview managed files
- `--update-existing` to back up and replace conflicting managed files

Always start with `--dry-run` for a non-empty target. Without
`--update-existing`, the script refuses to overwrite differing files. Update mode
stores original files under `.harness-backups/<UTC timestamp>/` before replacing
them.

Do not pass secret values through `--set`; keep the generated secret-manager
markers and configure secrets outside version control.

## Custom-agent responsibilities

| Agent | Writes | Responsibility |
|---|---|---|
| `harness_pm` | Spec docs | Requirements, boundaries, acceptance criteria |
| `harness_architect` | Design docs | Contracts, schema decisions, ADRs, vertical tasks |
| `harness_backend` | Backend and tests | Confirmed backend slices |
| `harness_frontend` | Frontend and tests | Confirmed UI slices after contract stability |
| `harness_ops` | Normally none | Builds, tests, service checks, logs |
| `harness_qa` | None | Independent acceptance and regression review |
| `harness_security` | None | Independent governance gates |

Do not pin model names in the templates. Agents inherit the user's current model
and reasoning settings unless the user deliberately chooses role-specific models.

## Skills and discovery budget

Generate four core project Skills by default and the security Skill only with
governance. Do not install another Skill with the same `name`; Codex does not merge
duplicates. Keep descriptions concise because Codex initially exposes names,
descriptions, and paths under a bounded discovery budget, then loads full
instructions only when a Skill is selected.

The packaged initializer stores project Skill sources as `SKILL.template.md`.
During initialization the script writes them as `SKILL.md` under the target
project. This prevents template assets from becoming globally discoverable when
the initializer itself is installed.

## Plugins

Treat plugins as optional capabilities, not an automatic initialization step:

- Desktop: open the Plugins directory, inspect permissions, and install.
- CLI: start an interactive Codex session and use `/plugins`.
- Start a new task/session after installation.

Use an installed design/browser/security plugin when it directly covers the
project need. Avoid duplicating it with a near-identical project Skill.

## MCP

The initializer copies `.codex/mcp.example.toml` but does not enable its commands.
For a trusted project, review and merge the desired entries into
`.codex/config.toml`. Project-scoped MCP is appropriate when the server exists only
for this repository; user-scoped `~/.codex/config.toml` remains appropriate for
tools used across projects.

Validate configured servers with `/mcp` or `codex mcp list`. A missing optional MCP
server is a reported limitation, not a reason to mutate user configuration.

## Verification

After generation:

```bash
python3 <skill-root>/scripts/validate_release.py
```

Then check the target:

1. No unresolved `{{...}}` placeholders in generated text.
2. `AGENTS.md` is below Codex's configured project-instruction byte limit.
3. Every `.codex/agents/*.toml` parses and has `name`, `description`, and
   `developer_instructions`.
4. `.agents/skills/*/SKILL.md` has valid frontmatter and unique names.
5. `.codex/skills/` was not generated.
6. Governance assets and `harness_security` exist only when governance is enabled.
7. Existing files were either unchanged, explicitly backed up, or reported as
   conflicts.

Start a new Codex task in the initialized repository and ask it to list applicable
project Skills and custom agents. If MCP was enabled, verify `/mcp` separately.

## Migrating a v3.6 Codex project

Use `--dry-run` first, then `--update-existing` only after reviewing conflicts.
The migration should:

- move or regenerate project Skills in `.agents/skills/`;
- remove `.codex/skills/` only after confirming equivalent `.agents/skills/`
  content exists and the user authorizes deletion;
- replace the single-agent AGENTS.md with the multi-agent version;
- add `.codex/agents/*.toml` and `.codex/config.toml`;
- convert the old global-only MCP note into a reviewed project example;
- preserve unrelated project instructions and user modifications through a manual
  merge when automatic replacement would lose intent.
