# 项目文档索引

## 目录结构

```
docs/
├── specs/
│   ├── project-spec.md              # 项目总规格
│   ├── feature-specs/
│   │   └── _template.md             # Feature Spec 模板
│   └── api-contracts/
│       └── _template.md             # API Contract 模板
├── prototypes/                      # HTML 原型（客户项目必须）
│   └── {feature}/
│       ├── index.html
│       ├── css/
│       └── js/
├── decisions/                       # 架构决策记录（ADR）
└── test-reports/                    # 测试报告
```

## Spec 文件说明

| 文件 | 说明 |
|------|------|
| `specs/project-spec.md` | 项目总规格，定义技术栈、架构约束、全局规则 |
| `specs/feature-specs/` | 各功能模块的详细规格 |
| `specs/api-contracts/` | API 接口契约 |

## 原型文件说明

HTML 原型在 `prototypes/` 下按功能分目录存放。每个功能一个子目录，包含完整的 HTML/CSS/JS 文件。所有资源本地化，禁止外部 CDN。

## 待补充

- 项目总规格（project-spec.md）
- 功能规格（feature-specs/）
- API 契约（api-contracts/）
