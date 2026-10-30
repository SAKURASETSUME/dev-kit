# CLAUDE.md 模板演进路径

## 版本演进

```
v2.3 (89-130 行)           v2.6 (397-417 行)
Harness 模板骨架    →     admin-base + 统一框架实战检验
```

## 三个参考源

| 文件 | 行数 | 技术栈 | 独有内容 |
|------|:----:|--------|---------|
| Harness 模板 `assets/templates/CLAUDE.md` | 417 | Java/Spring Boot | 后端 11 场景 Skill 表 + 前后端协作 4 场景 |
| Harness 模板 `assets/templates-ts/CLAUDE.md` | 425 | TypeScript/Next.js | design-taste-frontend + 后端 7 场景 (tRPC/Prisma) |
| admin-base `CLAUDE.md` | 453 | TypeScript/Next.js | 与 TS 模板同步，额外含 model strategy (Opus) |
| 统一框架 `CLAUDE.md` | 468 | Java/Spring Boot | 最完整版，额外含 Ops 端口/服务名细节 |

## 同步策略

1. **模板是蓝本** — 新项目初始化用 `harness-ai-studio` skill
2. **项目实战演进** — admin-base 和统一框架是"活的模板"
3. **双向同步** — 项目中发现的好规则 → 回写模板；模板新增功能 → 同步到项目
4. **差异原则** — 项目特定的端口/服务名/模型选择保留在项目，通用规则回写模板

## 各版本新增内容追踪

### v2.3 → admin-base (273 行)
- 分级判定 L1/L2/L3
- 任务粒度规则
- 三层防越界
- V7.0 红线 + 反模式速查
- 会话管理 /clear 隔离
- Git Worktree 隔离

### admin-base → 统一框架 (468 行) 
- 前端 Skill 调度表 (6→7 场景)
- 后端 Skill 调度表 (0→11 场景)
- PM Skill 调度表 (0→9 阶段)
- Ops Skill 调度表 (2→8 场景)
- 前后端协作表 (4 场景)
- Agent 调度 Skill 强制检查点
- 飞轮自动化
- 原型设计规则 + 执行计划模板
- Ops 三步强制介入 (8/8b/8c)

### 统一框架 → admin-base 补全 (425 行)
- 从统一框架反向移植：Skill 矩阵、飞轮、Ops 表
- TS 特化：去掉 Java Skill 表，补 tRPC/Prisma 后端表
- 保持 admin-base 独有：Opus 模型策略、TS Prompt 模板

## 占位符系统

两套模板共用占位符：
- `{{TOKEN_EFFICIENCY_BLOCK}}` — Token Efficiency 策略块
- `{{V7.0_GOVERNANCE_BLOCK}}` — V7.0 治理层 Security-Agent 调度块

初始化时根据用户选择替换。
