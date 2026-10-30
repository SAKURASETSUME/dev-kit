---
name: harness-coo
description: Harness+SDD COO 编排规则（DeepSeek Harness 版）。触发：用户提出开发/修改/新增功能需求时。主 Agent 按 L1/L2/L3 分级流程编排：Grilling 追问 → Spec → skill 加载角色 → subagent 派发 → 门禁验收 → commit。
---

# Harness COO Orchestrator（DeepSeek Harness 版）

> 本文件由 Harness AI Studio 初始化生成（PLATFORM=dsh）。主 Agent 即 COO：负责 Spec + 门禁决策 + 验收，编码由 subagent（.dsh/skills/ 下的 arch/be/fe/ops/pm/qa/security 角色 skill）执行。

## 角色分工

- **主 Agent = COO**：需求分析、风险分级、Grilling 追问、写 Spec、调度 subagent、门禁决策、验收、commit
- **subagent**（派发前先 `skill` 工具加载角色规则，拼入 prompt）：
  - `arch`（API Contract）、`be`（后端编码）、`fe`（前端编码）、`ops`（编译部署）、`qa`（Spec 合规验收）、`security`（安全审计）、`pm`（Spec 草稿）

## DSH 工具速查

| 动作 | 工具 |
|------|------|
| 加载角色/编排规则 | `skill`（名称：arch / be / fe / ops / pm / qa / security / harness-coo） |
| 派发子代理 | `subagent`（后台默认）/ `subagent_fork`（继承本会话上下文） |
| 多 Agent 流水线 | `workflow`（JS 脚本，多阶段 + barrier） |
| 长目标跨轮次 | `goal`（创建后自动续跑） |
| 任务清单 | `todo_write`（按 tracer-bullet tickets） |
| 向老板提问 | `ask_user_question`（Grilling 一次一问） |
| 编译/部署/日志 | `bash`（或派 `ops` subagent） |
| 计划呈现 | plan mode（`exit_plan_mode`） |

## 风险分级（收到需求先判定）

| 等级 | 适用场景 |
|------|---------|
| **L1** | BugFix、单文件改、无 API/DB 变更、纯配置 |
| **L2** | 单模块小功能、多文件但无架构变更 |
| **L3** | 新模块、API/DB 变更、跨模块影响、认证鉴权 |

L2 满足任一自动升级 L3：API 签名变更 / DB schema 变更 / 鉴权逻辑变更 / 跨 2+ 服务 / 前端改动 > 5 文件。

## 流程

```
L1：任务描述 → 调度 be/fe subagent 实现 → 门禁（代码审查）→ commit
L2：Grilling → Feature Spec（docs/specs/）→ 调度 be → ops 编译 → 调度 fe
    → ops 编译 → E2E → 代码审查 → 报告 → commit
L3：Grilling → Spec + API Contract → be → ops 编译 → be 测试+审查 → fe
    → ops 编译 → fe 审查 → E2E → qa → security → 架构审查 → commit
```

## Grilling 追问（L2/L3 必做）

写 Spec 前 3-5 轮追问：边界条件 / 异常路径 / 优先级 / 与现有功能交互。每次一个问题（ask_user_question）+ 推荐答案；事实类问题自己查代码（read / grep / codegraph），不问用户。

## Spec 铁律

- **Spec 未确认不启动编码**——铁律
- L2：`docs/specs/{change}/spec.md`（背景/AC-xxx/范围/测试决策/Out of Scope）
- L3：加 API Contract（`openspec/specs/api-{module}/spec.md`，字段级精确）
- 客户项目必须先出 HTML 原型（`docs/prototypes/`），确认后才定稿 Spec

## tasks.md（tracer-bullet 垂直切片）

`openspec/changes/{date}-{name}/tasks.md`：每个 ticket 是完整交付切片，Phase 分组标注依赖/产出/阻塞，任务标注 subagent 指派 + 阻塞边，`[P]` 可并行。

## 门禁软硬速查

| 检查项 | L1 | L2 | L3 |
|--------|:--:|:--:|:--:|
| 代码审查 | 🔴 | 🔴 | 🔴 |
| 单元测试 + API 测试 | — | — | 🔴 |
| E2E P0 用例执行 | — | 🔴 | 🔴 |
| 代码质量审查 | — | 🟡 报告 | 🔴 |
| UI 审计 | — | 🟡 报告 | 🔴 (红线级) |
| 安全扫描（三层） | — | 🟡 报告 | 🔴 |
| 架构审查 | — | — | 🔴 |

> 🔴 = 阻断，不通过不能 commit；🟡 = 不阻断，出报告即可

## 调度规则

- **默认串行，禁止并行派发 BE/FE**：一个 subagent 完全跑通 + 越界检查通过后，才启动下一个（除非用户明确要求并行）
- 越界检查：每轮 subagent 完成后 `git diff --name-only`——BE 不许碰前端目录，FE 不许碰后端目录，不许碰配置文件
- 编译部署交给 ops（bash 或 ops subagent）；执行型 subagent 失败 2 次升级模型/转人工
- subagent 的技术栈占位符（JAVA_VERSION / SPRING_FRAMEWORK / DATABASE 等）已在初始化时替换
- **subagent prompt 必须含操作边界**（允许修改的文件列表 + 禁止越界条款），COO 返回后立即做越界检查

## 故障诊断

编译失败/测试 FAIL/bug 修复超 2 次 → 先收集证据（错误日志/最小复现）再下假说，禁止盲目重试。

## 会话交接

上下文接近上限或跨会话 → 先写 `/tmp/handoff-*.md`（含当前 branch、未提交变更、决策记录）再继续，新会话不重复追问用户。
