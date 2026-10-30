# harness-ai-studio 同步工作流

从 Hermes 开发版 → 项目源目录 → .skill 分发包的完整流程。

## 三处位置

| 位置 | 用途 |
|------|------|
| `~/.hermes/skills/software-development/harness-ai-studio/` | Hermes 开发版（直接改这里） |
| `~/Projects/Harness+SDD项目/harness-sdd-init-src/harness-ai-studio/` | 源目录（版本控制） |
| `~/Projects/Harness+SDD项目/harness-ai-studio.skill` | 分发包（分享给他人） |

## 同步流程

### 1. 复制 Hermes → 源目录

```bash
SRC=~/.hermes/skills/software-development/harness-ai-studio
DST=~/Projects/Harness+SDD项目/harness-sdd-init-src

# 备份旧源目录
mv "$DST/harness-ai-studio" "$DST/harness-ai-studio.bak.$(date +%Y%m%d_%H%M%S)"

# 复制（排除备份文件和元数据）
rsync -a --exclude='*.bak.*' --exclude='.usage.json' --exclude='.DS_Store' "$SRC"/ "$DST/harness-ai-studio"/
```

### 2. 升级版本号

需要改的地方（全部在 `SKILL.md` 里）：

- `name:` — 不动（已是 `harness-ai-studio`）
- `description:` — 版本号 + 新特性描述
- 标题 `# Harness AI Studio Project Initialization vX.Y`
- 正文里的版本标注（`**vX.Y adds ...**`、`vX.Y 新增`、注释里的 `← vX.Y`、模板结构描述）
- 摘要 `✅ Harness AI Studio vX.Y 项目初始化完成`
- Key Design Decisions 里的版本标注

**搜索残留旧版本号：**
```bash
grep -n "v2\.[0-9]" SKILL.md | grep -v "### 2\.[0-9]"
```

### 3. 同步 Hermes 里的 skill 名

如果 skill 改名（如 `harness-sdd-init` → `harness-ai-studio`）：
```bash
cd ~/.hermes/skills/software-development
mv <old-name> <new-name>
# 同时更新 SKILL.md 里的 name: 字段
```

Hermes 通过 `/reload-skills` 或重启识别新名字。

### 4. 打包 .skill

```bash
cd ~/Projects/Harness+SDD项目

# 备份旧包
cp harness-ai-studio.skill harness-ai-studio.skill.bak.$(date +%Y%m%d_%H%M%S)

# 删除旧包重建（避免残留根级文件）
rm harness-ai-studio.skill
cd harness-sdd-init-src
zip -r ../harness-ai-studio.skill harness-ai-studio/ -x "*.bak*" ".usage.json" ".DS_Store"
```

### 5. 验证

```bash
# 确认包内没有根级孤儿文件
unzip -l harness-ai-studio.skill | grep -v "harness-ai-studio/" | grep -v "Archive\|Length\|----\|files"

# 确认版本号
unzip -p harness-ai-studio.skill harness-ai-studio/SKILL.md | head -4
```

## 常见陷阱

- **zip -r 追加模式**：`zip -r` 在已有 .skill 文件上运行会追加而非替换。务必先 `rm` 旧包再 `zip`。
- **根级残留文件**：旧版 .skill 可能在根级有 `SKILL.md` 等文件。解压验证时看到无目录前缀的文件就是残留。
- **名字不一致**：源目录名（`harness-ai-studio`）必须与 SKILL.md 里的 `name:` 字段、.skill 包内目录名三者一致。
