# Skill 选择指南

> 本文档列出 Harness AI Studio 框架推荐的全部 Skill，按分类展示。初始化项目时可根据项目类型选择安装。

## ⚠️ 重要：Context Budget 限制

Claude Code 的 Skill 描述预算约为 context window 的 **1%**。超过 **10-15 个 Skill** 后，低优先级 Skill 的描述会被截断 → 永远不会被触发 → 等于白装。

| Skill 数量 | 状态 | 后果 |
|-----------|------|------|
| ≤ 10 | ✅ 安全 | 全部 Skill 正常触发 |
| 11-15 | ⚠️ 警告 | 部分低优先级 Skill 可能截断 |
| 16+ | 🔴 危险 | 大量 Skill 描述截断，浪费安装 |

**MCP 服务器不占 Skill 预算**，可以放心安装。

---

## 📊 按项目类型推荐

### Java 全栈项目（Spring Boot + Vue 3）

| 分类 | 推荐度 | Skill |
|------|--------|-------|
| 前端 Skills | ⭐⭐⭐ | frontend-design + design-taste-frontend + ui-ux-pro-max（客户项目）/ frontend-design + design-taste-frontend（内部项目） |
| 后端 Skills | ⭐⭐⭐ | decebals/claude-code-java（按需挑选 5-8 个核心，不全装 18 个） |
| PM/产品 Skills | ⭐⭐ | prd-writing + scope-cutting（从 assimovt/productskills 挑选） |
| 飞轮/工作流 | ⭐⭐ | coworkpowers（4 个） |
| MCP 服务器 | ⭐⭐⭐ | Playwright + CodeGraph |
| 代码审查 | ⭐⭐ | code-review + security-review |

### TypeScript 全栈项目（Next.js + tRPC + Prisma）

| 分类 | 推荐度 | Skill |
|------|--------|-------|
| 前端 Skills | ⭐⭐⭐ | frontend-design + design-taste-frontend（官方插件） |
| 后端 Skills | ⭐⭐ | 用 `.claude/agents/be.md` 规则替代，不装 Java Skills |
| PM/产品 Skills | ⭐ | prd-writing（按需安装） |
| 飞轮/工作流 | ⭐⭐ | coworkpowers（4 个） |
| MCP 服务器 | ⭐⭐⭐ | Playwright + CodeGraph |
| 代码审查 | ⭐⭐ | code-review + security-review（全局插件） |
| OpenSpec | ⭐⭐⭐ | openspec-*（4 个，项目级） |

> **TypeScript 栈说明**：`decebals/claude-code-java`（18 个 Java Skill）全不适用。后端开发依赖 `.claude/agents/be.md` 规则 + CLAUDE.md 约束 + 全局 `code-review` 插件。这是 admin-base 项目验证过的模式。

### 纯后端 API 项目

| 分类 | 推荐度 | Skill |
|------|--------|-------|
| 后端 Skills | ⭐⭐⭐ | 按技术栈选对应 Skill 包 |
| 代码审查 | ⭐⭐ | code-review + security-review |
| 飞轮/工作流 | ⭐ | 按需 |
| MCP 服务器 | ⭐⭐ | CodeGraph |

---

## 🎨 前端 Skills

### frontend-design（官方插件）
- **来源**: `claude-plugins-official` 市场
- **安装**: `claude plugin install frontend-design@claude-plugins-official`
- **功能**: 强制先定美学方向再编码，禁止 AI 同质化设计
- **推荐**: 所有有 UI 的项目

### design-taste-frontend (Taste-Skill)
- **来源**: `Leonxlnx/taste-skill`（750+ ⭐）
- **安装**: `npx skills add Leonxlnx/taste-skill --skill "design-taste-frontend"`
- **功能**: AI 生成前端代码的「品味过滤器」— 读取需求后自动推断设计方向，通过 3 个旋钮（布局变异度/动效强度/信息密度）控制输出风格，禁止 AI-purple 渐变、Inter 字体、三列等宽卡片等 LLM 默认审美。与 `ui-ux-pro-max` 互补：后者提供风格选项池，前者过滤掉无聊选项
- **推荐**: 所有有前端 UI 的项目（1 个 Skill，预算友好），TypeScript 栈同样适用

### ui-ux-pro-max
- **来源**: `nextlevelbuilder/ui-ux-pro-max-skill`
- **安装**: `npx uipro-cli init --ai claude`
- **功能**: 68 种 UI 风格 + 26 种色彩方案 + 50 种字体方案
- **推荐**: 客户项目（需要高保真原型）

### engineering-frontend-developer
- **来源**: `PeterHdd/agent-skills`
- **安装**: `npx skills add PeterHdd/agent-skills --skill engineering-frontend-developer`
- **功能**: 前端工程化实践（性能优化、无障碍、Bundle 分析）
- **推荐**: 生产级前端项目

---

## ☕ 后端 Skills（Java 栈）

### decebals/claude-code-java（18 个 Skill）
- **安装**: `npx skills add decebals/claude-code-java`
- **⚠️ 全套 18 个超过安全线，建议只挑核心 5-8 个：**
  - `spring-boot-patterns` — Spring Boot 最佳实践
  - `jpa-patterns` — JPA 查询优化
  - `java-code-review` — 代码审查
  - `security-audit` — 安全审计
  - `api-contract-review` — API 契约审查
  - `concurrency-review` — 并发审查
  - `test-quality` — 测试质量
  - `architecture-review` — 架构审查

---

## 🔄 飞轮/工作流 Skills

### coworkpowers（4 个 Skill）
- **来源**: `nabeelhyatt/coworkpowers`
- **安装**: `npx skills add nabeelhyatt/coworkpowers`
- 包含：`workflow-research` / `workflow-work` / `workflow-review` / `workflow-compound`
- **推荐**: 所有项目（4 个 Skill，在预算内）

---

## 📋 PM/产品 Skills

### assimovt/productskills（16 个 Skill）
- **安装**: `npx skills add assimovt/productskills`
- **⚠️ 全套 16 个超过安全线，建议只挑 2 个核心：**
  - `prd-writing` — 结构化 PRD 编写
  - `scope-cutting` — MVP 范围裁剪

---

## 🌐 MCP 服务器（不占 Skill 预算）

### Playwright MCP
- **安装**: `claude mcp add playwright -s user -- npx @playwright/mcp@latest`
- **用途**: 浏览器自动化（原型验证、E2E 测试、截图）

### CodeGraph MCP
- **安装**: `claude mcp add codegraph -s user -- codegraph mcp`
- **用途**: 代码知识图谱（语义搜索、调用链追踪、影响分析）

---

## 📊 Skill 数量计算

```
MCP 服务器不占 Skill 预算，不计算在内。

推荐组合（TypeScript 全栈）：4 openspec + 4 coworkpowers + 1 frontend-design + 1 design-taste-frontend + 2 code-review = 12 ⚠️
推荐组合（Java 全栈）：5-8 java + 4 coworkpowers + 2-3 frontend + 2 code-review = 13-17 ⚠️
```
