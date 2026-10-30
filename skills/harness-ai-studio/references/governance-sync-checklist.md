# Harness 治理层同步检查清单

> 场景：项目 A 的 Agent 约束（CLAUDE.md、agents/*.md、governance/）比项目 B 新，需要将治理层约束同步到项目 B。
> 技术栈差异（TS vs Java）各自保留，只同步治理层行为约束。

## 操作流程

### 第一步：摸排文件清单

```bash
# 分别列出两边的 Agent 约束文件
find <project-A> -maxdepth 3 \( -path '*/.claude/agents/*' -o -path '*/.claude/memory/*' -o -path '*/docs/governance/*' \) -name '*.md'
find <project-B> -maxdepth 3 \( -path '*/.claude/agents/*' -o -path '*/.claude/memory/*' -o -path '*/docs/governance/*' \) -name '*.md'

# 加上根目录文件
ls <project>/CLAUDE.md <project>/AGENTS.md <project>/.claude/settings.local.json
```

### 第二步：逐文件 diff 并分类

对每个同名文件跑 diff：

```bash
diff <project-A>/CLAUDE.md <project-B>/CLAUDE.md | head -100
```

将差异分为四类：

| 类别 | 说明 | 处理方式 |
|------|------|---------|
| **治理层** | COO边界、会话管理、分级判定、红线、检查清单、Security-Agent调度、防越界 | → 同步过去 |
| **技术栈** | TS/Next.js vs Java/Spring Boot、框架路径、构建命令 | → 各自保留 |
| **Skill调度** | 前端/后端/PM Skill 调度表、飞轮规则 | → 各自保留（不同栈有不同 skill） |
| **已一致** | 内容相同 | → 不动 |

### 第三步：向用户展示决策表

用表格列出每个文件的差异类型和行数变化，让用户选策略：

```
A. 全部同步 — 治理层 + 技术栈 + Skill 全部照搬
B. 只同步治理层 — COO边界/会话管理/分级判定/红线/检查清单/Security-Agent
C. 激进合并 — 以新版为基准，只保留旧版技术栈特有部分
```

### 第四步：备份后执行

```bash
# 逐个备份
cp <file> "<file>.bak.$(date +%Y%m%d_%H%M%S)"
```

### 第五步：逐文件合并

**CLAUDE.md 合并顺序**（核心文件）：

治理层模块插入位置建议（从上到下）：
1. 角色定义 + 工作模式（保留）
2. → 插入：**COO 角色边界**
3. → 插入：**会话管理**
4. 模型策略/Token Efficiency（保留）
5. → 插入：**分级判定 V7.0**
6. 任务粒度规则（保留）
7. → 插入：**Agent 调度安全规则（三层防越界）**
8. → 插入：**V7.0 红线**
9. Git Worktree（保留）
10. 模式 A：老板模式
    - 替换检查清单为 19 步版本（含门禁引用 + Security-Agent 节点）
11. Skill 调度规则（保留，技术栈不同）
12. 模式 B（保留）
13. → 插入：**Security-Agent 调度规则**
14. 通用规则 + 原型 + 执行计划 + 交互原则（保留）

**其他文件**：
- `AGENTS.md`：通常一致，不动
- `agents/security.md`：如缺失则从新版复制
- `docs/governance/constitution.md`：从新版复制，**改写技术栈和项目信息**
- `docs/governance/red-lines.md`：直接复制（内容通用）
- `docs/governance/gates/gate-*.md`：复制门禁文件（如缺失）
- `settings.local.json`：合并，**保留技术栈特有权限**，追加 gitleaks/semgrep/codegraph/playwright MCP

### 第六步：验证

```bash
echo "--- 文件清单 ---"
find <project-B> -maxdepth 3 \( -path '*/.claude/agents/*' -o -path '*/docs/governance/*' \) -type f | sort
echo "--- 备份文件 ---"
ls <project-B>/*.bak.* <project-B>/.claude/**/*.bak.*
```

## 治理层模块清单（应同步的全部内容）

| # | 模块 | 来源 | 行数约 |
|---|------|------|--------|
| 1 | COO 角色边界（不写代码） | CLAUDE.md | ~15 |
| 2 | 会话管理（/clear 阶段隔离） | CLAUDE.md | ~15 |
| 3 | 分级判定 V7.0（L1/L2/L3） | CLAUDE.md | ~12 |
| 4 | Agent 调度安全规则（三层防越界） | CLAUDE.md | ~40 |
| 5 | V7.0 红线（5条+反模式+接管） | CLAUDE.md | ~15 |
| 6 | 19步检查清单（替换旧版） | CLAUDE.md | ~25 |
| 7 | Security-Agent 调度规则 | CLAUDE.md | ~15 |
| 8 | security.md（独立安全审计员） | agents/security.md | ~110 |
| 9 | constitution.md（项目宪法） | docs/governance/ | ~125 |
| 10 | red-lines.md（红线详细版） | docs/governance/ | ~50 |
| 11 | gate-{1,2,3,4}-*.md（门禁清单） | docs/governance/gates/ | ~30/个 |
| 12 | gitleaks/semgrep/codegraph/playwright MCP 权限 | settings.local.json | ~4行 |

## 注意事项

- **先备份再改**是铁律，每个文件改前必须 `cp file file.bak.时间戳`
- **技术栈部分绝不覆盖**——旧项目的 `be.md`（Java栈）不能用新项目的（TS栈）覆盖
- **constitution.md 要重写技术栈**，不能直接复制粘贴
- **settings.local.json 要合并**，两边权限都保留
- 同步完成后提醒用户：门禁文件（gate-*.md）如果缺失需要从模板补
