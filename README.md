# dev-kit — 开发技能包（多技能仓库）

一个仓库打包一组互不重复的开发技能，供 Claude Code / Codex / Trae / DSH 等 Agent 一键内置。

```
dev-kit/
├─ skills/                          # 每个技能一个目录，目录名 = 技能名
│  ├─ docx/                         # Office 四件套（来自 anthropics/skills，需先 fetch-upstream）
│  ├─ xlsx/
│  ├─ pptx/
│  ├─ pdf/
│  ├─ frontend-design/              # 前端视觉品质（anthropics/skills）
│  ├─ webapp-testing/               # Playwright 浏览器实测（anthropics/skills）
│  ├─ mcp-builder/                  # 写 MCP server（anthropics/skills）
│  ├─ tdd/                          # 红-绿-重构纪律（mattpocock/skills）
│  ├─ improve-codebase-architecture/# 存量代码架构体检与渐进重构（mattpocock/skills）
│  ├─ find-skills/                  # 按关键字发现并安装技能（vercel-labs/skills）
│  ├─ spring-boot-conventions/      # 自研：通用 Java / Spring Boot 后端约定
│  └─ harness-ai-studio/            # 整包内置：Harness + SDD 框架（v3.7.1，第三方）
├─ tools/
│  ├─ upstream.json                 # 外部技能清单（仓库 → 技能名）
│  ├─ fetch-upstream.ps1            # 首次/更新：把上游技能拉进 skills/
│  ├─ setup.ps1                     # 把 skills/ 拷进各 Agent 的技能目录
│  └─ validate.ps1                  # 校验每个技能目录的 frontmatter
└─ README.md
```

## 一、首次准备

仓库里**已内置**：`spring-boot-conventions`、`harness-ai-studio`（107 文件整包）。

其余 10 个来自上游仓库，需要联网执行一次：

```powershell
# 若本机走 Clash 之类代理
cd D:\DSH\WorkDir\dev-kit
powershell -ExecutionPolicy Bypass -File .\tools\fetch-upstream.ps1 -UseProxy

# 或者直连
powershell -ExecutionPolicy Bypass -File .\tools\fetch-upstream.ps1
```

脚本会 `git clone --depth 1` 三个仓库（anthropics/skills、mattpocock/skills、vercel-labs/skills），把清单里的技能目录整个拷进 `skills/`（Office 四件套带脚本，别只拷 SKILL.md）。

## 二、三种安装方式

**1）一条命令（推荐，装到任何支持 skills 的 Agent）**

```powershell
npx skills add <你的owner>/dev-kit
```

推上 GitHub/GitLab 后，任何人执行这条命令即可勾选安装；也可以直接把本目录当仓库用（`npx skills add` 支持本地路径的是新版本，老版本请用下面两种）。

**2）离线批量拷（不依赖网络）**

```powershell
# 拷到当前用户的各 Agent 技能目录
powershell -ExecutionPolicy Bypass -File .\tools\setup.ps1

# 只拷某几个 Agent，或同时拷进某个项目仓库
powershell -ExecutionPolicy Bypass -File .\tools\setup.ps1 -Agents claude,codex -ProjectRoot E:\Asia\开发\项目\代码\m-tj-csss-biz-project

# 先看会拷到哪，不落盘
powershell -ExecutionPolicy Bypass -File .\tools\setup.ps1 -DryRun
```

**3）手动**

把 `skills/<name>` 整个目录拷到目标 Agent 的技能目录即可（见下表）。

## 三、各 Agent 的技能目录

| Agent | 用户级 | 项目级 |
|---|---|---|
| Claude Code | `%USERPROFILE%\.claude\skills\<name>\` | `<repo>\.claude\skills\` |
| Codex | `%USERPROFILE%\.agents\skills\<name>\` | `<repo>\.agents\skills\` |
| Trae | `%USERPROFILE%\.trae\skills\`（3.x 不一定认，见下） | `<repo>\.trae\skills\` |
| DSH | `%USERPROFILE%\.dsh\skills\` | `<repo>\.dsh\skills\` |

Trae 3.4.3 若没有 skills 目录概念：把 `SKILL.md` 正文当项目规则（Rules）贴进去，效果等价，只是不会自动按描述触发。

## 四、校验与维护

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\validate.ps1
```

检查每个技能目录是否有 `SKILL.md`、frontmatter 是否含 `name`/`description`、`name` 是否与目录名一致。

- **更新上游技能**：重跑 `fetch-upstream.ps1`（会覆盖同名目录）。
- **新增自研技能**：在 `skills/` 下建目录 + `SKILL.md`（frontmatter 的 `name` 必须等于目录名），重新 validate 即可。
- **不要**把多个技能塞进一个 `SKILL.md`：一个入口只产生一条 description，工具越多触发越不准。

## 五、技能清单与不重复说明

| 技能 | 解决什么 | 与其他技能的关系 |
|---|---|---|
| docx / xlsx / pptx / pdf | Office 文档读写、公式、渲染校验 | 各自独立，脚本不能混 |
| frontend-design | UI 布局/配色/字体/交互细节 | 只谈视觉，不重复 harness 的流程 |
| webapp-testing | Playwright 起浏览器实测 | 与 agent-browser 二选一 |
| mcp-builder | 写 MCP server 接内部系统 | — |
| tdd | 先写失败测试的执行纪律 | harness 是门禁，不含写法 |
| improve-codebase-architecture | 存量代码渐进重构 | 补 harness 缺的“改造手法” |
| find-skills | 按需发现新技能 | 元技能，不与其他重复 |
| spring-boot-conventions | 通用 Java / Spring Boot 后端编码、依赖治理、交付约定 | 自研，不含任何具体项目路径 |
| harness-ai-studio | 给仓库搭 Harness+SDD 框架（L1/L2/L3、角色、门禁） | 流程层，不做业务 |

**明确不放**（与 harness-ai-studio 重叠）：`grill-me`/`grilling`（需求澄清）、`handoff`（角色交接）、`prototype`（已有 prototypes 目录）、`triage`（偏开源 issue 分诊）。

## 六、注意

0. 三个 `.ps1` **故意只用英文输出**：Windows PowerShell 5.1 会把无 BOM 的 UTF-8 脚本按 ANSI 解析，脚本里的中文字符串会直接导致解析报错。要改脚本请保持 ASCII，或在文件开头加 UTF-8 BOM。
1. `harness-ai-studio/` 是第三方整包（源：`E:\Asia\开发\skill\Harness-AI-Studio-v3.7.1`），升级时整目录替换，别手改里面文件。
2. `spring-boot-conventions/` 是通用技能，靠「先探测项目事实再套用」避免绑死某一个工程；如果某个项目有强约定，另建项目级技能（放 `<repo>\.claude\skills\` 之类），不要改这一个。
3. Office 四件套依赖各自目录里的 `scripts/`、`assets/`，单拷 `SKILL.md` 会失效。
4. 技能越多系统提示越大、更容易抢触发；建议按项目裁剪，不用了就删目录。
