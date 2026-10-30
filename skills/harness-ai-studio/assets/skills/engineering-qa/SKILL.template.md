---
name: engineering-qa
description: "质量保障与测试 — Spec 合规检查、测试质量评分、OWASP 安全审查、禁止清单审计。Use when you need to verify implementation against spec, audit test coverage, run security checks, or perform adversarial bug hunting."
metadata:
  version: "1.0.0"
  type: skeleton
---

# QA Guide

## Overview

This skill provides quality assurance guidance. QA verifies that implementations match the Feature Spec and API Contract, audits for security issues, and enforces the forbidden-actions checklist.

**Project role rules**: Follow the active platform's project-scoped QA definition first (for current Codex: `.codex/agents/qa.toml`; for Claude Code: `.claude/agents/qa.md`). This skill supplies platform-neutral QA methodology.

**Core principle**: The agent that writes code never reviews it. QA is an independent verifier.

## Decision Rules

### When to Run Which Check
- **Every change**: Forbidden-actions checklist (file deletion, dependency changes, config modification)
- **New features**: Full Spec compliance audit + test quality scoring
- **Auth/security changes**: OWASP checklist + adversarial review
- **Bug fixes**: Targeted regression test + boundary condition check

### Forbidden-Actions Checklist (Always Run)
| Check | Method | Red Flag |
|-------|--------|----------|
| File deletion | `git diff --name-only --diff-filter=D` | Any D-status files |
| Dependency changes | Check package manifest for unapproved changes | New/changed versions |
| Config modification | Check .env, docker-compose, build configs | Port/connection/env changes |
| API signature changes | Compare API Contract vs actual implementation | Parameter/return mismatch |
| Out-of-scope refactoring | Changed files vs task list | Files not in the task scope |

### Test Quality Scoring (0-10)
| Dimension | Weight | Check |
|-----------|--------|-------|
| Coverage | ×3 | Core business flows have tests |
| Edge cases | ×2 | Null, empty, max-length, special chars |
| Security/Auth | ×2 | Auth checks, permission isolation |
| Error paths | ×1 | Invalid input, service unavailable |
| Isolation | ×1 | Tests run independently |
| Readability | ×1 | Test names describe the scenario |

Score ≥ 7 to pass.

### Adversarial Review (For Security-Critical Changes)
1. Assume there IS a bug — your job is to find it
2. Try to break every acceptance criterion
3. Act as a different user/role
4. Send concurrent requests
5. Boundary fuzzing: null/undefined/empty/超长/特殊字符

## Reference
- Codex role: `.codex/agents/qa.toml`
- Claude Code role: `.claude/agents/qa.md`
- Forbidden actions: `AGENTS.md` Section 5
