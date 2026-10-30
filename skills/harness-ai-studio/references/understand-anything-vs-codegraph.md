# Understand Anything vs CodeGraph

## 概述

Understand Anything (`Egonex-AI/Understand-Anything`, 64K+ stars) 是一个开源代码分析工具，用 LLM 多 Agent 流水线分析代码 → 生成知识图谱 JSON → 浏览器交互式可视化 Dashboard。

CodeGraph 是纯 tree-sitter 静态解析的代码知识图谱，提供亚毫秒级结构化查询。

## 核心差异

| 维度 | CodeGraph | Understand Anything |
|------|-----------|-------------------|
| 分析方式 | 纯 tree-sitter 静态解析 | tree-sitter + LLM Agent 多轮分析 |
| 产出 | SQLite 数据库 + MCP 工具 | JSON 知识图谱 + Web Dashboard |
| 可视化 | 无（纯 CLI/MCP） | 交互式仪表盘（React Flow） |
| 速度 | 亚毫秒级查询 | 分钟级初始分析 |
| Token 消耗 | 零 | 很大（每文件/函数/类都调 LLM） |
| 问答/对话 | 不支持 | `/understand-chat` 自然语言提问 |
| 语义搜索 | 只能搜符号名 | 模糊 + 语义搜索 |
| Diff 影响分析 | 无 | `/understand-diff` |
| 架构导览 | 无 | 自动生成依赖序导览 |
| 分层可视化 | 无 | API/Service/Data/UI 自动分层着色 |
| 增量更新 | 手动 re-index | 默认增量（只重分析变更文件） |
| 确定性 | 100% 确定 | LLM 可能漏/错 |
| 安装 | `brew install codegraph` / `cargo install` | 多平台一键安装脚本 |

## 定位

- **CodeGraph**: 开发时快速查代码结构 — "这个函数被谁调用了？"、"改这个类会影响哪些文件？"
- **Understand Anything**: 深度理解 + 可视化 + 沟通 — 新人接手项目、给客户展示架构、"认证流程怎么走的？"

两者互补，不是替代关系。

## 多平台安装

Understand Anything 支持 14+ 平台（Claude Code、Codex、Cursor、Copilot、Gemini CLI、OpenCode、**Hermes**、Trae 等）。

### Claude Code（原生插件）

```bash
claude plugin marketplace add Egonex-AI/Understand-Anything
claude plugin install understand-anything
```

装后在 Claude Code 里用 `/understand`、`/understand-chat`、`/understand-dashboard` 等命令。

### Hermes（通过安装脚本）

```bash
curl -fsSL https://raw.githubusercontent.com/Egonex-AI/Understand-Anything/main/install.sh | bash -s hermes
```

脚本会 clone 仓库到 `~/.understand-anything/repo`，把 skills 软链接到 `~/.hermes/skills/understand-anything/`。

### 其他平台

```bash
# 通用模式
curl -fsSL https://raw.githubusercontent.com/Egonex-AI/Understand-Anything/main/install.sh | bash -s <platform>

# 支持的 platform 值: gemini, codex, opencode, pi, openclaw, antigravity, vibe, vscode, hermes, cline, kimi, trae, nanobot, kiro
```

## 运行限制

1. `/understand` 是 Claude Code 交互式 Agent 流水线，需要在交互式终端里跑
2. 非交互模式（`-p`）遇到确认提示会退出
3. PTY 代理模式延迟叠加
4. 建议用户直接开 Claude Code 终端跑，Hermes 做结果整理
5. 首次分析消耗大（5447 文件项目需大量 token），后续增量模式只需分析变更文件
6. 可用 `--language zh` 生成中文内容

## 版本

当前版本：v2.8.1（2026-06），601 commits

## 相关命令

```
/understand                 # 全量/增量分析代码库
/understand --language zh   # 中文输出
/understand-chat <问题>      # 问答
/understand-dashboard       # 打开可视化仪表盘
/understand-diff            # 变更影响分析
/understand-domain          # 业务领域提取
/understand-explain <文件>   # 深度解析
/understand-onboard         # 生成新人引导文档
/understand-knowledge <路径> # 分析 LLM Wiki 知识库
```
