# Template Placeholder Audit Checklist

## 问题背景（v2.5.1 → v2.5.2 修复）

`assets/templates/.claude/agents/be.md` 的技术栈是硬编码的：

```
- Java 17+
- Spring Boot 3.x
- MySQL 8.0
```

这些值没有用 `{{PLACEHOLDER}}` 标记，也不在 Step 4 的占位符替换表里。
用户在 Step 1.2 选了 Java 8 + PostgreSQL + Spring Cloud，生成的 `be.md` 照样写 Java 17 + MySQL。
结果是 BE-Agent 按错误的规范写代码（比如用 `Result.ok()` 而不是 `DefinedResultUtils.getSuccessResult()`）。

## 修复方式

1. 模板中硬编码的技术栈值改为占位符：`{{JAVA_VERSION}}` / `{{SPRING_FRAMEWORK}}` / `{{DATABASE}}`
2. Step 4.1 占位符映射表增加这三个占位符的定义和示例
3. Step 4.2 验证步骤增加重点检查提示

## 新增/修改模板文件时的检查清单

当你往 `assets/templates/` 或 `assets/templates-ts/` 下新增文件或修改现有文件时：

- [ ] 文件中是否包含技术栈相关的硬编码值？（语言版本、框架、数据库、ORM、认证方式、端口等）
- [ ] 如果有，是否已改为 `{{PLACEHOLDER}}` 占位符？
- [ ] 占位符是否已加入 SKILL.md Step 4 的映射表？（两个表都要查：4.1 Java Stack 和 4.1b TypeScript Stack）
- [ ] 映射表中的 Source 列是否指向了正确的 Step 1.2 问题编号？
- [ ] Step 4.2 的 `grep` 验证命令是否能搜到这个文件里的占位符？
- [ ] 占位符有合理的默认值吗？（用户跳过 Step 1.2 时用默认值）

## 受影响的文件（当前已知）

| 文件 | 含占位符 | 状态 |
|------|---------|------|
| `CLAUDE.md` | 是 | ✅ |
| `PROJECT_CONFIG.md` | 是 | ✅ |
| `bin/env.sh` | 是 | ✅ |
| `bin/start-all.sh` | 是 | ✅ |
| `.trae/rules/project.md` | 是 | ✅ |
| `.claude/agents/be.md` | 是（v2.5.2 修复） | ✅ |
| `.claude/agents/arch.md` | 否 | ⚠️ 需审查 |
| `.claude/agents/fe.md` | 否 | ⚠️ 需审查 |
| `.claude/agents/ops.md` | 否 | ⚠️ 需审查 |
| `.claude/agents/qa.md` | 否 | ⚠️ 需审查 |
| `AGENTS.md` | 否 | ✅（行为指南，技术栈无关） |
