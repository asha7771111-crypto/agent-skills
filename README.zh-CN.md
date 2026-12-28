# 🧩 agent-skills

**一套真正“带可执行脚本”的实用 Agent Skills 合集（`SKILL.md` + 零依赖 Python 工具脚本），兼容 Claude Code、OpenAI Codex CLI、Cursor、Antigravity 与 Gemini CLI。**

[English](./README.md) · [简体中文](./README.zh-CN.md)

![agent-skills 终端演示](./assets/demo.svg)

---

## 为什么做这套 Skills？

市面上很多 Skill 只是纯文字提示词，Agent 经常靠猜而不做真实校验。这个仓库里的**每一个 Skill** 都配套了**零外部依赖、带单元测试的 Python 可执行脚本**，让 Agent 真正用工具跑出确定性结果：

| Skill 名称 | 内置可执行脚本 | 解决什么高频痛点 |
| --- | --- | --- |
| **[`repo-launch-kit`](./skills/repo-launch-kit/SKILL.md)** | [`audit_repo.py`](./skills/repo-launch-kit/scripts/audit_repo.py) | 开源项目发布前一键体检（0–100 分：README、快速上手命令、演示图、LICENSE、测试、硬编码密钥扫描，支持 `--ignore-tests`），并生成符合 V2EX / 掘金 / Show HN / Reddit / X 语境的首发帖。 |
| **[`mcp-server-scaffold`](./skills/mcp-server-scaffold/SKILL.md)** | [`smoke_test_mcp.py`](./skills/mcp-server-scaffold/scripts/smoke_test_mcp.py) | 零依赖构建并实测任意 stdio MCP Server：脚本自动执行 JSON-RPC 2.0 `initialize`、`tools/list` Schema 校验与可选的 `tools/call` 冒烟测试。 |
| **[`pr-review-responder`](./skills/pr-review-responder/SKILL.md)** | [`triage_reviews.py`](./skills/pr-review-responder/scripts/triage_reviews.py) | 把 GitHub PR Review 评论（`gh api` / `gh pr view`）自动过滤机器人噪音、按优先级分级（`blocker` / `change-request` / `question` / `nit`），生成待办清单与逐条回复表。 |
| **[`readme-svg-banner`](./skills/readme-svg-banner/SKILL.md)** | [`generate_banner.py`](./skills/readme-svg-banner/scripts/generate_banner.py) | 一行命令生成高颜值、轻量级深色终端风 README 首屏 SVG 演示图（`assets/demo.svg`），告别笨重 GIF 与手动做图。 |
| **[`changelog-release-notes`](./skills/changelog-release-notes/SKILL.md)** | [`build_release_notes.py`](./skills/changelog-release-notes/scripts/build_release_notes.py) | 自动解析 `git log` 里的 Conventional Commits，一键生成规范的 Keep-a-Changelog 与 GitHub Release 发版说明。 |
| **[`visual-prompt-pipeline`](./skills/visual-prompt-pipeline/SKILL.md)** | [`validate_prompt_pack.py`](./skills/visual-prompt-pipeline/scripts/validate_prompt_pack.py) | 商业 AI 视觉多阶段一致性出图（电商 4 阶段、电影感广告静帧、角色 IP → 3D 潮玩手办），脚本自动校验镜头/光影/画幅比例/去文字护栏并拦截空洞水词。 |
| **[`explainer-video-storyboard`](./skills/explainer-video-storyboard/SKILL.md)** | [`pacing_check.py`](./skills/explainer-video-storyboard/scripts/pacing_check.py) | 商业/科普解说视频分镜与节奏计算：把中英文口播稿自动转成适配 **Remotion** 的帧级 `storyboard.json`（30fps/60fps），自动揪出超过 12 秒不换画面的长口播和过密屏幕字。 |
| **[`remotion-chart-scene`](./skills/remotion-chart-scene/SKILL.md)** | [`generate_chart_scene.py`](./skills/remotion-chart-scene/scripts/generate_chart_scene.py) | 零图表库依赖生成 16:9 **Remotion** 商业/经济数据动画条形图场景（`.tsx`），支持 `spring()` 动效与单条高亮，适合商业科普视频工厂直接出片。 |

---

## 一键安装

```bash
npx skills add asha7771111-crypto/agent-skills
```

或手动复制任意 `skills/<skill-name>` 到你的 Agent 技能目录（如 `~/.claude/skills/`、`~/.codex/skills/`、`~/.gemini/config/skills/`）。

## 运行测试（零依赖）

```bash
python3 -m unittest discover -s tests -v
```

## 开源协议

[MIT](./LICENSE)
