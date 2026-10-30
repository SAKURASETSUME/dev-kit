# Harness COO Agent Preset（PLATFORM=dsh）— 安装说明

DeepSeek Harness 的 **Agent Preset** 机制：`~/.dsh/.agent-presets/<id>/` 下的
`agent.cordis.yml`（组合文件，必需）+ `preset.yml`（元数据）定义一种"Agent 模式"——
persona（系统提示词）、工具集、skills 由 DSH 按会话组合。COO preset 把 Harness
编排模式升到 **persona 级**：COO 角色定义常驻系统提示词（优先级高于工作区指令），
工具集裁剪为编排专用。

## 安装（一次性，跨项目生效）

```bash
mkdir -p ~/.dsh/.agent-presets
cp -R <harness-install-path>/assets/dsh/preset ~/.dsh/.agent-presets/harness-coo
```

## 激活（二选一）

**方式一：设为默认 preset**（所有新会话生效）：

```bash
# 编辑 ~/.dsh/settings.yaml，设置（若已有 agent-presets 段则只改 default 值，勿重复追加整段）：
#   agent-presets:
#     default: harness-coo
cat >> ~/.dsh/settings.yaml <<'EOF'
agent-presets:
  default: harness-coo
EOF
```

**方式二：临时覆盖**（保持默认 standard，按需切换）：
- 若 DSH Web/桌面端提供会话级 preset 选择器，直接选择 `harness-coo`
- 否则用方式一，切换回来时把 `default` 改回 `standard`（或删除该设置）

## 验证

1. 新开 DSH 会话
2. 系统提示词应含 COO 角色定义（"你是 Harness AI Studio 的 COO-Agent"）
3. skill 目录应包含 `harness-coo` 与角色 skills（项目内时来自 `.dsh/skills/`）
4. 说"初始化一个登录功能"→ COO 应走 L2 流程：Grilling 追问 → Spec 确认 → subagent 派发

## 说明与边界

| 项 | 说明 |
|----|------|
| 覆盖范围 | 用户级安装，所有项目生效；COO 规则主体在 persona + 项目 CLAUDE.md（agent-instructions 加载），项目配置不写死进 preset |
| 角色 skills 依赖 | 角色 skills（arch/be/fe/ops/pm/qa/security）在**项目** `.dsh/skills/`（harness-ai-studio 初始化后存在）；未初始化的项目用 preset 时没有角色 skills，subagent 派发只能靠 prompt 描述角色 |
| 工具裁剪 | 已裁掉 web 检索 / pwsh / codex / claude-code 子代理 / ralph 循环；保留 bash（Ops）、fs（文档+只读）、skill、subagent/subagent_fork、workflow、goal、plan mode、ask_user_question、todo |
| 硬约束边界 | preset 无法按文件类型限制写入（tool-fs 无路径限制）。**"COO 不写代码""门禁未过不 commit"目前靠 persona + CLAUDE.md 自律执行**；要硬性拦截需门禁 hook 插件（`tools/pre-execute` 拦截点，形态 3，可后续提供） |
| 回退 | 删除 `~/.dsh/.agent-presets/harness-coo/` + 移除 settings 中的 default 设置即完全卸载 |
