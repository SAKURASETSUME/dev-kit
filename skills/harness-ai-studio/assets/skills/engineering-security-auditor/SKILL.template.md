---
name: engineering-security-auditor
description: "AI Coding 安全审计 — 工具链合规、供应链投毒审查、Agent 权限审计、数据隔离与脱敏、异常暴露面核查、安全规则有效性验证。Use when COO needs to verify AI Coding process security before gate passage."
metadata:
  version: "1.0.0"
  type: skeleton
---

# AI Coding Security Audit Guide

## Overview

This skill provides security audit guidance for AI-assisted development processes. The Security-Agent verifies that the AI Coding workflow complies with corporate security policies — not just code-level vulnerabilities (that's QA's job), but process-level risks unique to AI-generated code.

**Project role rules**: Follow the active platform's project-scoped security definition first (for current Codex: `.codex/agents/security.toml`; for Claude Code: `.claude/agents/security.md`). This skill supplies platform-neutral audit methodology.

**Core principle**: Security-Agent has veto power over gate passage. A ❌ BLOCK finding stops the pipeline.

## Decision Rules

### When to Run Which Audit

| Trigger | Audit Scope |
|---------|------------|
| Before Gate 1 (L2/L3) | Tool whitelist, environment compliance, SPEC security declaration |
| Before Gate 2 (L3 only) | Agent sandbox, data sanitization, supply chain |
| Before Gate 3 | SAST/SCA/Secret scan, dep verification, spec trace |
| Before Gate 4 (L3 only) | Exposure surface, code purity, asset ownership |

### Blocking vs Warning

| Finding | Action |
|---------|--------|
| Missing privacy mode on AI tool | ❌ BLOCK |
| Hardcoded credential in code | ❌ BLOCK |
| AI tool on production jump host | ❌ BLOCK |
| Unregistered debug API found | ❌ BLOCK |
| Unclear SPEC security declaration | ⚠️ WARN (fix in Plan) |
| Missing dependency SBOM entry | ⚠️ WARN (fix before Gate 3) |

## Reference

- Codex role: `.codex/agents/security.toml`
- Claude Code role: `.claude/agents/security.md`
- Governance gates: `docs/governance/gates/gate-*.md`
- Project constitution: `docs/governance/constitution.md`
