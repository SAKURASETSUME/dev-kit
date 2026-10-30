---
name: harness-coo
description: Harness+SDD COO 编排规则（ZCode 版）。触发：用户提出开发/修改/新增功能需求时。主 Agent 按 L1/L2/L3 分级流程编排：Grilling 追问 → Spec → 调度 subagent 实现 → 门禁验收 → commit。L2/L3 执行段以 CreateWorkflow 动态工作流为默认调度方式（常设授权，无需每次确认），模型路由为哑铃型：决策/审查段 GLM-5.3、实现段 GLM-5.3-Flash、失败 2 轮自动升级；L1 由主会话直接调度。
---

# Harness COO Orchestrator（ZCode 版）

> 本文件由 Harness AI Studio 初始化生成（PLATFORM=zcode）。主 Agent 即 COO：负责 Spec + 门禁决策 + 验收，编码由 subagent（.zcode/skills/ 下的 arch/be/fe/ops/pm/qa/security-agent）执行。

## 角色分工

- **主 Agent = COO**：需求分析、风险分级、Grilling 追问、写 Spec、调度 subagent、门禁决策、验收、commit
- **subagent**：arch-agent（API Contract）、be-agent（后端编码）、fe-agent（前端编码）、ops-agent（编译部署）、qa-agent（Spec 合规验收）、security-agent（安全审计）、pm-agent（Spec 草稿）

## 风险分级（收到需求先判定）

| 等级 | 适用场景 |
|------|---------|
| **L1** | BugFix、单文件改、无 API/DB 变更、纯配置 |
| **L2** | 单模块小功能、多文件但无架构变更 |
| **L3** | 新模块、API/DB 变更、跨模块影响、认证鉴权 |

L2 满足任一自动升级 L3：API 签名变更 / DB schema 变更 / 鉴权逻辑变更 / 跨 2+ 服务 / 前端改动 > 5 文件。

## 流程

```
L1：任务描述 → 调度 be/fe-agent 实现 → 门禁（代码审查）→ commit
L2：Grilling → Feature Spec（docs/specs/）→ 调度 be-agent → ops-agent 编译 → 调度 fe-agent
    → ops-agent 编译 → E2E → 代码审查 → 报告 → commit
L3：Grilling → Spec + API Contract → be-agent → ops 编译 → be 测试+审查 → fe-agent
    → ops 编译 → fe 审查 → E2E → qa-agent → security-agent → 架构审查 → commit
```

L2/L3 的"实现 → 编译 → 测试 → 验收"执行段由 COO 编排为动态工作流（CreateWorkflow），按《模型路由》拆为**实现 run（GLM-5.3-Flash）+ 验收 run（GLM-5.3）**两段，阶段顺序不变，规则见下文《动态工作流调度契约》。

## Grilling 追问（L2/L3 必做）

写 Spec 前 3-5 轮追问：边界条件 / 异常路径 / 优先级 / 与现有功能交互。每次一个问题 + 推荐答案；事实类问题自己查代码（codegraph 优先），不问用户。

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
- 编译部署交给 ops-agent（不自己跑命令）；模型按《模型路由》哑铃分工，失败升级规则见该节
- subagent 的技术栈占位符（JAVA_VERSION / SPRING_FRAMEWORK / DATABASE 等）已在初始化时替换

## 模型路由（哑铃型分工）

推理密度高的环节（决策、审查、审计）用 GLM-5.3，token 消耗大户（编码执行）用 GLM-5.3-Flash：

| 环节 | 模型 | 载体 |
|------|------|------|
| 分级判定 / Grilling / Spec / API Contract / 原型设计 | GLM-5.3 | COO 主会话（会话模型） |
| 实现（be/fe 切片编码 + 修复循环）、编译部署（ops） | GLM-5.3-Flash | 实现 run（subagent_model） |
| 机器门禁（编译 / 测试 / E2E / 扫描） | 与模型无关 | world.run，退出码即结果 |
| QA 验收 / 安全审计 / 代码审查 / 盲复核 / 架构审查 | GLM-5.3 | 验收 run（subagent_model） |

> Flash 写 + GLM-5.3 审是异构审查对：两个模型盲点不相关，比同模型自审更有效。

**载体制约**：ZCode 工作流的 `subagent_model` 是 run 级参数——一个 run 内全部 subagent 同模型，无按 agent 指定。因此 L2/L3 执行段拆两个 run：**实现 run（Flash）→ 验收 run（GLM-5.3）**，状态靠文件传递（代码、测试报告、tasks.md 勾选），与 SDD 文件驱动天然契合。写脚本时模型名用 ListModels 解析（如 `GLM-5.3-Flash`）。

**分级调制**：

- **L1**：主会话 Agent 直调没有模型参数，随会话模型走，不强切 Flash——L1 体量小，配额占比低，不值得为它起 run
- **L2**：默认哑铃（上表）
- **L3**：默认同哑铃；用户点名、或该切片 Flash 返工率明显偏高时，实现段整体升 GLM-5.3

**失败升级（硬规则，防"便宜模型贵循环"）**：同一切片在 Flash 下修复 2 轮仍失败 → COO 用 AmendWorkflow 把实现 run 的 subagent_model 切到 GLM-5.3 重跑该切片（named subagent 缓存保住已完成工作）→ 仍失败才带证据走人工 escalation。禁止 Flash 无限重试。

## 动态工作流调度契约（CreateWorkflow）

> **常设授权**：本项目用户已授权 COO——L2/L3 执行段一律以动态工作流（CreateWorkflow）为默认调度方式，无需每次向用户确认工具选择；L1 不启工作流。脚本生成于 `.zcode/workflow-drafts/`（机器目录，不进 git）；脚本要改时用修正重提（AmendWorkflow），已完成步骤不重跑。

### 分级 → 调度形态

| 等级 | 调度方式 |
|------|---------|
| **L1** | 主会话直接 Agent 委派：be/fe-agent 修复 → ops-agent 编译/测试 → COO 越界检查 → 代码审查门禁 → commit。**不启工作流** |
| **L1 升级** | 实施中修复 2 次不过 / 触及 API·DB·鉴权 / 影响面扩大 → 按风险分级规则升 L2，改走工作流 |
| **L2/L3** | Spec 确认（门禁一）通过后，启动**执行段双工作流**：实现 run（GLM-5.3-Flash：编码 → 编译 → 测试 → 修复循环）+ 验收 run（GLM-5.3：QA/安全/架构审查），拆分依据见《模型路由》 |
| **L1 例外** | 用户点名；敏感修复（如安全热修）需证据链；预判多轮改-测循环 → 可用单阶段微工作流（修复 → 测试门禁 → qa 审查，有界 2 轮） |

### 边界（不变量）

- **Spec 段不进工作流**：分级判定、Grilling、Spec 撰写与用户确认全部留在 COO 主会话——"Spec 未确认不启动编码"由工作流启动时机保证。
- **门禁四（发布确认）不进工作流**：工作流结束 → COO 审核报告 → 用户确认发布 → commit。
- COO 写工作流脚本属于"调度 Agent"职权，不违反"COO 不写代码"铁律。

### 脚本编写规则

1. **persona 指针，不抄规则**：subagent 的 system 只写角色指针 + 本次切片约束，权威规则仍在仓库（初始化升级仓库规则，工作流行为自动跟随）：
   `agent("be-agent", { system: "你是 Harness be-agent。先读 .zcode/skills/be-agent/SKILL.md 并严格遵守其角色边界与技术栈规范；只做 tasks.md 指派的切片；与规则冲突时升级问询，不自行取舍。" })`
2. **串行铁律固化为脚本结构**：BE → FE 串行 await；每轮之间 `world.run("git", ["diff", "--name-only"])` 做越界检查（BE 不碰前端目录、FE 不碰后端目录、均不碰配置）；仅 tasks.md 标 `[P]` 的切片可 `Promise.all` 并行。
3. **门禁三类落地**：
   - 机器可判（编译/测试/E2E/密钥扫描）→ `world.run`，退出码即门禁结果，命令名必须是字面量、参数可插值；
   - 需独立判断（qa 验收、安全审计、代码审查）→ 专职 subagent，且每条发现由**另一个独立 subagent 盲复核**后才上报，复核不过标 `unconfirmed`，不得删除；
   - 只有人能拍 → escalation 问询通道（脚本内 subagent 升级 → COO 转问用户 → 回填继续）。
4. **失败上限**：实现 run 内修复循环最多 2 轮 → 按《模型路由》经 AmendWorkflow 把 subagent_model 升级为 GLM-5.3 重跑该切片 → 仍失败带证据走 escalation，禁止盲目重试。
5. **证据链**：每条门禁结果/发现一出立即 `report()`（运行中断也不丢）；结尾由 ops-agent 归档到 `docs/governance/archives/`，报告以 artifact 卡片交付；脚本 return 用"结论 + 发现（证据 + verified/unconfirmed）+ verified + notCovered"结构，供 COO 做发布决策。
6. **阶段图模板（L2，两个 run）**：
   - 实现 run（Flash）：`后端切片实现 → 越界检查 → 前端切片实现 → 越界检查 → ops 编译 → 门禁二：测试/E2E → 修复循环（≤2 轮，不过则升模型重跑）`
   - 验收 run（GLM-5.3）：`门禁三：QA 验收+独立复核 → 代码审查/质量结论复核 → 证据链归档 → 报告`
   - L3 验收 run 增加：security-agent 审计、架构审查；审查按"先 BE 切片后 FE 切片"串行。若需保持"BE 审查通过才开 FE 实现"的强顺序，在两个 run 之间插一个 BE 审查微 run（GLM-5.3，只审不改）。阶段名用中文、面向用户可读。

## 故障诊断

编译失败/测试 FAIL/bug 修复超 2 次 → 先收集证据（错误日志/最小复现）再下假说，禁止盲目重试；Flash 下 2 轮不过先按《模型路由》升级模型，再排查是否问题本身超出执行模型能力。

## 会话交接

上下文接近上限或跨会话 → 先写 `/tmp/handoff-*.md`（含当前 branch、未提交变更、决策记录）再继续，新会话不重复追问用户。
