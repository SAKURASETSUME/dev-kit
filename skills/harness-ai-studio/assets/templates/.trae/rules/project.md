---
alwaysApply: true
---
# 项目全局规则

## 技术栈

> ⚠️ **以下为占位内容，初始化时需根据实际项目填充**

- 后端：{{BACKEND_TECH}}
- ORM：{{ORM_TECH}}
- 注册中心/配置中心：{{REGISTRY_TECH}}
- 数据库：{{DATABASE_TECH}}
- 缓存：{{CACHE_TECH}}
- 接口文档：{{API_DOC_TECH}}
- 构建工具：{{BUILD_TOOL}}
- 前端：{{FRONTEND_TECH}}
- 部署：{{DEPLOY_TECH}}

## 项目架构

### {{ARCH_LAYERS_DESCRIPTION}}

### 启动顺序（必须严格遵守）
{{STARTUP_ORDER}}

### 端口约定
{{PORT_CONVENTION}}

### 数据库
- 类型：{{DB_TYPE}}
- 连接：{{DB_HOST_PORT}}
- 业务库：{{DB_NAME}}，Schema：{{DB_SCHEMA}}
{{DB_EXTRA}}

## 编码纪律

- 所有代码必须有中文注释说明关键逻辑
- 接口遵循 RESTful 规范，统一响应格式：`{ code, message, data }`
- 前端 API 调用统一走封装层
- 数据库字段命名 snake_case，Java 用 camelCase
- 任何新增接口必须同步更新 API 契约文档
- 禁止硬编码配置，统一走配置中心

## 安全底线

- 认证：{{AUTH_MECHANISM}}
- 权限：菜单权限 + 操作权限 + 数据权限
- SQL 注入防护：参数绑定，禁止字符串拼接
- 敏感配置走配置中心，不提交到代码仓库
- 接口必须配置鉴权，不允许存在未鉴权的敏感接口

## Git 规范

- 分支：main（生产）、dev（开发）、feature/*（功能）、hotfix/*（紧急修复）
- 提交信息格式：`type(scope): description`，type 包括 feat/fix/docs/refactor/test/chore
- 每个 feature 分支完成后必须经过测试才能合并到 dev

## 项目结构

```
project-root/
├── .trae/rules/                    # Agent 规则（Trae）
├── .claude/agents/                  # 子代理规则（Claude Code）
├── CLAUDE.md                        # Claude Code 主控入口
├── AGENTS.md                        # 行为准则
├── openspec/                        # ← OpenSpec 管理的 Spec 体系（唯一真相源）
│   ├── specs/                       # 主 Spec
│   │   ├── project/spec.md          # 项目总规格
│   │   └── ...
│   ├── changes/                     # 变更提案（/opsx:propose 创建）
│   └── config.yaml                  # OpenSpec 配置
├── docs/                            # 项目文档
│   ├── prototypes/                  # HTML 原型（客户项目必须）
│   │   └── {feature}/               # 按功能分目录
│   │       ├── index.html
│   │       ├── css/
│   │       └── js/
│   ├── specs/                       # 初始 Spec 文档
│   │   ├── project-spec.md
│   │   ├── feature-specs/
│   │   └── api-contracts/
│   ├── decisions/                   # 架构决策记录（ADR）
│   └── test-reports/                # 测试报告
├── {{SRC_DIRS}}
├── {{DEPLOY_DIRS}}
└── README.md
```

## SDD 纪律（Spec-Driven Development）

### 核心原则
- **Spec 是唯一真相源**：代码与 Spec 矛盾时，以 Spec 为准
- **Spec 先行**：任何功能开发前，必须先有对应的 Feature Spec 和 API Contract
- **Spec 对齐**：Agent 的输出必须与 Spec 字段级别对齐，不允许自行偏离
- **Spec 变更优先**：发现 Spec 有遗漏或错误，先更新 Spec 再改代码
- **Spec 可追溯**：每次 Spec 变更记录原因和影响范围

### 前馈控制（Feedforward）——预防跑偏
1. Rules 层：本文件定义的约束，任何 Agent 任何时候不可违反
2. Spec 层：OpenSpec 管理的 Feature Spec + API Contract 定义任务级约束
3. Prompt 层：调用 Agent 时必须指向具体 Spec 文件路径（openspec/specs/ 或 openspec/changes/）

### 反馈控制（Feedback）——发现跑偏后纠正
1. 自动验证：编译 + Lint + 类型检查（Agent 每次改代码后自检）
2. 测试验证：单元测试 + 接口测试（QA-Agent 执行）
3. Spec 合规检查：API 实现与契约一致性、验收标准覆盖度
4. 人工审查：关键节点你确认，最终交付你验收

### Agentic Flywheel（Agent 飞轮）
- Agent 跑偏了 → 加强前馈（更新 Rules 或 Spec）
- Spec 有遗漏 → 补充 Spec
- 测试没覆盖 → 加测试用例
- 重复犯错 → 写进 Rules 永久约束
- 每轮迭代后回顾，持续改进 Harness

### Spec 治理流程

> Spec 由 OpenSpec 管理，使用 /opsx:propose、/opsx:apply、/opsx:archive 命令。

#### 老板模式
```
新建功能：
  1. /opsx:propose "功能描述" → OpenSpec 创建变更提案
  2. PM-Agent 完善 proposal.md 和 specs/
  3. Arch-Agent 完善 design.md
  4. 你确认 Spec 草稿
  5. HTML 原型设计（客户项目必须）：FE-Agent 生成 docs/prototypes/{feature}/*.html
  6. 客户确认原型
  7. PM-Agent 更新 Feature Spec 增加「原型参考」章节
  8. 你确认正式 Spec
  9. /opsx:apply → COO-Agent 按 openspec/changes/{name}/ 调度编码
  10. QA-Agent 按 Spec 验证
  11. 你验收
  12. /opsx:archive → 归档变更

修改功能：
  1. /opsx:propose "变更描述" → OpenSpec 创建变更提案（Delta Spec）
  2. 你确认变更
  3. COO-Agent 按 openspec/changes/{name}/ 调度开发
  4. QA-Agent 按 Spec 回归测试
  5. 你验收
  6. /opsx:archive

废弃功能：
  1. 标记 openspec/specs/{domain}/spec.md 状态为"已废弃"
  2. 说明废弃原因和替代方案
  3. 不删除 Spec 文件（保留历史）
```

#### 产品经理 + 技术经理模式
```
新建功能：
  1. 你编写核心需求，/opsx:propose 创建变更提案
  2. PM-Agent 辅助完善 proposal.md 和 specs/
  3. 你主导架构方向，Arch-Agent 辅助完善 design.md
  4. 你审核 Spec 草稿
  5. HTML 原型设计（客户项目必须）：FE-Agent 生成，你提供设计方向
  6. 客户确认原型
  7. 你审核正式 Spec
  8. /opsx:apply → COO-Agent 按 openspec/changes/{name}/ 调度编码
  9. QA-Agent 按 Spec 验证
  10. 你审核关键代码
  11. 你验收
  12. /opsx:archive
```

## 工作模式

当前工作模式：**老板模式**

### 模式切换
在 Trae 中对 COO-Agent 说：
- "切换到老板模式" → 启用模式 A
- "切换到产品经理+技术经理模式" → 启用模式 B

### 两种模式对比

| 维度 | 老板模式 | 产品经理+技术经理模式 |
|------|---------|---------------------|
| 你的角色 | 只提需求、拍板、验收 | 深度参与需求和架构 |
| PM-Agent | 独立编写 Spec | 辅助你完善 Spec |
| Arch-Agent | 独立输出技术方案 | 辅助你细化方案 |
| COO-Agent | 全权调度 | 按你的计划调度 |
| 人工卡点 | 3个（草稿确认+原型确认+验收） | 5个（Spec编写+架构审核+原型确认+代码审查+验收） |
| 适用场景 | 需求明确、快速出活 | 需求复杂、质量要求高 |
