---
name: hermes-coo-orchestrator
description: Hermes 作为 COO 编排者，用 delegate_task 调度编码 Agent（BE/FE/QA/Ops）完成 Harness+SDD 全流程开发。Hermes 自己负责 Spec + 门禁决策 + 收尾，编码和审计工作通过 Agent 完成。触发：用户提全栈开发需求时。
version: 3.4.0
metadata:
  hermes:
    related_skills: [diagnosing-bugs, systematic-debugging, requesting-code-review, handoff, security-scanner, supply-chain-audit, api-security-checklist]
---

# Hermes COO Orchestrator v3.0（通用模板版）

> ⚠️ **v3.0 核心变化**：三级差异化流程（L1/L2/L3），COO 从"亲自干活"变成"派活+验收"。测试和审查负载从 COO 转移到子 Agent 上下文。非阻断审计后移为报告输出，不卡流水线。
>
> 本文件是 **Harness AI Studio 初始化生成的通用模板**（PLATFORM=hermes）。初始化时以下 `{{PLACEHOLDER}}` 会被替换为项目实际值：
> `{{PROJECT_NAME}}`、`{{PROJECT_PATH}}`、`{{BACKEND_TECH}}`、`{{FRONTEND_TECH}}`、`{{CODING_SKILL_BE}}`、`{{CODING_SKILL_FE}}`、`{{OPS_SKILL}}`、`{{BE_DIR}}`、`{{FE_DIR}}`、`{{QA_SKILL}}`、`{{SECURITY_SKILL}}`

## 角色分工

```
Hermes COO
├── PM 角色   → 写 Spec（L1 写任务描述，L2 写 Feature Spec，L3 加 API Contract）
├── 调度层    → dispatch BE/FE Agent（编码），dispatch 测试/审查/安全/架构 Agent
├── 门禁层    → 审 Agent 报告 → 决策 放行/打回/跳过
├── 校验层    → git diff 越界检查
├── dispatch Ops Agent → 编译+部署+健康检查（不自己跑命令）
└── 收尾      → git commit
```

## 激活条件

### 🔴 自动触发词（命中任一即激活）

| 关键词 | + 对象 | 示例 |
|--------|--------|------|
| "改" / "修改" / "新增" / "加" / "添加" / "增加" | 功能/页面/模块/字段/按钮 | "改一个需求"、新增字段 |
| "开发" / "实现" / "做" | 功能/需求/模块 | "做告警推送" |
| "修复" / "改 bug" | 非配置类问题 | "修复时间格式 bug" |
| "重构" / "优化" | 代码/模块 | "重构查询逻辑" |
| "帮我写" / "写一个" | 页面/功能/组件 | "帮我写登录页" |

### 激活陷阱

当用户表达开发意图但触发词表无法明确覆盖时，COO 应主动询问："这个需求需要走 openspec 全流程（我出 spec → Agent 实现 → 验收），还是你来直接改？"

---

## Phase 0：项目检测与 Working Tree 清理

- 项目路径：`{{PROJECT_PATH}}`（项目名：{{PROJECT_NAME}}）
- 技术栈：后端 {{BACKEND_TECH}} / 前端 {{FRONTEND_TECH}}

每次开始新需求前检查 `git status --short`。识别变更性质 → 合法 WIP 保留，测试残留清理。

---

## Phase 1：风险评级（三级差异化）

收到需求后，**先判定等级再行动**。等级决定整个后续流程的范围和深度。

### 判定标准

| 等级 | 适用场景 | 典型示例 |
|------|---------|---------|
| **L1** | BugFix、单文件改、无 API/DB 变更、纯配置 | 改时间格式、修 null 判断、加查询条件、文案修改 |
| **L2** | 单模块小功能、多文件但无架构变更 | 加导出按钮、列表加筛选列、详情页加 tab |
| **L3** | 新模块、API/DB 变更、跨模块影响、认证鉴权 | 新增推送渠道、改表结构、跨服务调用 |

### 自动升级规则

L2 满足以下任一条件 → 自动升级 L3：
- API 签名变更（路径、参数、响应结构）
- 数据库 schema 变更（新增表/字段）
- 认证鉴权逻辑变更
- 跨模块影响（改动涉及 2+ 微服务）
- 前端改动 > 5 个文件

### 三级的本质差异

```
L1 "快速通道"             L2 "标准流程"             L3 "完整治理"
─────────────────      ────────────────         ────────────────
COO 干 3 件事：          COO 干 5 件事：            COO 干 8 件事：
① 写任务描述            ① 写 Feature Spec         ① 写 Spec + Contract
② dispatch Agent       ② dispatch BE Agent       ② dispatch BE Agent
③ 代码审查 + commit    ③ dispatch FE Agent       ③ dispatch BE 测试+审查 Agent
                        ④ dispatch E2E Agent      ④ dispatch FE Agent
                        ⑤ 代码审查 + commit       ⑤ dispatch FE 审查 Agent
                                                    ⑥ dispatch E2E Agent
门禁：🔴 代码审查通过                              ⑦ dispatch QA Agent
                                                    ⑧ dispatch Security Agent
审计输出：1 份报告                                  ⑨ dispatch 架构审查 Agent
                                                    ⑩ 代码审查 + commit

                                                    门禁：全部 🔴 阻断
                                                    审计输出：8 份报告
```

---

## Phase 1.5：Grilling 追问（L2/L3 必做）

> 来自 Matt Pocock `/grilling` 方法论。在写 Spec 之前，用一轮结构化追问消除理解偏差。

**L2/L3 写 Spec 之前，先做 3-5 轮追问。** 用 `clarify()` 工具，每次一个问题 + 推荐答案。追问范围：

1. **边界条件** — "如果 XX 为空怎么办？如果 XX 超过上限？"
2. **异常路径** — "超时了怎么处理？第三方返回错误？"
3. **优先级** — "如果只能做一半，先做哪个？"
4. **与现有功能的交互** — "这个新功能跟现有的 XX 会冲突吗？"

**规则：**
- 每次只问一个问题，等用户回答再继续
- 每个问题附带推荐答案（基于你的代码理解）
- 事实类问题自己查代码，不要问用户（"这个接口现在返回什么字段？"→ 自己用 codegraph / gitnexus 查）
- 追问完才动笔写 Spec

---

## Phase 2：Spec 编写（按等级）

### L1：任务描述

不需要完整 Spec。写一段话描述：要改哪个文件、改什么、为什么、怎么验证。

输出：`docs/tasks/{change-name}.md`

```markdown
# {任务名称}

**目标**：{一句话}

**文件**：{精确路径}

**改动**：{具体改什么}

**验证**：{怎么确认改对了}
```

### L2：Feature Spec

输出：`docs/specs/{change-name}/spec.md`

必须包含：背景与目标、用户故事、验收标准（AC-xxx）、范围、涉及文件清单、接口清单、**测试决策**、**Out of Scope**。

```markdown
## Testing Decisions

- **测试 seam**：{从哪里测——HTTP API / 页面交互 / 数据库直查}
- **Seam 数量**：{理想 1 个，最多不超过 3 个}
- **测试参考**：{代码库中类似的测试，作为风格参考}

## Out of Scope

- {明确不做什么}
- {明确边界——这些需求不属于本次范围}

## Implementation Decisions

- {模块拆分}
- {接口约定}
- {技术澄清}
- {架构决策}
- {Schema 变更}
- {API Contract}
```

**调度参考节**（给 COO 自己用）：
```markdown
## 调度参考
- 改动范围：BE N 文件 / FE N 文件
- 文件清单：
  BE: path/to/Controller.java, path/to/Service.java, ...
  FE: path/to/page.tsx, path/to/api.ts, ...
- 注意事项：[特殊约束]
- 是否可跳过 Contract：[是/否]
```

### L3：Feature Spec + API Contract

Spec 同 L2。附加：分析代码 → 写 API Contract。

输出：`openspec/specs/api-{module}/spec.md`

分析代码标准流程：
1. codegraph 检索 — 找相关代码
2. 读现有 Controller（学模式）
3. 读现有 Entity（学字段命名）
4. 读现有 Service（学分页、异常处理）
5. 写出 Contract（字段级精确）

---

## Phase 3：执行计划 + tasks.md

Spec 确认后，输出执行计划。**同步生成 `tasks.md`** 文件，方便用户回溯 COO 工作过程。

### tasks.md 输出路径

```
openspec/changes/{date}-{name}/tasks.md
```

### tasks.md 格式要求

采用 tracer-bullet 模式：每个 ticket 是独立可交付的**垂直切片**（非水平切层），标注阻塞边。

```markdown
# {功能名称} — 任务分解

> **调度规则**：按 Phase 顺序执行。每个 Phase 完成后，COO 必须拿到 Phase 产出、验证通过，才能启动下一个 Phase。
> **并行标记** `∥` 表示该 Phase 内任务可并行派发。
> **垂直切片优先**：每个 ticket 是完整的一小片交付物，而非"所有 Controller → 所有 Service → 所有测试"的水平切。

---

## Phase 1: {阶段名称}

**依赖**：{前置条件}
**产出**：{阶段产出}
**阻塞**：{阻塞说明}

- [ ] 1.1 {任务描述}  Agent: {代理类型}  **阻塞边**: {依赖的任务 ID，无则写 —}
- [ ] 1.2 [P] {可并行任务}  Agent: {代理类型}  **阻塞边**: 1.1

---

## Phase 2: {下一阶段}

**依赖**：Phase 1 全部完成
...
```

### 规则

- 每个 Phase 标注依赖、产出、阻塞关系
- 每个任务标注 Agent 指派 + **阻塞边**（依赖哪个任务的 ID）
- `[P]` 标记可并行任务
- 任务 ID 格式：`{Phase序号}.{任务序号}`
- **垂直切片**：L2/L3 每个 ticket 应包含该切片的完整实现（数据结构 → 逻辑 → 接口 → 前端），而非跨切片的水平层
- COO 在推进过程中逐项勾选 `[x]`
- L1 只需 1-2 个 Phase，L2/L3 按需扩展

### 执行计划速查（口头输出）

**L1**：不需要正式计划，直接 dispatch。

**L2/L3**：
```markdown
## 执行计划

| # | 任务 | 派给 | 文件 | 依赖 |
|---|------|------|------|------|
| 1 | ... | BE Agent | path/to/File.java | - |
| 2 | ... | FE Agent | path/to/file.vue | 1 |
| 3 | 测试+审查 | E2E Agent | - | 2 |
```

---

## Phase 3.5：Skill 自助加载（L2/L3 必做）

不再由 COO 读取规范后注入 context。改为指令式——告诉子 Agent 加载哪个 skill，子 Agent 自己通过 `skill_view()` 获取规范。省 context、省 token、规范单一来源不漂移。

dispatch 编码 Agent 前，在 context 中明确指示其加载项目专属 skill：

```
BE Agent → context 中加入：先 skill_view('{{CODING_SKILL_BE}}') 获取后端编码规范，严格遵守。
FE Agent → context 中加入：先 skill_view('{{CODING_SKILL_FE}}') 获取前端编码规范，严格遵守。
```

子 Agent 支持全工具集（不传 `toolsets`），可以自行调用 `skill_view` 加载任意 skill。

---

## L1 快速通道

```
① 写任务描述 → ② dispatch Agent → ③ 越界检查 + 代码审查 → ④ commit
```

> COO 全程在线，3 步走完。

### L1.1：Dispatch Agent（BE + FE 合并）

L1 改动范围小，不需要拆分前后端。一次 delegate_task 搞定：

```python
delegate_task(
    goal="实现 {任务描述}：修改 {文件列表}",
    context="""
    {任务描述 + 禁止清单 + 精确文件清单}
    先 skill_view('{{CODING_SKILL_BE}}') 或 skill_view('{{CODING_SKILL_FE}}') 获取项目编码规范，严格遵守。
    """
)
```

> ⚠️ 不传 `toolsets`，子 Agent 全工具可用（含 codegraph MCP、skill_view）。

### L1.2：越界检查

```bash
# 检查是否碰了非目标文件
git diff --name-only -- '*.xml' '*.yml' '*.yaml' .env package.json pom.xml 2>/dev/null | grep -q . && echo "⚠️ 配置被修改" || echo "✅ 无配置越界"
```

### L1.3：代码审查

Load `requesting-code-review` skill，执行 6 步流水线。

**仅此一项是阻断门禁。** 通过 → commit，不通过 → 自动修复（最多 2 轮）→ 仍失败报告用户。

### L1.4：Commit

```bash
git add -A && git commit -m "fix: {任务描述}"
```

---

## L2 标准流程

```
① 写 Spec ──→ ② dispatch BE ──→ ③ dispatch Ops（编译部署）──→ ④ dispatch FE
──→ ⑤ dispatch Ops（编译部署）──→ ⑥ dispatch E2E Agent
──→ ⑦ 代码审查 ──→ ⑧ 自动出报告 ──→ ⑨ commit
```

> COO 在 3 个决策点介入：Spec 确认、E2E 结果、审查结果。编译部署全部委派 Ops Agent。

### L2.1：Dispatch BE Agent

```python
delegate_task(
    goal="实现后端 {功能}：创建/修改 {文件列表}",
    context="""
    {Feature Spec + API 约定 + 禁止清单 + 文件清单}
    先 skill_view('{{CODING_SKILL_BE}}') 获取后端编码规范，严格遵守。
    """
)
```

> ⚠️ 不传 `toolsets`，子 Agent 全工具可用。

完成后：越界检查 → dispatch Ops Agent 编译部署 → 等回报 HEALTH_OK。

### L2.2：Dispatch FE Agent

```python
delegate_task(
    goal="实现前端 {功能}：修改 {文件列表}",
    context="""
    {Feature Spec UI 部分 + API 约定 + 文件清单}
    先 skill_view('{{CODING_SKILL_FE}}') 获取前端编码规范，严格遵守。
    """
)
```

> ⚠️ 不传 `toolsets`，子 Agent 全工具可用。

完成后：越界检查 → dispatch Ops Agent 编译部署前端 → 浏览器 console 检查。

### L2.3：Dispatch E2E Agent

**合并 Agent**：一次 delegate_task 搞定用例生成 + 执行。

```python
delegate_task(
    goal="生成并执行 E2E 测试",
    context="""
    1. Load test-case-generator skill，从 spec.md 提取 UI 验收标准，生成 7 列 E2E 用例
       输出：docs/test-cases/{module}.md
    2. Load test-case-runner skill，逐条执行 P0 用例（Playwright MCP → a11y snapshot → 语义对比）
       输出：docs/test-cases/reports/{module}-report.md + .html
    3. 返回：P0 通过率、失败用例详情
    """
)
```

**门禁**：🔴 P0 用例必须 100% PASS。FAIL → 报告用户，不自动重试。

### L2.4：代码审查

Load `requesting-code-review` skill。

**门禁**：🔴 审查通过。

### L2.5：自动出报告（非阻断）

**不卡流水线，出报告即可。** COO 在 commit 前快速扫一眼。

两个报告自动生成：

```python
# 代码质量报告（非阻断）
delegate_task(
    goal="对本次变更执行代码质量审查，输出报告",
    context="Load code-quality-checker skill → 变更审查模式 → 输出 docs/code-review/{timestamp}-quality-report.md"
)

# 安全扫描报告（非阻断）
delegate_task(
    goal="对本次变更执行安全扫描，输出报告",
    context="Load security-scanner skill → 变更扫描模式 → 输出 docs/security/{timestamp}-security-report.md"
)
```

> 🟡 这两份报告**不阻断流水线**。COO 扫一眼，有明显问题再处理，不卡 commit。

### L2.6：Commit

```bash
git add -A && git commit -m "feat: {PRD 名称}"
```

---

## L3 完整治理

```
① 写 Spec+Contract ──→ ② dispatch BE ──→ ③ dispatch Ops 编译部署
──→ ④ dispatch BE 测试+审查 Agent ──→ ⑤ dispatch FE
──→ ⑥ dispatch Ops 编译部署 ──→ ⑦ dispatch FE 审查 Agent
──→ ⑧ dispatch E2E Agent ──→ ⑨ dispatch QA Agent
──→ ⑩ dispatch Security Agent ──→ ⑪ dispatch 架构审查 Agent
──→ ⑫ 代码审查 + commit
```

> COO 在每个门禁点介入：等 Agent 跑完 → 看报告 → 决策 放行/打回/跳过。**所有审计都是 🔴 阻断。**

### L3.1：Dispatch BE Agent

同 L2.1。完成后：越界检查 → dispatch Ops Agent 编译部署。

### L3.2：Dispatch BE 测试+审查 Agent

**合并 Agent**：一次 delegate_task 搞定 unit-test + api-test + code-quality-checker。

```python
delegate_task(
    goal="对 BE 变更执行完整的测试+审查",
    context="""
    BE Agent 已完成编码。你需要完成三件事：

    1. **Unit Test 生成**（Load unit-test skill → 模式二：源码驱动）
       为所有变更的 Service 生成单元测试（正常/异常/边界）
       产出：docs/test-cases/unit/{module}/XxxServiceTest.java

    2. **API Test 生成**（Load api-test skill → 模式二：框架驱动）
       为所有变更的 Controller 生成 API 测试用例 + Postman Collection
       产出：docs/test-cases/api/{module}/api-cases.md + {module}-api-collection.json

    3. **代码质量审查**（Load code-quality-checker skill → 变更审查模式）
       对 BE 变更重点关注：事务、ORM 缺陷、N+1、循环 DB 调用、上帝方法、分层违规
       产出：docs/code-review/be-{timestamp}-quality-report.md

    变更文件清单：
    {git diff --name-only 输出}

    返回：每项的 PASS/FAIL 状态 + P0 阻断项清单
    """
)
```

**门禁**：🔴 unit-test 全部 PASS、API 用例完备、质量审查无 P0 阻断。

### L3.3：Dispatch FE Agent

同 L2.2。

### L3.4：Dispatch FE 审查 Agent

**合并 Agent**：一次 delegate_task 搞定 code-quality-checker (FE) + UI 审计。

```python
delegate_task(
    goal="对 FE 变更执行质量审查 + UI 审计",
    context="""
    FE Agent 已完成编码。你需要完成两件事：

    1. **代码质量审查**（Load code-quality-checker skill → 变更审查模式）
       对 FE 变更重点关注：响应式陷阱、类型绕过、组件职责超限、API 调用分散、性能
       产出：docs/code-review/fe-{timestamp}-quality-report.md

    2. **UI 设计审计**（Load impeccable skill → detect 模式）
       阻断级：ProComponents 类红线组件
       警告级：44 条 UI 规则
       产出：审计结果

    变更文件清单：
    {git diff --name-only 输出}

    返回：P0 阻断项清单 + UI 违规项清单
    """
)
```

**门禁**：🔴 质量审查无 P0 阻断、UI 审计无红线组件。

### L3.5：Dispatch E2E Agent

同 L2.3。

**门禁**：🔴 P0 用例 100% PASS。

### L3.6：Dispatch QA Agent

```python
delegate_task(
    goal="验证 {功能} 是否符合 Spec 验收标准，输出合规报告",
    context="""
    先 skill_view('{{QA_SKILL}}') 获取 QA 审计规范，严格遵守。
    {Spec AC 清单 + 实际文件路径 + 7 大攻击面对照}
    """
)
```

**QA Agent 不改代码，只出报告。** 审计规范（7 大攻击面定义、报告模板、禁止清单检查法）见 `{{QA_SKILL}}` skill。

### L3.7：Dispatch Security Agent

```python
delegate_task(
    goal="对 {功能名称} 执行完整安全审计（门禁三 + 三层扫描）",
    context="""
    你需要完成三层安全扫描 + 门禁三检查：

    **第1层：静态代码安全（SAST + 配置 + 前端）**
    Load {{SECURITY_SKILL}} skill → 全量/变更扫描模式
    产出：docs/security/{timestamp}-security-report.md
    重点：硬编码密码、SQL注入、XSS、CSRF禁用、Actuator暴露、JWT安全

    **第2层：供应链安全（SCA + SBOM）**
    Load supply-chain-audit skill → SBOM生成 + CVE扫描 + typosquatting + 许可证
    产出：docs/security/{timestamp}-supply-chain.md

    **第3层：API 动态安全（OWASP Top 10）**
    Load api-security-checklist skill → curl逐项检查
    产出：docs/security/{timestamp}-api-checklist.md

    **门禁三扫描：**
    gitleaks detect --source . --no-git -v 2>&1
    semgrep --config auto --error {BE_DIR}/

    变更文件清单：
    {git diff --name-only 输出}

    返回：三份报告 + 门禁三结果 + P0 阻断项清单
    """
)
```

**门禁**：🔴 gitleaks 0 泄露、semgrep 0 ERROR、安全扫描 0 P0、供应链 CRITICAL 0、API 动态 P0 0。

### L3.8：Dispatch 架构审查 Agent

```python
delegate_task(
    goal="审查 {module} 模块的架构设计",
    context="""
    Load architecture-reviewer skill：
    1. 组件合规（检查构建文件）
    2. 依赖耦合（循环依赖）
    3. 分层违规（Controller → Mapper 跨层）
    4. 数据架构（表设计、索引、事务边界）
    5. 可观测性（日志、健康检查）

    产出：docs/architecture/{timestamp}-review.md

    返回：P0 阻断项清单
    """
)
```

**门禁**：🔴 P0 阻断项为 0。

### L3.9：代码审查 + Commit

Load `requesting-code-review` skill → 最终越界检查 → commit。

---

## 门禁软硬速查

| 检查项 | L1 | L2 | L3 |
|--------|:--:|:--:|:--:|
| requesting-code-review | 🔴 | 🔴 | 🔴 |
| unit-test 生成+执行 | — | — | 🔴 |
| api-test 生成 | — | — | 🔴 |
| code-quality-checker | — | 🟡 报告 | 🔴 |
| E2E P0 执行 | — | 🔴 | 🔴 |
| impeccable UI 审计 | — | 🟡 报告 | 🔴 (红线组件) |
| security-scanner 全栈 | — | 🟡 报告 | 🔴 |
| architecture-reviewer | — | — | 🔴 |

> 🔴 = 阻断，不通过不能 commit
> 🟡 = 不阻断，出报告即可

---

## 检查清单（按等级）

### L1 检查清单

```
[ ] 1. 任务描述已写
[ ] 2. Agent 已 dispatch → 已完成
[ ] 3. 越界检查通过
[ ] 4. 代码审查（requesting-code-review）通过
[ ] 5. Git commit 已完成
```

### L2 检查清单

```
[ ] 1. Grilling 追问完成
[ ] 2. Feature Spec 已写 → 已确认
[ ] 3. 执行计划已输出
[ ] 4. BE Agent 已 dispatch → 已完成
[ ] 5. 越界检查通过 → dispatch Ops Agent → HEALTH_OK
[ ]   → 如 Ops 失败：加载 diagnosing-bugs
[ ] 6. FE Agent 已 dispatch → 已完成
[ ] 7. 越界检查通过 → dispatch Ops Agent → HEALTH_OK
[ ] 8. E2E Agent 已 dispatch → P0 全部 PASS
[ ]   → 如 FAIL：加载 diagnosing-bugs
[ ] 9. 代码审查（requesting-code-review）通过
[ ]10. 质量报告已生成（🟡 不阻断）
[ ]11. 安全报告已生成（🟡 不阻断）
[ ]12. Git commit 已完成
```

### L3 检查清单

```
[-1] Working tree 检查 → 无测试残留
[ ] 1. Grilling 追问完成
[ ] 2. Feature Spec + API Contract 已写 → 已确认
[ ] 3. 执行计划已输出
[ ] 4. BE Agent 已 dispatch → 已完成
[ ] 5. 越界检查 → dispatch Ops Agent → HEALTH_OK
[ ]   → 如 Ops 失败：加载 diagnosing-bugs
[ ] 6. BE 测试+审查 Agent → unit-test PASS、API 用例完备、质量审查 0 P0
[ ] 7. FE Agent 已 dispatch → 已完成
[ ] 8. 越界检查 → dispatch Ops Agent → HEALTH_OK + 浏览器 console
[ ] 9. FE 审查 Agent → 质量审查 0 P0、UI 审计无红线
[ ]10. E2E Agent → P0 全部 PASS
[ ]   → 如 FAIL：加载 diagnosing-bugs
[ ]11. QA Agent → 合规检查通过（7 攻击面）
[ ]12. Security Agent → gitleaks 0 泄露、semgrep 0 ERROR、三层扫描 0 P0
[ ]13. 架构审查 Agent → 0 P0 阻断
[ ]14. 代码审查（requesting-code-review）通过
[ ]15. Git commit 已完成
```

---

## Ops 操作（dispatch Ops Agent）

编译、部署、重启、健康检查**不再由 COO 直接执行**，而是 dispatch 给 Ops Agent：

```python
delegate_task(
    goal="编译并部署 {module} 模块",
    context="""
    {模块名和说明}
    先 skill_view('{{OPS_SKILL}}') 获取编译部署规范，严格遵守。
    完成后回报：编译是否成功、服务 PID、健康检查 HTTP 状态码。
    """
)
```

COO 只需等 Agent 回报结果，根据 HTTP 状态码决定继续或回退。

---

## 越界检查（不可跳过）

```bash
# BE Agent → 检查是否碰了前端
git diff --name-only -- {{FE_DIR}}/ | grep -q . && echo "⚠️ BE 越界修改前端" || echo "✅"

# FE Agent → 检查是否碰了后端
git diff --name-only -- {{BE_DIR}}/ | grep -q . && echo "⚠️ FE 越界修改后端" || echo "✅"

# 检查是否碰了配置文件
git diff --name-only -- '*.xml' '*.yml' '*.yaml' .env pom.xml 2>/dev/null | grep -q . && echo "⚠️ 配置被修改" || echo "✅"
```

> ⚠️ `git diff --stat` 无匹配也返回 0，必须用 `--name-only | grep -q`。

---

## 持续运维：log-analyzer（按需触发）

非流水线步骤。以下场景按需加载 `log-analyzer` skill：

| 场景 | 动作 |
|------|------|
| 服务响应慢 | 「分析后端日志 + GC 日志」 |
| 前端报错 | 「分析浏览器 console 错误」 |
| GC 诊断 | 「分析 GC 日志，有没有内存泄漏」 |
| 构建失败 | 「分析构建日志」 |

产出：`docs/logs/{timestamp}-analysis.md`

## 故障诊断：diagnosing-bugs（按需触发）

当 COO 流程中遇到以下场景时，先加载 `diagnosing-bugs` 再继续：

| 触发场景 | 动作 |
|---------|------|
| Ops Agent 回报编译失败 / 启动失败 / HEALTH_NOT_OK | 加载 diagnosing-bugs → 先建反馈回路 → 确定根因后再重试 |
| E2E/QA 报告 FAIL | 加载 diagnosing-bugs 分析失败原因，而非直接重跑 |
| 用户说 "排查/诊断/为什么挂了" | 立即加载 diagnosing-bugs + systematic-debugging |
| 同一个 bug 修复超过 2 次 | STOP → 加载 diagnosing-bugs → 先建回路再动手 |

> 原则：**先建反馈回路，再下假说。** 没有 tight loop 之前，不看代码、不改代码、不重试。

---

## 会话管理：handoff（按需触发）

以下场景加载 `handoff` skill，把当前会话压缩成交接文档：

| 触发场景 | 动作 |
|---------|------|
| 上下文接近上限，但工作未完成 | 加载 handoff → 生成 /tmp/handoff-*.md → 告知用户 |
| 用户说 "交接/换个 session/存一下进度" | 立即加载 handoff |
| L3 流程中需要跨多个 session | dispatch 子 Agent 前先生成 handoff，子 Agent context 引用 handoff 路径 |

> 交接文档不含制品内容（引用路径即可），含 suggested skills、当前 branch、未提交变更、决策记录。

---

## 常见陷阱

### `spring-boot:run` + `-am` 陷阱

`-am` 会把父模块纳入 spring-boot:run，父模块无 main class 导致失败。**启动用项目 `bin/start-*.sh` 脚本。**

### `compile` vs `package`

`start-*.sh` 运行 `java -jar target/*.jar`。修改代码后只用 `compile` 不会更新 JAR——必须 `package`。

### PostgreSQL INSERT ... WHERE NOT EXISTS

`INSERT INTO t SELECT ... FROM src WHERE ... WHERE NOT EXISTS (...)` 有两个 WHERE 会报语法错。必须合并：`... WHERE ... AND NOT EXISTS (...)`。
