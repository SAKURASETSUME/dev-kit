# Token Efficiency / Agent 模型推荐 — 已废弃，清理指南

## 背景

Token Efficiency 双模型策略（推理型用贵模型、执行型用便宜模型）已从 Harness AI Studio 模板中移除。模板文件 `assets/templates/CLAUDE.md` 当前版本不含任何 Token Efficiency 内容。

## 问题

v2.5 及更早版本的模板生成的项目的 CLAUDE.md 可能残留以下内容，需手动清理。

## 清理检查清单

在已有项目的 CLAUDE.md 中搜索以下关键词，逐一删除/修改：

| 搜索词 | 预期动作 |
|--------|---------|
| `Token Efficiency` | 删除整个章节（含策略、预估） |
| `Agent 模型推荐` | 删除表格（7行 Agent-模型映射） |
| `推荐模型` | 从表格列头和流程描述中删除 |
| `贵模型` / `便宜模型` | 删除所有出现（包括 🧠/⚡ emoji） |
| `动态升级` | 删除整节（失败2次升级规则） |
| `执行计划必须标注推荐模型` | 删除该条 |
| `TDD + Token Efficiency` | 改为 `TDD` |

## 已验证的清理项目

以统一框架项目（`/Users/ai/Projects/统一框架项目工程/CLAUDE.md`）为参考，清理了以下位置：

1. Token Efficiency 策略整章（核心原则 + Agent 模型推荐表 + 执行计划模型标注 + 动态升级规则）
2. 核心职责第3-4条中的"标注推荐模型"、"推荐使用的模型"
3. 工作流 ASCII 图中的模型标注（🧠/⚡ emoji + 括号说明）
4. 调度规则中"执行型 Agent 失败 2 次自动升级模型"
5. 老板模式工作流中的"标注推荐模型"
6. OpenSpec 流程中 "TDD + Token Efficiency" → "TDD"
7. 执行计划模板中 "Token Efficiency 预估" 章节
8. Spec 清单和任务拆解表格中的"推荐模型"列
9. "执行计划必须标注推荐模型" 交互原则
10. 飞轮检查清单第6条"模型选择是否合理"
11. 任务粒度好处中的"小任务用便宜模型够了" → "Token 消耗更可控"

## 对比验证

清理后执行 `grep` 确认零引用：

```bash
grep -n "推荐模型\|Token Efficiency\|模型推荐\|贵模型\|便宜模型\|动态升级" CLAUDE.md
# 预期：无输出
```
