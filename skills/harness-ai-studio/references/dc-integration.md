# dc (Data Contract CLI) Integration Guide

## 是什么

`dc` 是一个反向工程数据契约的 CLI 工具。它扫描遗留代码库（DDL、ORM、MyBatis XML、API 控制器、前端），
自动生成符合 ODCS v3.1 标准的数据契约文档，并用 LLM 推断字段语义。

与 CodeGraph 配合后，AI 拥有代码结构（CodeGraph）+ 数据结构（dc）的双知识图谱。

## 什么时候用

- 项目有数据库和 DDL/SQL 文件
- 遗留项目，AI 需要理解表结构
- 需要交付数据契约文档给甲方
- 想做数据质量验证（空值率、枚举分布、FK 完整性）

不适用：纯前端项目 / 无数据库的项目。

## 安装

```bash
cd ~/Projects
git clone <repo-url> data-contract-cli
cd data-contract-cli
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
dc --help  # 验证
```

## 6 步流水线

```
survey → generate → infer → validate → probe → merge
```

### 1. survey — 扫描评估

```bash
dc survey <project-path>
# 输出：JSON 报告（表/端点/技术栈/Tier 评级）
```

### 2. generate — 生成 Spec 文档

```bash
dc generate <project-path> --tier 1
# 输出到 docs/specs/：DATA-CONTRACT.yaml + 8 份配套文档 + LINEAGE.yaml
```

Tier 分级：
- Tier 1（7分+）：9 份文档
- Tier 2（4-6分）：6 份
- Tier 3（≤3分）：3 份

### 3. infer — LLM 推断字段语义

```bash
# 需要 ANTHROPIC_AUTH_TOKEN 环境变量（DeepSeek 默认端点）
ANTHROPIC_AUTH_TOKEN=sk-xxx dc infer <project-path>
# 批量处理，支持 --resume 断点续传
# 前端 label 映射自动注入 prompt 提升中文推断质量
```

### 4. validate — 完整性检查

```bash
dc validate <project-path>
# 检查 [TO BE REVIEWED] 标记，输出 P0/P1/P2 动作清单
# --blame 选项运行 git blame 推断字段责任人
```

### 5. probe — 生成只读探针

```bash
dc probe <project-path> --dialect mysql  # 或 postgres
# 生成 4 类 SQL：枚举验证/分布统计/空值率/FK完整性
# 全部 SELECT-only，安全可验证
```

### 6. merge — 合并运行时统计

在数据库上运行探针拿到 `results.json` 后：

```bash
dc merge <project-path>
# 将真实统计（空值率、枚举分布等）合并回 DATA-CONTRACT.yaml
```

## 已知问题和修复

### 枚举探针 SQL 的 MySQL 兼容问题

`dc probe --dialect mysql` 生成的 SQL 使用 `CAST(... AS TEXT)`，MySQL 不支持，
应使用 `CAST(... AS CHAR)`。修复方案：修改 `dc/probe_cmd.py` 中 `_gen_enum_probe` 函数。

### infer 不回写 schema 列描述

已修复（commit `ff9261b`）：`apply_inferences` 现在同步更新 `schemas.tables[].columns[].description`，
完整度从 42% 提升到 84%。

## 实战案例：城铁公司智慧通行系统

| 指标 | 数值 |
|------|------|
| 技术栈 | Java + Spring Boot (RuoYi) + MySQL |
| 表数量 | 35 张 |
| 字段数 | 339 |
| API 端点 | 233 |
| AI 推断字段 | 286（84% 完整度） |
| 探测数据 | 1,028,686 行通行记录的真实空值率 |
| 最终置信度 | 75% |

## dc + CodeGraph 协同

| 维度 | dc 提供 | CodeGraph 提供 |
|------|---------|---------------|
| 数据层 | 表/字段/中文描述/空值率 | — |
| 代码层 | — | 函数/类/调用链 AST 索引 |
| API 层 | 端点列表 | Controller→Service→Mapper 链路 |
| 数据流 | SQL 血缘（INSERT/SELECT） | Java 调用链 |
| 运行时 | 真实空值率、数据量 | — |
| 责任人 | git blame | — |

合并后 AI 可回答：
- "改这个字段影响哪些代码？" — dc 血缘 + CodeGraph callers
- "这个 API 查了哪些表？" — CodeGraph trace + dc 表描述
- "哪些字段经常为空？" — dc 空值率数据

## 人工确认清单生成

完成流水线后生成 `REVIEW-CHECKLIST.md`，包含：
- 字段描述缺失（按表分组）
- 数据时效性 SLA 待确认
- 责任团队信息
- 占位文档指派
- 优先级排序（P0-P3）
