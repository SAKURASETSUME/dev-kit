# Understand-Anything + Hermes 集成指南

## 安装

```bash
curl -fsSL https://raw.githubusercontent.com/Egonex-AI/Understand-Anything/main/install.sh | bash -s hermes
```

安装后 skill 在 `~/.hermes/skills/understand-anything/`，repo 在 `~/.understand-anything/repo`，插件根在 `~/.understand-anything-plugin`。

## 运行分析

Understand-Anything 的 7 阶段分析流水线可以通过 Hermes delegate_task 手动编排运行：

1. **Phase 0**: 配置 `.understandignore` 排除无关文件（node_modules/target/.git/.worktrees/等）
2. **Phase 1**: `node scan-project.mjs <dir> <outputPath>` — 扫描文件
3. **Phase 1.5**: `node compute-batches.mjs <projectRoot>` — 分批
4. **Phase 2**: delegate_task 并行分析各批文件，需包含：
   - 中文摘要指令（`--language zh` 或 prompt 中说明）
   - 正确的节点格式：`{id, type, name, filePath, summary, tags, complexity}`
   - 合规的边类型（见下方）
5. **Phase 6**: `python3.11 merge-batch-graphs.py <projectRoot>` — 合并
6. **Phase 7**: 保存 `knowledge-graph.json`，添加 `project`/`version` 元数据

### 注意事项
- `merge-batch-graphs.py` 用 `|` 类型语法，需要 **Python 3.10+**（macOS 自带 3.9，用 `python3.11`）
- scan-result.json 中的文件路径可能缺少目录前缀（如 `tem-service/`），需在读取时补齐
- delegate_task 的子代理需要明确"所有摘要用中文"指令

## Dashboard

```bash
cd ~/.understand-anything-plugin/packages/dashboard && \
  GRAPH_DIR=<项目路径> npx vite --host 127.0.0.1
```

- Token 在启动日志中：`🔑 Dashboard URL: http://127.0.0.1:5173/?token=<32位hex>`
- 所有数据接口需要 `?token=` 参数验权
- Vite HMR 不会自动重载 knowledge-graph.json 变更，需刷新浏览器
- 启动前确保 core 已编译：`pnpm --filter @understand-anything/core build`

## 常见图谱修复

Dashboard schema 拒绝不合规数据时会掉落节点/边。常见修复：

| 问题 | 修复 |
|------|------|
| 边类型 `extends`/`instantiates` | → `inherits` / `depends_on` |
| 复杂度 `low`/`medium`/`high` | → `simple` / `moderate` / `complex` |
| 边缺 `direction` | → `"forward"` |
| 边缺 `weight` | → `0.5` |
| 边引用的节点不存在 | 删除该边 |
| project 元数据缺失 | 添加 `name`, `languages`, `frameworks`, `analyzedAt`, `gitCommitHash` |
| version 字段缺失 | 添加 `"1.0.0"` |

## Token 消耗参考

以统一框架项目（5447 文件，266 Java + 258 Vue/TS + 47 配置）为例：

| 阶段 | 方式 | 估算 token |
|------|------|-----------|
| 扫描 | Node.js 脚本 | 0 |
| 分析 Java（14 批） | delegate_task × 3 并行 | ~400 万 input |
| 分析 Vue/TS（3 批） | delegate_task × 3 并行 | ~300 万 input |
| 分析配置（1 批） | delegate_task | ~50 万 input |
| 总计 | | ~750 万 input |
