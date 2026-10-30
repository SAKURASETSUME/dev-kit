# Understand Anything 集成指南

## 概述

[Understand Anything](https://github.com/Egonex-AI/Understand-Anything) 是一个 LLM + 静态分析驱动的代码知识图谱工具。与 CodeGraph（纯 tree-sitter 解析）互补：CodeGraph 适合开发时快速查结构，Understand Anything 适合全局理解 + 交互式可视化。

## 安装

### Claude Code
```bash
claude plugin marketplace add Egonex-AI/Understand-Anything
claude plugin install understand-anything
```

### Hermes
```bash
curl -fsSL https://raw.githubusercontent.com/Egonex-AI/Understand-Anything/main/install.sh | bash -s hermes
```

安装后 skills 会 symlink 到 `~/.hermes/skills/understand-anything/`。

## 分析流程（Hermes 编排）

### 1. 配置排除项
```bash
PLUGIN_ROOT="$HOME/.understand-anything-plugin"
SKILL_DIR="$HOME/.hermes/skills/understand-anything/understand"
PROJECT_ROOT="/path/to/project"

# 生成 .understandignore
PLUGIN_ROOT="$PLUGIN_ROOT" node "$SKILL_DIR/generate-ignore.mjs" "$PROJECT_ROOT"
# 编辑取消需要的排除项注释
```

### 2. 扫描 + 分批
```bash
node "$SKILL_DIR/scan-project.mjs" "$PROJECT_ROOT" "$PROJECT_ROOT/.understand-anything/intermediate/scan-result.json"
node "$SKILL_DIR/compute-batches.mjs" "$PROJECT_ROOT"
```

### 3. 并行分析（delegate_task）
使用 Hermes `delegate_task` 3 个并行，每个分析 2-3 个批次：
- 读取 `batches.json` 中的 `files` 数组（注意不是 `batchFiles`）
- 对每个 Java 文件生成 GraphNode 和 GraphEdge
- 写入 `batch-{index}.json`

### 4. 合并 + 验证
```bash
python3.11 "$SKILL_DIR/merge-batch-graphs.py" "$PROJECT_ROOT"
# 输出: assembled-graph.json → 复制为 knowledge-graph.json
```

### 5. 启动 Dashboard
```bash
DASHBOARD_DIR="$HOME/.understand-anything-plugin/packages/dashboard"
cd "$DASHBOARD_DIR" && GRAPH_DIR="$PROJECT_ROOT" npx vite --host 127.0.0.1
```

Token 从 stdout 获取（`🔑  Dashboard URL:` 行），URL 格式：`http://127.0.0.1:5173/?token=<token>`

## 与 CodeGraph 对比

| | CodeGraph | Understand Anything |
|---|---|---|
| 速度 | 亚毫秒 | 分钟级 |
| Token 消耗 | 零 | 大（每批 ~100 万 input） |
| 节点粒度 | 符号级（7.4 万） | 文件/类/方法级（546） |
| 可视化 | 无 | 交互式力导向图 |
| 中文摘要 | 无 | 有 |
| 适用场景 | 开发时查结构 | 全局理解+展示 |

## 注意事项

- 合并脚本需要 Python 3.11+（`dict[str, Any] | None` 语法）
- Dashboard 依赖 pnpm + Node ≥ 22
- `batches.json` 中字段是 `files` 不是 `batchFiles`
- token 重启会变，固定用 `UNDERSTAND_ACCESS_TOKEN` 环境变量

### 常见问题

**1. Dashboard 报 "Invalid knowledge graph: Missing or invalid project metadata"**
根因：合并后的 `assembled-graph.json` 缺少 `project.analyzedAt`、`project.gitCommitHash` 和顶层 `version` 字段。修复：
```python
graph["project"]["analyzedAt"] = datetime.utcnow().isoformat() + "Z"
graph["project"]["gitCommitHash"] = "<commit hash>"
graph["version"] = "1.0.0"
```
修复后**必须重启 Dashboard**（Vite HMR 不监听 `.understand-anything/`）。

**2. Dashboard 修改 graph 后仍然显示旧数据**
Vite dev server 仅监听 `src/` 和 `packages/` 目录，不监听项目根目录下的 `.understand-anything/`。每次修改 knowledge-graph.json 后必须 `pkill -f "vite.*5173"` 再重启。
