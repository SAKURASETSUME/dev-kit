# Skill 选择指南

> 本文档列出 Harness+SDD 框架推荐的全部 Skill，按分类展示。初始化项目时可根据项目类型选择安装。

## ⚠️ 重要：Context Budget 限制

Claude Code 的 Skill 描述预算约为 context window 的 **1%**。超过 **10-15 个 Skill** 后，低优先级 Skill 的描述会被截断 → 永远不会被触发 → 等于白装。

| Skill 数量 | 状态 | 后果 |
|-----------|------|------|
| ≤ 10 | ✅ 安全 | 全部 Skill 正常触发 |
| 11-15 | ⚠️ 警告 | 部分低优先级 Skill 可能截断 |
| 16+ | 🔴 危险 | 大量 Skill 描述截断，浪费安装 |

**MCP 服务器不占 Skill 预算**，可以放心安装。以下推荐均标注 Skill 数量。

## 📊 按项目类型推荐（含数量限制）

### 全栈客户项目（有前端 + 后端）

| 分类 | 推荐度 | 安装量 |
|------|--------|--------|
| 前端 Skills | ⭐⭐⭐ 必装 | 4 个 |
| 后端 Skills | ⭐⭐⭐ 必装 | 19 个（2 包） |
| PM/产品 Skills | ⭐⭐ 推荐 | 16 个（1 包） |
| 飞轮/工作流 | ⭐⭐ 推荐 | 4 个（1 包） |
| MCP 服务器 | ⭐⭐⭐ 必装 | Playwright + CodeGraph |

### 内部管理系统（常见场景）

| 分类 | 推荐度 | 安装量 |
|------|--------|--------|
| 前端 Skills | ⭐⭐ 推荐 | 3 个（跳过高保真设计 Skill） |
| 后端 Skills | ⭐⭐⭐ 必装 | 19 个 |
| PM/产品 Skills | ⭐ 按需 | 仅 prd-writing |
| 飞轮/工作流 | ⭐⭐ 推荐 | 4 个 |
| MCP 服务器 | ⭐⭐⭐ 必装 | CodeGraph |

### 纯后端/API 项目

| 分类 | 推荐度 | 安装量 |
|------|--------|--------|
| 后端 Skills | ⭐⭐⭐ 必装 | 19 个 |
| PM/产品 Skills | ⭐ 按需 | 仅 api-contract-review |
| 飞轮/工作流 | ⭐ 可选 | 按需 |
| MCP 服务器 | ⭐⭐ 推荐 | CodeGraph |

---

## 🎨 前端 Skills（4 个）

### frontend-design（官方插件）
- **来源**: `claude-plugins-official` 市场
- **安装**: `claude plugin install frontend-design@claude-plugins-official`
- **功能**: 强制先定美学方向（极简/复古未来/Art Deco 等）再编码，禁止 Inter/Roboto 等 AI 同质化字体
- **推荐**: 所有有 UI 的项目

### ui-ux-pro-max
- **来源**: `nextlevelbuilder/ui-ux-pro-max-skill`（62.6K ⭐）
- **安装**: `npx uipro-cli init --ai claude`
- **功能**: 67 种 UI 风格、96 套配色、57 组字体配对、99 条 UX 准则，自动匹配产品类型
- **推荐**: 客户项目（需要原型设计）、对设计质量要求高的项目

### design-taste-frontend (Taste-Skill)
- **来源**: `Leonxlnx/taste-skill`（750+ ⭐）
- **安装**: `npx skills add Leonxlnx/taste-skill --skill "design-taste-frontend"`
- **功能**: AI 生成前端代码的「品味过滤器」— 读取需求后自动推断设计方向，通过 3 个旋钮（布局变异度/动效强度/信息密度）控制输出风格，禁止 AI-purple 渐变、Inter 字体、三列等宽卡片等 LLM 默认审美。与 `ui-ux-pro-max` 互补：后者提供风格选项池，前者过滤掉无聊选项
- **推荐**: 所有有前端 UI 的项目（1 个 Skill，预算友好）

### engineering-frontend-developer
- **来源**: `PeterHdd/agent-skills`
- **安装**: `npx skills add PeterHdd/agent-skills --skill engineering-frontend-developer`
- **功能**: React/Vue/Svelte 工程化模式、Core Web Vitals、ARIA 无障碍、Service Worker、代码分割
- **推荐**: 所有前端项目

---

## ☕ 后端 Skills（19 个，2 个安装包）

### 包 1: decebals/claude-code-java（18 Skills）
- **安装**: `npx skills add decebals/claude-code-java`
- **⚠️ 警告**: 一次安装 18 个 Skill，**单独就超过 12 红线**。如果还要装前端 Skill，强烈建议只选核心 5 个手动安装
- **核心 5 个（必选）**: `spring-boot-patterns` + `jpa-patterns` + `java-code-review` + `security-audit` + `api-contract-review`
- **推荐补充（3 个）**: `concurrency-review` + `test-quality` + `architecture-review`
- **需要时再装**: `performance-smell-detection` / `maven-dependency-audit` / `logging-patterns` / `design-patterns` / `solid-principles` / `clean-code` / `java-migration` / `changelog-generator` / `git-commit` / `issue-triage`
- **建议**: 安装完整包后，手动删除不需要的 Skill 目录（`.agents/skills/<skill-name>/`）控制在 10 个以内

| Skill | 触发场景 | 优先级 |
|-------|---------|--------|
| `spring-boot-patterns` | Controller/Service/Mapper 创建，Spring Boot 架构 | 🔴 核心 |
| `jpa-patterns` | JPA 查询优化，N+1 检测，懒加载 | 🔴 核心 |
| `java-code-review` | 代码审查：空指针、异常、事务边界 | 🔴 核心 |
| `security-audit` | OWASP Top 10，SQL 注入，JWT 安全 | 🔴 核心 |
| `api-contract-review` | REST API 设计，HTTP 语义，版本兼容 | 🔴 核心 |
| `concurrency-review` | 线程安全，竞态条件，Virtual Threads | 🟡 推荐 |
| `test-quality` | JUnit 5 + AssertJ 测试规范 | 🟡 推荐 |
| `architecture-review` | 包结构，模块边界，依赖方向 | 🟡 推荐 |
| `performance-smell-detection` | Streams/Collections 性能异味 | 🟢 按需 |
| `maven-dependency-audit` | Maven CVE 检查 | 🟢 按需 |
| `logging-patterns` | SLF4J + 结构化日志 + MDC | 🟢 按需 |
| `design-patterns` | Factory/Builder/Strategy 选型 | 🟢 按需 |
| `solid-principles` | SOLID 审查 | 🟢 按需 |
| `clean-code` | DRY/KISS，重构 | 🟢 按需 |
| `java-migration` | Java 版本升级 | 🟢 按需 |
| `changelog-generator` | Changelog 生成 | 🟢 按需 |
| `git-commit` | Conventional Commits | 🟢 按需 |
| `issue-triage` | Issues 分类 | 🟢 按需 |

### 包 2: engineering-best-practices-2026（1 Skill）
- **安装**: `npx skills add skylarng89/engineering-best-practices-skill`
- **功能**: 2026 工程最佳实践 — OWASP/零信任/幂等性/并发/OpenTelemetry/预合并检查清单
- **推荐**: 所有后端项目

---

## 📋 PM/产品 Skills（16 个，1 个安装包）

### 包: assimovt/productskills
- **安装**: `npx skills add assimovt/productskills`
- **⚠️ 警告**: 16 个 Skill，单独超过红线。内部项目通常只需要 `prd-writing` + `scope-cutting`（2 个），其余的竞争分析/定位/战略等不需要。
- **客户端项目推荐（5 个）**: `problem-validation` + `prd-writing` + `feature-prioritization` + `scope-cutting` + `roadmap-planning`
- **内部项目推荐（2 个）**: `prd-writing` + `scope-cutting`
- **建议**: 安装完整包后，删除不需要的 Skill 目录

| 阶段 | Skill | 方法论 | 优先级 |
|------|-------|--------|--------|
| 🔍 需求挖掘 | `problem-validation` | 频次/强度/付费意愿/现有方案 |
| 🔍 需求挖掘 | `user-interview` | Mom Test + YC Five Questions |
| 🔍 需求挖掘 | `jtbd-analysis` | Jobs-to-be-Done + Forces of Progress |
| 📋 Spec | `prd-writing` | 结构化 PRD，可量化成功标准 |
| 📋 Spec | `feature-prioritization` | RICE 评分 + Enabler/Blocker |
| 📋 Spec | `scope-cutting` | Shape Up 固定时间可变范围 |
| 📋 Spec | `bet-sizing` | Shape Up appetite + Bezos Type 1/2 |
| 🗺️ 规划 | `roadmap-planning` | Now/Next/Later 结果导向 |
| 🗺️ 规划 | `strategy-doc` | Playing to Win + Rumelt 战略内核 |
| 🗺️ 规划 | `opportunity-mapping` | Teresa Torres 机会解决方案树 |
| 📊 度量 | `metrics-framework` | North Star + 输入/输出树 + 反指标 |
| 📊 度量 | `research-synthesis` | 原子化研究方法 |
| 🚀 发布 | `launch-plan` | 静默/软启动/重磅 三级发布 |
| 🎯 战略 | `competitor-analysis` | 功能矩阵 + 定位图 + 差距分析 |
| 🎯 战略 | `product-positioning` | Obviously Awesome 五步法 |
| 🧪 验证 | `experiment-design` | 假设驱动 + 样本量计算 |

> ⚠️ 内部管理系统通常不需要竞争分析/产品定位等战略 Skill，仅保留 prd-writing + scope-cutting 即可。

---

## 🔄 飞轮/工作流 Skills（4 个，1 个安装包）

### 包: nabeelhyatt/coworkpowers
- **安装**: `npx skills add nabeelhyatt/coworkpowers`

| Skill | 功能 |
|-------|------|
| `workflow-research` | 任务执行前充分调研和规划 |
| `workflow-work` | 按调研结论执行任务 |
| `workflow-review` | 8 维度并行审查（清晰度/语气/完整性/敏感性/风险/战略对齐等） |
| `workflow-compound` | 沉淀经验教训，更新模板和规则 |

---

## 🌐 MCP 服务器（2 个）

### Playwright MCP（浏览器自动化）
- **安装**: `claude mcp add playwright -s user -- npx @playwright/mcp@latest`
- **功能**: 25+ 浏览器工具，可访问性树快照，Core Web Vitals，截图
- **推荐**: 有前端 UI 的项目

### CodeGraph MCP（代码知识图谱）
- **安装**: `claude mcp add codegraph -s user -- codegraph serve --mcp`
- **前置**: 需要先安装 `codegraph` CLI（`brew install codegraph` 或 `cargo install codegraph`）
- **初始化**: `codegraph init -i`（在项目根目录执行，生成 `.codegraph/` 目录）
- **功能**: 语义搜索、调用链追踪、影响分析、符号级代码理解
- **推荐**: 所有项目

---

## 🎯 快速决策表

| 我的项目是... | 必装 | 推荐 | 可选 |
|-------------|------|------|------|
| 全栈客户项目 | frontend-design + ui-ux-pro-max + design-taste-frontend + decebals/claude-code-java + Playwright + CodeGraph | productskills + coworkpowers | engineering-frontend-developer |
| 内部管理系统 | frontend-design + design-taste-frontend + decebals/claude-code-java + CodeGraph | engineering-frontend-developer + coworkpowers | prd-writing |
| 纯后端 API | decebals/claude-code-java + CodeGraph | engineering-best-practices-2026 | coworkpowers |
| 纯前端 SPA | frontend-design + design-taste-frontend + engineering-frontend-developer + Playwright + CodeGraph | ui-ux-pro-max | coworkpowers |
