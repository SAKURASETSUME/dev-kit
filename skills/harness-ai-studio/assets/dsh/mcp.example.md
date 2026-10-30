# DSH 平台 MCP 配置示例（PLATFORM=dsh）— codegraph + playwright

DeepSeek Harness 的 MCP 服务器是**部署级配置**（不读项目文件，与 Codex 的全局配置类似），
初始化时不会自动修改你的 DSH 配置。启用方式二选一：

## 方式一：临时启用（当前进程）

```bash
dsh web --patch "$PWD/.dsh/mcp.example.cordis.yml"
```

## 方式二：持久启用（推荐）

将 `mcp.example.cordis.yml` 中的两个 `insert` patch 条目合并到 DSH 用户 patch 层
（**不要覆盖已有文件**，其中可能已包含无关的用户 patch）：

- 仅对当前 profile 生效：`~/.dsh/profiles/<profile-name>/cordis.patch.yml`
- 对本机所有 profile 生效：`~/.dsh/cordis.patch.yml`

```yaml
# 追加到 cordis.patch.yml（保留已有条目）
- insert:
    - id: mcp-codegraph
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: codegraph
        transport: stdio
        command: codegraph
        args: [serve, --mcp]
        cwd: !!js process.cwd()
    - id: mcp-playwright
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: playwright
        transport: stdio
        command: npx
        args: ['-y', '@playwright/mcp@latest']
        cwd: !!js process.cwd()
```

> 前置：`codegraph` CLI 已安装（`brew install codegraph` 或 `cargo install codegraph`）。`npx -y` 保证首次运行无 TTY 交互（stdio spawn 环境会挂起等待确认）。

## 验证

1. 重启 DSH（`dsh web`）
2. 新会话中确认工具可用：会话 skill 目录/工具列表中应出现 `mcp__codegraph__*` 与 `mcp__playwright__*`
3. 或直接问 Agent："列出你可用的 MCP 工具"
