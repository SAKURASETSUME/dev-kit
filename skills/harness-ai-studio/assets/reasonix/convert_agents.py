#!/usr/bin/env python3
"""convert_agents.py — 将 Claude Code 子代理规则转换为 Reasonix subagent skills

用途：harness-ai-studio 初始化（PLATFORM=reasonix）Step 3 调用。
将项目目录中的 .claude/agents/*.md（Claude Code subagent 规则）
转换为 .reasonix/skills/<name>-agent/SKILL.md（Reasonix subagent skill 格式）。

用法：
    python3 convert_agents.py <src_dir> <out_dir> [name_suffix]
      src_dir: 项目 .claude/agents/ 目录（stack agents + shared agents 已就位）
      out_dir: 项目 .reasonix/skills/ 目录（自动创建）
      name_suffix: skill 名后缀（默认 "-agent"，如 be.md → be-agent；传空字符串 "" 则 be.md → be）

转换规则：
  - 文件名 + name_suffix → skill name（如 be.md + "-agent" → be-agent）
  - 角色 → description（内置映射表；源 frontmatter 有 description 时优先）
  - runAs: subagent
  - 源 frontmatter（仅 ops.md 有）：
      model          → 删除（Reasonix 模型名不同，用默认）
      tools          → allowedTools（Claude 工具名 → Reasonix 工具名映射）
      disallowedTools→ 转为 body 中"禁止操作"注记
      maxTurns       → 转为 body 中"调度上限"注记
  - body 原样保留（含 {{PLACEHOLDER}}，由初始化 Step 4 统一替换）

注意：仅依赖 Python 标准库（系统 python3 无 PyYAML）。
"""

import os
import re
import sys

# ============ 映射表 ============

# 角色 → description（供 Reasonix 索引与触发判断）
ROLE_DESCRIPTIONS = {
    "arch": "架构师子代理：负责技术方案设计与架构决策——API 契约设计、Schema 设计、技术选型 ADR、依赖审计。Use when you need architecture design, API contract design, or technology evaluation.",
    "be": "后端开发子代理：严格按 Feature Spec 和 API Contract 实现后端功能，遵守 SDD 纪律与项目技术栈规范。Use when you need backend implementation following the spec.",
    "fe": "前端开发子代理：严格按 Feature Spec 和 API Contract 实现前端功能（Web/H5/小程序），遵守 SDD 纪律。Use when you need frontend implementation following the spec.",
    "ops": "运维部署子代理：负责构建、部署、数据库迁移、运维配置、环境健康检查和故障排查，直接执行运维命令（Bash）。Use when you need build, deploy, restart, or log inspection.",
    "pm": "产品经理子代理：负责需求规格编写与完善——Feature Spec 编写、需求澄清、方法论 Skill 调用。Use when you need requirement analysis or feature spec writing.",
    "qa": "测试子代理：负责质量保障——Spec 合规检查、测试用例设计、验收标准验证、安全审查。Use when you need spec compliance checking or test verification.",
    "security": "安全审计子代理：AI Coding 过程安全审计——工具链合规、供应链投毒审查、Agent 权限审计、数据脱敏、暴露面核查；拥有一票否决权。Use when you need security audit at governance gates.",
}

# Claude Code 工具名 → Reasonix 工具名（白名单转换）
TOOLS_MAP = {
    "Read": "read_file",
    "Write": "write_file",
    "Edit": "edit_file",
    "Bash": "bash",
    "Grep": "grep",
    "Glob": "glob",
    "LS": "ls",
    "MultiEdit": "multi_edit",
    "Task": "task",
    "WebFetch": "web_fetch",
    "WebSearch": "web_search",
    "TodoWrite": "todo_write",
    "mcp__codegraph__*": "mcp__codegraph__*",
    "mcp__playwright__*": "mcp__playwright__*",
}

# Claude 黑名单前缀 → 写入 body 的禁止操作提示
DISALLOWED_NOTES = {
    "rm": "禁止执行 rm 删除操作（Bash(rm *)）",
    "sudo": "禁止执行 sudo 提权操作（Bash(sudo *)）",
    "git push": "禁止执行 git push（Bash(git push *)）",
    "git commit": "禁止执行 git commit（Bash(git commit *)）",
}


# ============ 解析与转换 ============

def split_frontmatter(text):
    """返回 (frontmatter_dict, body_text)。无 frontmatter 时 dict 为空。"""
    if not text.startswith("---"):
        return {}, text
    lines = text.split("\n")
    # 跳过开头的 ---
    i = 1
    fm_lines = []
    while i < len(lines) and lines[i] != "---":
        fm_lines.append(lines[i])
        i += 1
    if i >= len(lines):  # 没有闭合 ---，视为无 frontmatter
        return {}, text
    body = "\n".join(lines[i + 1:])
    fm = {}
    comments = []
    for line in fm_lines:
        if line.startswith("#"):
            comments.append(line.lstrip("# "))
            continue
        m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$', line)
        if m:
            fm[m.group(1)] = m.group(2).strip().strip('"')
    if comments:
        fm["__comments__"] = comments
    return fm, body


def map_tools(tools_str):
    """'Read, Write, Bash(rm *)' → ['read_file','write_file',...] + 黑名单提示"""
    if not tools_str:
        return [], []
    allowed = []
    notes = []
    for item in tools_str.split(","):
        item = item.strip()
        if not item:
            continue
        m = re.match(r'^([A-Za-z_][A-Za-z0-9_*\-]*)(?:\((.*)\))?$', item)
        if not m:
            continue
        name, args = m.group(1), m.group(2)
        if args is not None:
            # 黑名单形式：Bash(rm *)
            for key, note in DISALLOWED_NOTES.items():
                if key in args:
                    notes.append(note)
            continue
        mapped = TOOLS_MAP.get(name, name)
        if mapped not in allowed:
            allowed.append(mapped)
    return allowed, notes


def convert_disallowed(disallowed_str):
    """disallowedTools 字段（如 'Bash(rm *), Bash(sudo *)'）→ 禁止操作注记列表。

    已知模式匹配 DISALLOWED_NOTES；未匹配的条目生成通用禁止注记，不静默丢弃。
    """
    notes = []
    if not disallowed_str:
        return notes
    for item in disallowed_str.split(","):
        item = item.strip()
        if not item:
            continue
        m = re.match(r'^[A-Za-z_][A-Za-z0-9_*\-]*\((.*)\)$', item)
        args = m.group(1) if m else item
        note = next((n for key, n in DISALLOWED_NOTES.items() if key in args), None)
        if note is None:
            note = "禁止使用 %s（原 disallowedTools）" % item
        if note not in notes:
            notes.append(note)
    return notes


def build_frontmatter(name, description, allowed, notes, max_turns, comments=None):
    """生成 Reasonix frontmatter（YAML 简单格式）。"""
    lines = ["---", "name: %s" % name, "description: %s" % description, "invocation: manual", "runAs: subagent"]
    if allowed:
        # 默认全开（不写 allowedTools）比白名单更稳——大多数 agent 规则未声明 tools
        lines.append("allowedTools: [%s]" % ", ".join(allowed))
    lines.append("---")
    extras = list(notes or [])
    if comments:
        extras = ["源 frontmatter 注释：" + c for c in comments] + extras
    if extras or max_turns:
        lines.append("")
        lines.append("<!-- 转换自 Claude Code 子代理规则（harness-ai-studio Reasonix 分支） -->")
        if extras:
            lines.append("> ⛔ 禁止操作（原 disallowedTools）：" + "；".join(extras))
        if max_turns:
            lines.append("> 🔁 调度上限建议：maxTurns=%s（由 COO 在 task() 的 max_steps 中控制）" % max_turns)
        lines.append("")
    return "\n".join(lines) + "\n"


def convert_file(src_path, out_dir, name_suffix):
    """转换单个 agent 规则文件。返回 (name, out_path)。"""
    role = os.path.splitext(os.path.basename(src_path))[0]
    name = role + name_suffix
    with open(src_path, encoding="utf-8") as f:
        text = f.read()
    fm, body = split_frontmatter(text)
    description = ROLE_DESCRIPTIONS.get(role, "%s 子代理规则" % role)
    allowed, notes = map_tools(fm.get("tools", ""))
    for note in convert_disallowed(fm.get("disallowedTools", "")):
        if note not in notes:
            notes.append(note)
    max_turns = fm.get("maxTurns", "")
    comments = fm.get("__comments__")
    # ops.md 原 description 更详细时优先
    if fm.get("description"):
        description = fm["description"]
    out_text = build_frontmatter(name, description, allowed, notes, max_turns, comments) + body
    out_path = os.path.join(out_dir, name, "SKILL.md")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(out_text)
    return name, out_path


def main():
    if len(sys.argv) not in (3, 4):
        print(__doc__)
        sys.exit(2)
    src_dir, out_dir = sys.argv[1], sys.argv[2]
    name_suffix = sys.argv[3] if len(sys.argv) == 4 else "-agent"
    if not os.path.isdir(src_dir):
        print("❌ 源目录不存在: %s" % src_dir)
        sys.exit(1)
    converted = []
    for fn in sorted(os.listdir(src_dir)):
        if not fn.endswith(".md"):
            continue
        name, out_path = convert_file(os.path.join(src_dir, fn), out_dir, name_suffix)
        converted.append((name, out_path))
        print("✅ %-28s → %s" % (name, out_path))
    print("---")
    print("共转换 %d 个子代理 skill（输出目录: %s）" % (len(converted), out_dir))


if __name__ == "__main__":
    main()
