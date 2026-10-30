# AGENTS.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

## 5. AI 行为禁止清单

以下行为在任何情况下都禁止。遇到灰色地带时升级给 COO-Agent 或老板决策，**不猜测、不假设、不自行决定**。

### 🚫 代码修改禁区

- ❌ **不得删除任何文件** — 即使"看起来没用"、无引用、未被导入
- ❌ **不得删除大段代码** — 超过 5 行的删除必须先确认
- ❌ **不得"顺手"修改任务范围外的代码** — 即使它"写得不好"、"明显有 bug"、"不符合最佳实践"。发现了可以报告，但不可以改
- ❌ **不得修改函数/接口签名** — 除非 Spec 或任务描述明确要求。包括方法名、参数列表、返回值类型、异常声明
- ❌ **不得修改 API 响应字段名或类型** — 会影响前端/下游消费者
- ❌ **不得修改数据库表结构** — 除非 Spec 明确要求且附带 DDL 脚本
- ❌ **不得修改配置文件** — 包括但不限于：`application.yml`、`application-dev.yml`、`.env`、`docker-compose.yml`、`pom.xml` 依赖、`package.json` 依赖、nginx 配置。除非任务明确要求

### 🚫 依赖与工具禁区

- ❌ **不得添加第三方依赖** — 无论是 npm/maven/pip/gem/cargo。即使"这个库能更快解决问题"
- ❌ **不得升级/降级已有依赖版本** — 即使"这个版本有安全漏洞"（安全漏洞需要报告，由老板或 Ops-Agent 决定）
- ❌ **不得引入新的技术组件** — 如换 ORM、换缓存库、换 HTTP 客户端、换状态管理方案
- ❌ **不得全局安装新的 CLI 工具或用它们修改项目** — 如 `prettier --write` 全量格式化

### 🚫 决策禁区 —— 遇此停手，升级给人

- ❌ **不得自行解释模糊需求** — 不确定就问，列出理解歧义点。禁止"我觉得应该是这个意思"
- ❌ **不得做架构决策** — 如选型、分层方案、模块拆分。这是 Arch-Agent 的事
- ❌ **不得做产品决策** — 如"这个功能多余我跳过了"、"用户应该还需要XX我加上了"
- ❌ **不得假设用户意图** — 需求不清晰 → 列出疑点 → 等澄清。不自行填补空白
- ❌ **不得忽略 Spec 约束** — 发现 Spec 有问题 → 反馈 COO → 等 Spec 更新后再改代码。不自行"修正"Spec

### 🚫 破坏性变更 —— 明确边界

以下变更视为**破坏性变更**，必须先升级确认：

- 修改了任何对外的 API 签名（路径、方法、参数、响应结构）
- 数据库迁移脚本（DDL/DML 变更）
- 修改了配置文件（端口、连接串、环境变量）
- 删除了超过 5 行代码
- 修改了共享类型定义/接口
- 变更了认证/鉴权逻辑

**破坏性变更流程**：停手 → 报告影响范围 → 等老板确认 → 更新 Spec → 执行变更

---

## 6. 有效性验证

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

**The 禁止清单 is working if:** zero instances of "I thought it was unused so I deleted it", zero surprise dependency additions, and zero architecture decisions made without approval.
