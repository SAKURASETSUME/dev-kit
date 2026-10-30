# {{PROJECT_NAME}} 项目宪法

> 依据 SDD-Harness V7.0 附录 F.3：首次纳入 L2/L3 事项前**必须**形成最低可用项目宪法。
> 继承链：**元宪法（公司级）→ 项目宪法 → Plan/Tasks/Harness 执行**

---

## 1. 系统边界

- **项目名称**：{{PROJECT_NAME}}
- **定位**：{{PROJECT_POSITIONING}}
- **项目类型**：{{PROJECT_TYPE}}（内部项目 / 客户交付）

## 2. 技术栈

| 层面 | 技术 | 版本约束 |
|------|------|---------|
{{TECH_STACK_TABLE}}

## 3. 核心模块边界

{{MODULE_BOUNDARIES}}

## 4. 关键接口

{{KEY_INTERFACES}}

## 5. 关键数据模型

{{KEY_DATA_MODELS}}

## 6. 安全红线

- 密码使用加密存储，禁止明文
- API 调用必须验证认证 token
- 权限检查走 RBAC
- 禁止在生产环境硬编码密钥
- 数据库连接走环境变量，不写入代码
{{ADDITIONAL_SECURITY_RULES}}

## 7. 测试与覆盖率最低要求

| 事项 | 要求 |
|------|------|
| 增量代码行覆盖率 | ≥ {{COVERAGE_THRESHOLD}}%（缺省 80%） |
| 新增 Service 方法 | 单元测试必须 |
| 变更 API 接口 | 契约测试必须 |
| 安全敏感模块 | 对抗性测试必须 |

## 8. 复用资产入口

{{REUSE_ASSETS}}

## 9. 变更分区

| 分区 | 模块 | Agent 自主度 |
|------|------|------------|
{{CHANGE_ZONES}}

## 10. Harness 执行限制

- Agent 任务边界：1-3 文件/任务，必须在 prompt 中明确
- 工具权限：Git 操作须确认，禁止 force push
- 上下文范围：禁止 Agent 读取其他任务的 spec
- 三层防越界：Prompt 硬边界 + 任务隔离 + COO 后置校验

## 11. MR 审核要求

- 必须 peer review
- 禁止仅凭 diff 放行
- 安全扫描 0 阻断
- Secret 扫描 0 泄露

## 12. 发布确认要求

- 部署前 QA 测试报告通过
- UAT 验收覆盖所有 SPEC 验收条件
- P0/P1 问题清零

## 13. 证据归档位置

```
docs/governance/archives/{change-name}/
```

## 14. Owner 与版本

- **项目 Owner**：{{PROJECT_OWNER}}
- **本宪法版本**：V1.0（{{DATE}} 初始化）
- **维护方式**：核心模块调整、安全规则变更、测试门槛调整时同步更新
