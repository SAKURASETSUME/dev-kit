# REASONIX.md — Reasonix 平台适配层

> 由 harness-ai-studio（PLATFORM=reasonix）初始化生成。
> 本文件与 `CLAUDE.md` **并行加载**：`CLAUDE.md` 承载 Harness+SDD v3.2 完整编排规则（COO 角色、三层防越界、Skill 调度矩阵、V7.0 治理、飞轮），本文件只做 **Reasonix 平台语法映射**。两者冲突时**以本文件为准**。

## 平台映射表（核心）

| CLAUDE.md 中的 Claude Code 语法 | Reasonix 等价物 |
|----------------------------------|-----------------|
| `@arch` / `@be` / `@fe` / `@qa` / `@ops` / `@pm` / `@security` 子代理调用 | `task(profile="arch-agent")` 等（子代理规则在 `.reasonix/skills/*-agent/SKILL.md`）；多代理并行用 `fleet` |
| `/clear` 会话阶段隔离 | 新建会话；一个会话 = 一个阶段（Spec / 设计 / 调度 / 验收） |
| `/opsx:propose` → 确认 → `/opsx:apply` → 验收 → `/opsx:archive` | OpenSpec 文件驱动流程：propose = 创建 `openspec/changes/<name>/` 提案文件（模板见 `openspec/instructions`）；apply = 按提案实现；archive = `openspec archive <name>`；全程用 `openspec validate <name>` 校验 |
| `claude mcp add <name>` | 编辑项目 `.mcp.json`（Reasonix 自动合并项目级 `.mcp.json`） |
| `claude plugin install <name>` | `install_source`（URL / GitHub）或 `npx skills add <repo>`（装到 `.claude/skills/`） |
| `.claude/agents/*.md` | `.reasonix/skills/*/SKILL.md`（subagent skills，由 convert_agents.py 转换） |
| `.claude/memory/` | Reasonix `remember` 工具（持久记忆） |
| `.claude/settings.local.json` 权限 | Reasonix 权限配置 / hooks（`settings.json`） |
| `.trae/rules/` | 不适用（Reasonix 单平台） |

## COO 调度约定（Reasonix）

- **子代理派发**：COO 使用 `task(profile="<role>-agent", prompt="...")` 派发任务，各角色规则见 `.reasonix/skills/*-agent/SKILL.md`。只读调查用 `parallel_tasks`，大批量并行用 `fleet`。
- **门禁审计**：`task(profile="security-agent", prompt="执行门禁{N}审计，参考 docs/governance/gates/gate-{N}-*.md")`。Security-Agent 拥有一票否决权，COO 不可绕行。
- **Ops 介入**：编译 / 重启 / 查日志 → `task(profile="ops-agent", ...)`。ops-agent 直接执行命令（Bash）承担；如需 Hermes 记忆增强，可手动向 `.mcp.json` 添加 hermes-ops 条目（脚本 `assets/ops/hermes_ops_mcp.py`）。
- **Skill 调度矩阵**：CLAUDE.md 中 Skill 矩阵列出的技能（`ui-ux-pro-max`、`spring-boot-patterns`、`workflow-*` 等）安装到 `.claude/skills/` 或 `.reasonix/skills/` 后，通过 `run_skill({name, arguments})` 调用，行为与 Claude Code 相同。
- **COO 角色边界**：COO 不写代码的铁律不变；Reasonix 下同样只做调度与只读查询（文档/配置更新除外）。

## 会话与上下文管理

- 上下文接近上限或跨会话 → 先写 `/tmp/handoff-*.md` 再继续（与 CLAUDE.md 一致）。
- 一个会话一个阶段，切换话题主动提醒分拆会话。

## 初始化时已配置的基础设施

| 组件 | 位置 | 说明 |
|------|------|------|
| 子代理规则 | `.reasonix/skills/*-agent/SKILL.md` | 7 个角色（arch/be/fe/ops/pm/qa/security），由 `assets/reasonix/convert_agents.py` 转换 |
| MCP 服务器 | `.mcp.json` | codegraph（`codegraph serve --mcp`）、playwright（可选，可用 cdp-test skill 替代）；hermes-ops 按需手动添加 |
| Spec 体系 | `openspec/` + `docs/specs/` | OpenSpec SDD 工作流 |
| 治理层（可选） | `docs/governance/` | 四道门禁 + 红线 + 宪法 |
| 代码图谱 | `.codegraph/` | `codegraph init -i` 初始化 |
