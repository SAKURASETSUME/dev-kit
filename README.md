# dev-kit — Codex 技能清单

保留四个当前使用的技能，分别处理需求澄清、最小完整改动、工程初始化和制品逆向。技能及其配套文件已放入仓库，无需再下载一套上游技能合集。

## 技能清单

| 技能 | 什么时候用 | 不应触发的场景 |
| --- | --- | --- |
| [yagni](skills/yagni/SKILL.md) | 架构取舍、依赖选择、过度设计审查或明确要求精简实现 | 常规小改直接遵循项目规则，保留必要的安全、兼容和验证 |
| [yagni](skills/yagni/SKILL.md) | 架构取舍、依赖选择或复杂度专项审查，常规修改沿用项目规则 | 不能用“少改代码”省掉正确性、安全、兼容和必要验证 |
| [harness-ai-studio](skills/harness-ai-studio/SKILL.md) | 明确初始化或升级 Harness AI Studio 工程框架 | 已初始化项目的普通业务功能开发 |
| [reverse-engineer-anything](skills/reverse-engineer-anything/SKILL.md) | 分析已发布的二进制、安装包、Electron/JavaScript 制品或运行证据 | 普通源代码阅读与架构分析 |

本仓库只分发这四个技能。Codex 系统或插件自带的文档、图片等能力按所在环境使用，不复制进来。

## 先判断场景，再选择技能

模型按以下顺序处理任务：

1. 判断当前阶段是澄清、设计、实施、审查、返工或交付校验，并识别范围、歧义和风险。
2. 从当前实际可用的技能清单中，按描述和触发条件选择；只读取匹配的 SKILL.md。
3. 简短说明场景、使用的技能和原因，无需让用户逐个指定或先批准技能选择。
4. 按任务范围和已有授权执行；阶段变化时复核选择，未变化时不重复加载。
5. 无匹配技能时按现有能力完成，不自动安装新技能，不把所有任务都跑成完整技能链。

关键需求有歧义时按需用 grilling。架构取舍或复杂度审查按需用 yagni。普通功能不自动触发框架初始化或逆向工具。

技能流程不新增提交、推送、发布或环境操作授权。选择技能也不意味着模型可以自动切换到另一个模型。

## 模型协作流程

分工、会话可见性和审查强度遵循当前环境的全局 AGENTS.md。每批获授权新建会话前核对适用规则，不改手动或已有会话。分工无法满足时说明限制并交接，不自行替换。

简单低风险小改单会话验证。标准任务按独立业务功能协调规划、执行和独审，返工复用原组。复杂任务逐模块验收。中高风险均须独审。交付时核对实际制品、数据库、配置、运行依赖和环境，说明结论适用的阶段。

各阶段使用同一张任务卡：

```text
目标：当前行为需要变成什么行为？
范围：涉及的仓库、页面、接口或模块。
不做：本次明确排除的能力。
验收：可观察的输入、操作和预期结果。
实现依据：已查证的现有能力和项目约束。
待确认：影响实施的问题；没有则写“无”。
验证：需要执行的相关检查和环境要求。
```

每项新增行为应能对应验收条件，或说明为何是实现验收所必需。审查以事实、触发条件和实际影响为依据，风格偏好和未来扩展建议不作为返工条件。

## 任务过程中维护文档

复用项目现有交接规范。缺少规范时参考任务交接说明 task-handoff.md。重要状态变化、阶段结束和交接前同步实际结果。

主记录按需保留任务卡、最小方案、实现及版本、实际验证、审查问题、交付状态和下一步。无记录体系时回复交接，按角色汇总证据，不复制多套文档或整段聊天。

规划和审查阶段可维护任务文档，业务代码保持只读；用户明确全程只读时在回复中提供交接摘要。维护文档不新增提交或发布授权。

## 可复制的统一入口

```text
按当前环境的全局和项目规则判断阶段、范围、风险与会话分工。只加载适用技能。
先查事实。澄清时每轮最多 3 个关键问题，范围、验收和不做项明确后停止追问。
规划和审查只读业务代码，确认需求后仍须有实施授权。已授权事项不重复询问。
复用现有能力，保留安全、兼容、功能注释和必要验证，不扩展无关需求。
报告实际改动、验证证据、未验证项、独审状态和下一步。全程只读或无记录体系时在回复中交接。

任务：
<原始需求 / 已确认任务卡 / 审查对象>
```

把这段提示与任务一起交给模型。仅安装技能不等于每个聊天都会执行这套组合流程；需要长期默认使用时，将简短选择规则合并到目标仓库适用的 AGENTS.md，并确认当前工具会加载它。

## 安装到 Codex

克隆仓库后，先预览，再按需执行安装：

```powershell
git clone https://github.com/SAKURASETSUME/dev-kit.git
cd dev-kit

powershell -ExecutionPolicy Bypass -File .\tools\setup.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File .\tools\setup.ps1
```

脚本默认只复制到当前用户的 Codex 技能目录：%USERPROFILE%\.agents\skills\<name>。

也可同时复制到指定项目的 .agents/skills：

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\setup.ps1 -ProjectRoot E:\path\to\repo -DryRun
```

确认预览后移除 -DryRun 才会写入。安装会复制并覆盖同名文件，先保存自己的修改；复制整个技能目录，保留 references、assets 和 agents 等配套内容。同名技能在多个目录存在时，避免重复使用，并确认实际生效版本。

reverse-engineer-anything 的技能文件只提供指令；REA 工具、MCP 服务和分析引擎需要按技能中的连接说明单独核对。安装本仓库不会自动安装这些外部能力。

## 校验与维护

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\validate.ps1
```

- 校验入口、frontmatter 和技能名称；运行前后检查实际差异。
- 更新时只更新需要的技能，核对来源及配套文件；不要恢复全量上游下载清单。
- grilling 来源：[mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling)。 分发版本按项目需求收窄访谈范围和委派权限。
- reverse-engineer-anything 对应 [REA 项目](https://github.com/morluto/rea)，外部工具的版本和能力以实际环境为准。
- 保留 Harness 的完整发布包，不为了只展示 Codex 而删除它内部的平台模板。
- PowerShell 工具脚本保持 ASCII 输出，兼容 Windows PowerShell 5.1 的现有使用方式。

## 仓库结构

```text
dev-kit/
├─ skills/
│  ├─ grilling/
│  ├─ yagni/
│  ├─ harness-ai-studio/
│  └─ reverse-engineer-anything/
├─ tools/
│  ├─ setup.ps1
│  └─ validate.ps1
└─ README.md
```
