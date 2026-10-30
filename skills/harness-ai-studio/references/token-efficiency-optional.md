# Token Efficiency 可选化改动记录

## 改动日期

2026-06-05

## 改动内容

将 Token Efficiency 从内置固化规则改为初始化时可选项。

## 涉及文件

| 文件 | 改动 |
|------|------|
| `assets/templates/CLAUDE.md` | Token Efficiency 策略章节 → `{{TOKEN_EFFICIENCY_BLOCK}}` |
| `assets/templates/.trae/rules/coo.md` | 同上 |
| `SKILL.md` | Step 1 新增 1.3 询问用户；Step 4 新增占位符和替换规则 |

## 替换规则

`{{TOKEN_EFFICIENCY_BLOCK}}` 根据 Step 1.3 用户选择替换：

- **选"是"（默认）**：还原完整 Token Efficiency 内容（推理贵模型 + 执行便宜模型 + 失败自动升级）
- **选"否"**：替换为 `## 模型策略\n\n所有 Agent 统一使用默认模型，不区分任务类型。`
- **未选择**：默认启用

## 相关占位符

| 占位符 | 位置 | 来源 |
|--------|------|------|
| `{{TOKEN_EFFICIENCY_BLOCK}}` | CLAUDE.md 第48行, coo.md 第48行 | Step 1.3 |

## 已知残留

SKILL.md 底部 "Key Design Decisions" 总结行仍需从硬编码改为可选说明。功能层面：Step 1.3（询问）+ Step 4.1.1（替换规则）已覆盖，该行仅影响文档可读性，不影响初始化行为。
