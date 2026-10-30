---
name: engineering-backend-developer
description: "后端开发 — 按项目技术栈编码规范实现 API、数据库操作、业务逻辑。Use when you need to create or modify API endpoints, database schemas, migrations, background jobs, permissions, or backend business logic."
metadata:
  version: "1.0.0"
  type: skeleton
---

# Backend Development Guide

## Overview

This skill provides backend development guidance. The backend developer implements features according to the API Contract and Feature Spec, following the project's tech stack conventions.

**Project role rules**: Follow the active platform's project-scoped backend definition first (for current Codex: `.codex/agents/backend.toml`; for Claude Code: `.claude/agents/be.md`). This skill supplies platform-neutral backend checks.

## Decision Rules

### When to use this skill
- Creating/modifying API endpoints
- Writing database queries or migrations
- Implementing authentication/authorization logic
- Adding background jobs or scheduled tasks
- Writing backend tests

### Universal Backend Checklist (Tech-Stack Agnostic)
1. **Spec compliance**: Implementation matches the API Contract field-for-field
2. **Error handling**: Use proper error types with semantic codes (NOT_FOUND, FORBIDDEN, CONFLICT, etc.)
3. **Input validation**: All user input validated at the boundary
4. **Authorization**: Every mutation checks permissions
5. **Soft delete**: Queries filter out soft-deleted records
6. **Pagination**: List endpoints always paginated with total count
7. **Transactions**: Multi-table writes wrapped in transactions
8. **N+1 prevention**: Batch queries instead of loop queries
9. **Audit logging**: Sensitive operations are logged

### Anti-Patterns to Avoid
- ❌ Returning raw database errors to clients
- ❌ Loading entire tables without pagination
- ❌ Hard-coding configuration values
- ❌ Ignoring soft-delete filters
- ❌ Mixing business logic in API handlers

## Reference
- Codex role: `.codex/agents/backend.toml`
- Claude Code role: `.claude/agents/be.md`
- Design docs: `docs/02-data-model.md`, `docs/03-api-conventions.md`
