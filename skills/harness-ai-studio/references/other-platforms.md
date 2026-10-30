# Non-Codex platform initialization

This reference preserves the v3.6 platform variants while the Codex branch uses a
new native implementation. Load only the section for the platform the user chose.

## Shared preparation

Select `assets/templates/` for Java or `assets/templates-ts/` for TypeScript.
Copy stack-neutral files from `assets/shared/` first, then the chosen stack files.
Create the standard `docs/`, `openspec/`, `.codegraph/`, `bin/`, and `logs/`
directories. Render placeholders and verify no required token remains.

Project Skill templates are stored as
`assets/skills/<name>/SKILL.template.md`. When the target platform expects standard
Skills, copy each selected template to the platform's target directory as
`SKILL.md`; do not copy the parent `assets/skills/` directory verbatim.

If governance is enabled, copy `assets/shared/governance/`, include the security
role for the target platform, and use the V7 gate reference. Otherwise omit both
the governance directory and security role.

## Claude Code and Trae

- Copy the selected stack `CLAUDE.md`, project configuration, documentation, and
  scripts.
- Copy shared PM settings and the selected stack's `.claude/agents/` files.
- Copy Java `.trae/` rules only when Trae support was selected.
- Write selected reusable Skills to `.agents/skills/<name>/SKILL.md` from their
  `SKILL.template.md` sources.
- Treat external packages, plugins, and MCP as separate opt-in installation steps.

## Reasonix

- Do not copy `.claude/` or `.trae/` runtime directories.
- Copy `assets/reasonix/REASONIX.md` and its MCP example.
- Collect the selected stack's role Markdown files plus shared PM and optional
  security roles in a temporary directory created with `mktemp -d`.
- Run `assets/reasonix/convert_agents.py` into `.reasonix/skills/`, then remove only
  the exact temporary directory.
- Validate with `reasonix doctor capabilities --json` when available.

## Hermes

- Do not copy `.claude/` or `.trae/` runtime directories.
- Use `assets/templates-hermes/CLAUDE.md` for the project rules.
- The COO template is `assets/templates-hermes/SKILL.template.md`. Copy it as
  `SKILL.md` only into the chosen Hermes project or user Skill location.
- Never overwrite an existing Hermes COO skill without a backup and explicit user
  approval.
- Hermes Ops MCP remains an optional integration described by
  `assets/ops/hermes_ops_mcp.py`; do not modify user configuration automatically.

## ZCode

- Do not copy `.claude/` or `.trae/` runtime directories.
- Convert role Markdown files with `assets/reasonix/convert_agents.py` into
  `.zcode/skills/<role>/SKILL.md`.
- Copy `assets/zcode/coo-SKILL.md` as
  `.zcode/skills/harness-coo/SKILL.md`.
- Copy the reviewed MCP example to `.zcode/config.json` only when the user selected
  those servers.

## DeepSeek Harness

- Do not copy `.claude/` or `.trae/` runtime directories.
- Use `assets/dsh/CLAUDE.md` for the project rules.
- Convert roles into `.dsh/skills/<role>/SKILL.md` and copy
  `assets/dsh/coo-SKILL.md` to `.dsh/skills/harness-coo/SKILL.md`.
- Copy the Cordis MCP examples as documentation; do not alter deployment-level DSH
  configuration automatically.
- Install the optional COO preset only after the user chooses it. Copy
  `assets/dsh/preset/` to the documented user location without editing the user's
  active settings file.

## Common verification

- Check every expected role and Skill for the selected platform.
- Confirm governance files and the security role agree with the selected mode.
- Search generated text for unresolved placeholders.
- Confirm no unrelated platform runtime directories were generated.
- Report unavailable CLIs and skipped integrations without treating them as
  successful configuration.
- Ask before Git initialization or a first commit.
