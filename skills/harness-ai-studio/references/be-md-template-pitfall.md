# be.md 模板技术栈硬编码问题 (v2.5.2 修复)

## 问题

Harness AI Studio 的 `assets/templates/.claude/agents/be.md` 中技术栈是硬编码的：

```
- Java 17+
- Spring Boot 3.x
- MySQL 8.0
```

而 Step 4 的占位符替换只覆盖了 `CLAUDE.md`、`PROJECT_CONFIG.md`、`bin/*.sh`，**不覆盖 agent 规则文件**。导致无论用户在 Step 1.2 选什么技术栈（Java 8 / PostgreSQL / Spring Cloud），`be.md` 始终是 Java 17 + MySQL 的模板。

## 修复 (v2.5.2)

将 `be.md` 技术栈段改为占位符：

```
- Java {{JAVA_VERSION}}
- {{SPRING_FRAMEWORK}}
- {{DATABASE}}
```

并在 Step 4.1 映射表中新增：

| Placeholder | Source | Example |
|---|---|---|
| `{{JAVA_VERSION}}` | Step 1.2.4 | `8` / `11` / `17` |
| `{{SPRING_FRAMEWORK}}` | Step 1.2 | `Spring Boot 3.x` / `Spring Cloud + Matrix 框架` |
| `{{DATABASE}}` | Step 1.2.6 | `PostgreSQL` / `MySQL 8.0` |

Step 4.2 验证也增加了 `be.md` 重点检查提示。

## 实际案例：统一框架项目

用户项目实际技术栈：
- Java 8 (zulu-8)
- Spring Cloud + Matrix 框架
- PostgreSQL

但 `be.md` 模板写的是 Java 17 + Spring Boot 3.x + MySQL 8.0。BE Agent 按模板写代码会出错（Java 8 没有 Record 类型、PostgreSQL 语法不同于 MySQL 等）。

最终为该项目创建了专属 skill `tem-java-backend`，包含真实技术栈和编码规范（dao 非 mapper、Service 直接实现类、@Autowired 字段注入、PUT /delete、POST 查询、DefinedResultUtils 响应等），并同步到项目 `.claude/skills/` 和 Hermes skill 库。

## 教训

- 初始化后检查 `.claude/agents/be.md` 的技术栈是否与用户选择一致
- 对于有明显定制需求的项目，建议创建专属的 `{project}-java-backend` skill
- 共享版+源码+分发包三处同步
