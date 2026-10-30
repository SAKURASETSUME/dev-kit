# Trae 规则配置详解

> 来源: [Trae 官方文档 — 规则](https://docs.trae.ai/ide/rules)

## 文件格式

Trae 规则文件必须是 Markdown 格式，**且必须包含 YAML frontmatter**（`---` 包围的头部）：

```markdown
---
alwaysApply: true/false
description: "规则的适用场景描述（智能生效时必填）"
globs: "*.java,src/**/*.ts"（指定文件生效时必填）
---
# 规则标题

规则正文...
```

## 四种生效方式

| 生效方式 | `alwaysApply` | 需填字段 | 触发机制 |
|----------|:---:|------|------|
| **始终生效** | `true` | 无 | 每次对话都注入上下文 |
| **指定文件生效** | `false` | `globs` | 对话涉及匹配文件时注入 |
| **智能生效** | `false` | `description` | AI 根据 description 判断场景相关性后决定是否加载 |
| **手动触发** | `false` | 无 | 需在对话框输入 `#规则文件名` 才加载 |

### 始终生效

```markdown
---
alwaysApply: true
---
# 规则内容
```

**适用:** 项目基础信息（技术栈、端口、架构）、全局行为规范。

### 指定文件生效

```markdown
---
alwaysApply: false
globs: "*.java,*.xml,pom.xml,src/main/java/**"
---
# 规则内容
```

**适用:** 语言/框架专属规则（如 BE Agent 的 Java 规范、FE Agent 的 Vue 规范）。

### 智能生效

```markdown
---
alwaysApply: false
description: "当需要编写产品需求规格(Feature Spec)、定义验收标准、梳理多端差异时使用。"
---
# 规则内容
```

**适用:** 需要 AI 自行判断场景的规则（如 PM/Arch/QA/Ops Agent）。

### 手动触发

```markdown
---
alwaysApply: false
---
# 规则内容
```

对话中使用 `#规则文件名` 引用。如 `#coo` 手动加载 COO Agent。

## 多层嵌套

规则文件可放在 `.trae/rules/` 的子目录中（最多 3 层）：

```
.trae/rules/
├── project.md
├── coo/
│   └── coo.md
└── agents/
    ├── fe.md
    └── be/
        └── be.md         ← 最深可识别的层（第 3 层）
```

## 子目录专属规则

可在任意子目录下创建 `.trae/rules/`，当 AI 读取该目录下的文件时自动加载：

```
my-project/
├── .trae/rules/project.md              # 项目根全局
├── frontend-module/
│   └── .trae/rules/react-rules.md      # 仅当前端文件被读取时生效
└── backend-module/
    └── .trae/rules/api-design.md       # 仅当后端文件被读取时生效
```

## AGENTS.md / CLAUDE.md 兼容

Trae 会自动读取项目根目录的 `AGENTS.md`、`CLAUDE.md` 和 `CLAUDE.local.md`，作为通用行为准则。
