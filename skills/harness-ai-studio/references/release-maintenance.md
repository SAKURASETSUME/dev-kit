# Release maintenance

Use this reference only when modifying, validating, packaging, or reinstalling the
Harness AI Studio skill itself.

## Source of truth

The editable source is the `harness-ai-studio/` directory containing this
reference. Never develop against the installed user copy. Keep the previous
release archive as the comparison and rollback artifact until the new release has
passed smoke tests after installation.

## Packaging boundary

Only the root entrypoint may be named exactly `SKILL.md` inside this installer
package. Template Skills under `assets/` must be stored as `SKILL.template.md` (or
another non-discoverable name) and renamed to `SKILL.md` only when copied into a
target project. This prevents Codex from registering bundled templates as global
Skills when the initializer is installed.

The root may contain:

- `SKILL.md`
- `agents/openai.yaml`
- deterministic helpers under `scripts/`
- conditional documentation under `references/`
- output templates under `assets/`

Exclude `.DS_Store`, backup files, caches, test output, and source-control metadata.

## Validation sequence

From the source directory's parent:

```bash
python3 harness-ai-studio/scripts/validate_release.py
python3 <skill-creator-root>/scripts/quick_validate.py harness-ai-studio
```

The release validator verifies:

- no nested `SKILL.md` leakage;
- required Codex assets and metadata;
- TOML and Python syntax;
- Java + governance smoke initialization;
- TypeScript smoke initialization;
- absence of deprecated `.codex/skills/` output;
- placeholder completeness and governance conditionality.

Also inspect the archive file list before installation and reject absolute paths or
`..` traversal entries.

## Build

Run from the directory that contains `harness-ai-studio/`:

```bash
zip -qr ../harness-ai-studio.skill harness-ai-studio \
  -x '*/.DS_Store' '*/.bak/*' '*.bak*' '*/__pycache__/*' '*.pyc'
```

List the archive and confirm it has one top-level directory named
`harness-ai-studio/`.

## Reinstall and rollback

1. Save the currently installed directory or its original `.skill` archive outside
   any scanned Skill directory.
2. Extract the new archive into a temporary directory.
3. Validate the extracted copy again.
4. Replace only the exact installed `harness-ai-studio` directory.
5. Start a new Codex task and confirm only the root `harness-ai-studio` Skill is
   newly discoverable; bundled project templates must not appear globally.
6. Keep the previous archive until that post-install check passes.

If validation fails, restore the saved release rather than editing the installed
copy in place.
