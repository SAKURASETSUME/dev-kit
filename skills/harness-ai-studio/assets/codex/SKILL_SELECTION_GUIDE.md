# Codex Skills、Plugins 与 MCP 选择指南

Harness AI Studio v3.7 为 Codex 生成三类扩展，各自职责不同：

| 类型 | 项目位置 | 用途 |
|---|---|---|
| 项目 Skills | `.agents/skills/` | 可复用的工程工作流与检查清单 |
| 自定义 Agents | `.codex/agents/` | PM、架构、开发、Ops、QA、安全角色隔离 |
| 项目配置 | `.codex/config.toml` | 多 Agent 设置；可信项目也可配置 MCP |

## 默认生成

- 4 个核心 Skills：架构、后端、前端、QA。
- 6 个自定义 Agents：PM、架构、后端、前端、Ops、QA。
- 启用治理层时额外生成安全 Skill 和安全 Agent。

不要再把项目 Skills 放到 `.codex/skills/`。Codex 会从当前目录到仓库根逐级扫描
`.agents/skills/`，适合将这些文件提交到仓库供团队共享。

## 数量与发现预算

不要使用固定的“10 个 Skill 硬上限”。Codex 会先加载 Skill 的名称、描述和路径，
必要时缩短描述或省略部分 Skill。更可靠的做法是：

1. 保持描述短、清晰、可区分，并把关键触发词放在开头。
2. 避免安装同名 Skill；同名项不会合并，可能同时出现在选择器中。
3. 只保留项目真正需要的工作流，把详细资料放入 `references/`。
4. 若 Codex 显示 Skill 列表被截断，精简低价值或重复 Skill。

## Plugins

- ChatGPT 桌面版：打开 Plugins 页面浏览和安装。
- Codex CLI：启动交互会话后输入 `/plugins`。
- 安装后开启新任务或新会话，让插件中的 Skills 与工具生效。

不要假设存在 `codex plugin install <name>` 这一固定命令。

## MCP

项目附带 `.codex/mcp.example.toml`，但不会自动启用其中的可执行命令。确认项目可信且
本机已安装对应命令后，将需要的 `[mcp_servers.*]` 条目合并进 `.codex/config.toml`。

验证方式：

```text
/mcp
```

或：

```bash
codex mcp list
```

## 推荐原则

- 有 UI 工作时优先选择已有的设计或浏览器插件，避免重复安装同名前端 Skill。
- 有结构化代码导航需求时启用 CodeGraph MCP。
- 需要浏览器交互验证时启用 Playwright 或已有的计算机使用插件。
- 安全审查必须与实现者分离；治理项目使用 `harness_security`。
