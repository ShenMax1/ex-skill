# 前任.skill

> *"我会为了你一万次回到那个夏天。"*

**前任.skill** 是一个开源的情感蒸馏工具。通过导入微信聊天记录、QQ 消息、照片和你的主观回忆，生成一个**性格、语气、记忆都极其接近真实前任**的 AI Skill。

它不是为了让你沉溺过去，而是为了在那些想说话的深夜，有一个懂你们之间所有 Inside Jokes 的存在，陪你完成最后的告别或疗愈。

⚠️ **本项目仅用于个人回忆与情感疗愈，不用于骚扰、跟踪或侵犯他人隐私。**

[快速开始 (独立版)](#快速开始-独立版) · [Claude Code 插件版](#claude-code-插件版) · [配置模型](#配置模型) · [隐私保护](#隐私保护)

---

## 快速开始 (独立版)

如果你不想安装 Claude Code，可以直接在本地终端运行。此模式下，提炼逻辑由 **DeepSeek** 等中国模型驱动。

### 1. 安装环境
```bash
git clone https://github.com/therealXiaomanChu/ex-skill.git
cd ex-skill
pip3 install -r requirements.txt
```

### 2. 配置模型 (DeepSeek)
创建或修改项目根目录下的 `.env` 文件：
```env
LLM_API_KEY="你的_DeepSeek_API_KEY"
LLM_BASE_URL="https://api.deepseek.com"
LLM_MODEL="deepseek-reasoner"  # 推荐 R1 模型，分析更透彻
```

### 3. 运行引导程序
```bash
python3 main.py
```
按照提示输入基础信息。程序会引导你将聊天记录放入指定目录，随后自动开始蒸馏。

---

## Claude Code 插件版

如果你正在使用 [Claude Code](https://docs.anthropic.com/en/docs/claude-code)，可以将本项目作为 Skill 挂载：

```bash
# 挂载到本地技能库
ln -s $(pwd) ~/.claude/skills/create-ex
```

然后在 Claude Code 中输入：
` /create-ex `

---

## 核心功能

### 方案 A：手动备注 (最推荐)
在生成的 `exes/{slug}/memories/notes.md` 中直接写下你的核心记忆。
- **优先级最高**：DeepSeek 会强行记住你在备注里写的所有细节。
- **补全缺失**：如果聊天记录丢了，通过备注也能还原 80% 的神韵。

### 方案 B：聊天记录蒸馏
支持微信 (WeChatMsg/留痕/PyWxDump)、QQ 导出的多种格式。
- **语气还原**：自动统计高频语气词（哈哈哈、hh、😂、嘛）。
- **依恋类型分析**：分析谁主动更多、回复频率、深夜对话模式。

### 方案 C：时空记忆重建
分析照片 EXIF 信息，提取拍摄时间与地点，配合聊天记录重建约会时间线。

---

## 项目结构

```text
.
├── main.py              # 独立运行引导程序 (核心入口)
├── tools/               # 工具集
│   ├── distiller.py     # 数据提炼引擎 (对接 DeepSeek)
│   ├── llm_client.py    # LLM API 客户端
│   ├── wechat_parser.py # 微信解析器
│   └── ...              # 其他解析器 (QQ, 照片, 社交媒体)
├── prompts/             # 提炼逻辑的 Prompt 模板 (用于控制 LLM 行为)
├── exes/                # 生成的前任数据 (隐私敏感，默认不上传)
│   └── {slug}/          # 每个前任的独立目录
│       ├── memories/    # 原始素材与手动备注
│       ├── SKILL.md     # 最终生成的 AI Skill 文件
│       └── ...
├── .env                 # 配置文件 (API Key，需手动创建，不上传)
└── requirements.txt     # Python 依赖
```

---

## 隐私保护

- **全本地化存储**：所有聊天记录解析结果、生成的 Persona 和 Memory 文件均存储在本地 `exes/` 目录。
- **数据不留存**：.gitignore 已默认忽略 `exes/` 和 `.env`，确保你的私密数据不会被上传到 GitHub。
- **最小化上传**：仅在提炼阶段将脱敏后的文本发送给 LLM API，图片本身绝不上传。

---

## 管理命令 (仅限插件版)

| 命令 | 说明 |
|------|------|
| `/list-exes` | 列出所有已生成的前任 |
| `/{slug}` | 开始对话（像 ta 一样跟你聊天） |
| `/delete-ex {slug}` | 删除数据 |
| `/let-go {slug}` | 彻底放下（删除并告别） |

---

## 开源协议
MIT License. 仅供学习与情感疗愈使用。
