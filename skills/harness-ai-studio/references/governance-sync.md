# Harness 治理层同步（新版项目 → 旧版项目）

> 适用场景：有一个已落地 V7.0 治理层的参考项目（如 admin-base），需要将治理层同步到另一个 Harness 项目（如 统一框架项目工程）。

## 同步原则

1. **只同步治理层，不动技术栈** — 两个项目的技术栈不同（TS vs Java），agent 文件中的技术栈部分各自保留
2. **先备份，再动手** — 改任何配置文件前 cp 备份
3. **逐文件对比，明确差异** — 用 `diff` + `wc -l` 先看差异，再决定同步哪些

## 文件清单

需要对比的文件：

| 文件 | 说明 |
|------|------|
| `CLAUDE.md` | COO 编排规则（治理模块插入点最多） |
| `AGENTS.md` | 行为准则（通常一致） |
| `.claude/agents/*.md` | 各 Agent 规则（技术栈部分各自保留） |
| `.claude/agents/security.md` | Security-Agent（仅新版有，需新增） |
| `.claude/settings.local.json` | 权限白名单（追加安全扫描+MCP 权限） |
| `docs/governance/` | 治理层文件（red-lines, constitution, gates） |

## 治理模块清单（从新版 CLAUDE.md 注入到旧版）

这些模块是治理层的核心，旧版 CLAUDE.md 通常缺失：

| 模块 | 行数 | 作用 |
|------|------|------|
| COO 角色边界 | ~15 | COO 不写代码的铁律 |
| 会话管理 | ~15 | /clear 阶段隔离，防上下文腐化 |
| 分级判定 V7.0 | ~12 | L1/L2/L3 + Security-Agent 调度 |
| Agent 调度安全规则 | ~40 | 三层防越界 |
| V7.0 红线 | ~15 | 5 条红线 + 反模式速查 + 7 种强制接管 |
| 19 步检查清单 | ~25 | 替换旧版 8 步清单 |
| Security-Agent 调度 | ~15 | 四道门禁调度命令 + 结论处理 |

## 需要保留的旧版特有内容（不删）

旧版 CLAUDE.md 中这些是技术栈或项目特有的，同步时保留：

- Token Efficiency 策略（如果旧版有）
- Git Worktree 隔离开发
- Skill 调度表（前端/后端/PM/飞轮）
- 原型设计规则
- 执行计划模板
- 与老板的交互原则

## 同步步骤

```
1. 备份旧版文件
   cp CLAUDE.md CLAUDE.md.bak.$(date +%Y%m%d_%H%M%S)
   cp .claude/agents/qa.md .claude/agents/qa.md.bak.$(date +%Y%m%d_%H%M%S)
   cp .claude/settings.local.json .claude/settings.local.json.bak.$(date +%Y%m%d_%H%M%S)

2. 对比差异
   for f in arch be fe ops pm qa; do
     diff admin-base/.claude/agents/$f.md 统一框架/.claude/agents/$f.md | head -20
   done

3. 合并 CLAUDE.md
   - 保留旧版技术栈相关内容（Skill 调度表、Worktree 等）
   - 注入治理模块（COO边界、会话管理、分级判定、红线、检查清单、Security-Agent）
   - 替换检查清单（8步→19步）

4. 新增文件
   - .claude/agents/security.md（从新版复制）
   - docs/governance/constitution.md（从新版复制，改项目信息为旧版技术栈）
   - docs/governance/red-lines.md（直接复制，内容通用）
   - docs/governance/gates/gate-{1,2,3,4}-*.md（从 skill 模板复制）

5. 更新 settings.local.json
   - 追加：gitleaks, semgrep, codegraph MCP, playwright MCP, WebFetch(domain:*)
   - 保留：旧版的 Java/Maven/Docker/项目特定路径

6. 验证
   find docs/governance -type f | sort
   ls .claude/agents/
```

## 门禁文件位置

门禁文件不在项目目录中，在 skill 模板里：

```
~/.hermes/skills/software-development/harness-sdd-init/assets/shared/governance/gates/
├── gate-1-spec.md
├── gate-2-execution.md
├── gate-3-merge.md
└── gate-4-release.md
```

复制到目标项目：
```bash
cp ~/.hermes/skills/software-development/harness-sdd-init/assets/shared/governance/gates/*.md \
   <目标项目>/docs/governance/gates/
```

## Constitution.md 适配

从新版项目复制后需要改为旧版的技术栈：
- 系统边界：改为旧版项目
- 技术栈：改为 Java/Spring Boot/MyBatis-Plus/Vue 等
- 核心模块边界：改为旧版的模块结构
- 关键接口/数据模型：改为旧版的实际内容
- 复用资产入口：改为旧版的组件/工具路径
- Owner 和版本：更新日期
