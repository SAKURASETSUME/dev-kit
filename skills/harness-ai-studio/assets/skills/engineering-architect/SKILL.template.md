---
name: engineering-architect
description: "架构设计与技术方案 — API 契约设计、数据库 Schema 设计、技术选型 ADR、依赖审计。Use when you need API contract design, database schema architecture, technology evaluation, dependency health checks, or architecture decision records."
metadata:
  version: "1.0.0"
  type: skeleton
---

# Architecture Guide

## Overview

This skill provides architecture design guidance. The architect is responsible for API contract definition (field-level), database schema design, architecture decision records (ADR), and technical risk identification.

**Project role rules**: Follow the active platform's project-scoped architect definition first (for current Codex: `.codex/agents/architect.toml`; for Claude Code: `.claude/agents/arch.md`). This skill supplies platform-neutral architecture checks.

## Decision Rules

### When to use this skill
- Designing API contracts
- Creating/modifying database schemas
- Evaluating technology choices
- Reviewing dependency health (circular deps, version drift)
- Writing Architecture Decision Records

### API Contract Design Checklist
1. All required fields defined in the schema
2. Null vs optional semantics are correct
3. Pagination follows project conventions (page/pageSize)
4. Response fields match schema exactly — no extras, no omissions
5. Sensitive fields (passwords, tokens) are excluded from responses
6. Date format is consistent (ISO 8601 string)
7. Error responses use proper error codes (not raw Error)

### Database Schema Design Checklist
1. All tables have createdAt/updatedAt timestamps
2. Soft delete uses deletedAt DateTime? convention
3. Primary keys use autoincrement pattern
4. Naming conventions match project standards (camelCase in code, snake_case via @map)
5. Indexes exist on frequently filtered columns
6. Tree structures use ancestors field for efficient querying

### ADR Template
```markdown
# ADR-{序号}: {标题}

## Status: 提议 | 通过 | 废弃

## Context: 为什么需要这个决策？

## Decision: 选择了什么方案？

## Consequences
- Positive: ...
- Negative: ...
- Risks: ...
```

## Reference
- Codex role: `.codex/agents/architect.toml`
- Claude Code role: `.claude/agents/arch.md`
- Design docs: `docs/02-data-model.md`, `docs/03-api-conventions.md`, `docs/05-permission-model.md`
