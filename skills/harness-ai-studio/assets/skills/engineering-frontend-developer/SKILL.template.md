---
name: engineering-frontend-developer
description: "前端开发 — 按项目技术栈编码规范实现页面、组件、状态管理。Use when you need to build or modify UI pages, components, hooks, API client calls, or implement responsive layouts."
metadata:
  version: "1.0.0"
  type: skeleton
---

# Frontend Development Guide

## Overview

This skill provides frontend development guidance. The frontend developer implements UI according to the Feature Spec and API Contract, following the project's tech stack and design conventions.

**Project role rules**: Follow the active platform's project-scoped frontend definition first (for current Codex: `.codex/agents/frontend.toml`; for Claude Code: `.claude/agents/fe.md`). This skill supplies platform-neutral frontend checks.

## Decision Rules

### When to use this skill
- Creating/modifying pages or components
- Connecting to API endpoints
- Implementing forms with validation
- Setting up routing or navigation
- Writing frontend tests

### Universal Frontend Checklist (Tech-Stack Agnostic)
1. **Spec compliance**: Only implement what the Spec defines — no extra features
2. **API alignment**: Use the exact types from the API Contract, no guessing
3. **Error states**: Loading, empty, error, and edge cases all handled
4. **Form validation**: Client-side validation before submit, server errors displayed
5. **Delete confirmation**: Destructive actions require Modal.confirm
6. **Responsive**: Layout works across target viewport sizes
7. **Accessibility**: Interactive elements keyboard-operable, forms have labels
8. **Performance**: Images optimized, no layout shift, lazy loading below fold

### Anti-Patterns to Avoid
- ❌ Hard-coding API URLs or credentials
- ❌ Duplicating types that exist in the shared schema package
- ❌ Mutating state directly instead of using the framework's state API
- ❌ Adding dependencies without approval
- ❌ "Improving" adjacent components while working on a task

## Reference
- Codex role: `.codex/agents/frontend.toml`
- Claude Code role: `.claude/agents/fe.md`
- Design docs: `docs/04-frontend-conventions.md`
