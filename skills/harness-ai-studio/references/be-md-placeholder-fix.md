# be.md 模板技术栈占位符修复 (v2.5.2)

## 问题

Harness AI Studio 初始化时，`assets/templates/.claude/agents/be.md` 的技术栈是硬编码的：

```markdown
- Java 17+
- Spring Boot 3.x
- MySQL 8.0
```

而 Step 4 的占位符替换只覆盖 `CLAUDE.md`、`PROJECT_CONFIG.md`、`bin/*.sh`，**不覆盖 agent 规则文件**。

结果：不管用户在 Step 1.2 选 Java 8 + PostgreSQL + Nacos，be.md 照样生成 Java 17 + MySQL 的模板。

## 修复

### 模板改动 (assets/templates/.claude/agents/be.md)

```diff
- Java 17+
- Spring Boot 3.x
- MySQL 8.0
+ Java {{JAVA_VERSION}}
+ {{SPRING_FRAMEWORK}}
+ {{DATABASE}}
```

### Skill 映射表改动 (SKILL.md Step 4.1)

新增三个占位符：
| Placeholder | Source | 默认值 |
|---|---|---|
| `{{JAVA_VERSION}}` | Step 1.2.4 | `17` |
| `{{SPRING_FRAMEWORK}}` | Step 1.2 | `Spring Boot 3.x` |
| `{{DATABASE}}` | Step 1.2.6 | `MySQL 8.0` |

### 验证步骤增强 (Step 4.2)

增加提示：初始化后重点检查 `be.md` 中这三个占位符是否已正确替换。

## 同步流程

改完后需要三处同步：
1. 开发版 `~/.hermes/skills/.../harness-ai-studio/`
2. 源码 `~/Projects/Harness+SDD项目/harness-sdd-init-src/harness-ai-studio/`
3. 分发包 `harness-ai-studio.skill`

```bash
# sync to source
cp ~/.hermes/skills/software-development/harness-ai-studio/SKILL.md \
   ~/Projects/Harness+SDD项目/harness-sdd-init-src/harness-ai-studio/SKILL.md

# repack
cd ~/Projects/Harness+SDD项目/harness-sdd-init-src
rm -f harness-ai-studio.skill
zip -r harness-ai-studio.skill harness-ai-studio/ -x "*.bak.*"
cp harness-ai-studio.skill ~/Projects/Harness+SDD项目/
```

## 版本

此修复包含在 v2.5.2 中。向后兼容：未提供值的占位符保留默认值（Java 17 / Spring Boot 3.x / MySQL 8.0）。
