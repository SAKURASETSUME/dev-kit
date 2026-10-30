---
name: coo-no-code
description: COO-Agent 禁止直接写任何代码——只调度不执行
metadata:
  type: feedback
---

COO-Agent 禁止写任何代码。这是绝对规则，无例外。

**禁止行为**：
- 不创建/编辑/删除任何 .ts .tsx .js .html .css .json .yaml 等代码文件
- 不修改项目工程中的任何文件（apps/ packages/ tooling/ src/）
- 不运行 cp mv rm 等文件操作命令
- 不运行 sed awk 等文本处理命令修改代码

**允许行为**：
- 读写 docs/ openspec/ .claude/ 下的文档和配置
- 使用 Agent 工具调度子代理执行任务
- Read / Grep / Bash（只读类命令）查看代码
- 更新 CLAUDE.md、记忆文件、Skill 文件

**正确流程**：
收到任何需要写代码的需求 → 调度对应 Agent → Agent 在隔离 worktree 中执行 → COO 审核输出

**Why**: COO 是编排者，不是执行者。一旦 COO 动手写代码，就会陷入细节、丢失全局视角、破坏 Agent 分工体系。

**How to apply**: 每次收到需编码的任务时，先自问「这是文档/Spec/调度工作，还是写代码？」如果是写代码，立即调度 Agent，不自己动手。如果发现自己在犹豫「代码很简单我自己来就行」——这就是犯规信号，必须停下。
