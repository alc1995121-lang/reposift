# 论坛发布稿

发布前将 `YOUR_GITHUB_USERNAME` 替换为真实 GitHub 用户名，并确保仓库已经公开。不要把“点赞/Star”当作唯一诉求；发帖重点应是获得真实使用反馈、问题报告和贡献。

## 标题

```text
开源发布：RepoSift - 为 AI 编程助手生成可审查、可控预算的仓库上下文
```

## 正文

```markdown
大家好，我发布了 **[RepoSift](https://github.com/YOUR_GITHUB_USERNAME/reposift)**：一个本地优先、零运行时依赖的 Python CLI，用来把“仓库 + 当前任务”整理成小而可审查的上下文包，供 Codex、CLI Agent 或其他 AI 编程助手使用。

它解决的不是“把整个代码库丢给模型”，而是让维护者先得到一份透明的选择结果：

```bash
reposift . -q "修复 OAuth refresh token 并发问题" --budget 12000 -o context.md
```

RepoSift 会：

- 根据任务关键词对路径和文件内容排序；
- 在近似 token 预算内选取和截断文件；
- 自动遵守 `.gitignore`，跳过二进制、`.env`、私钥、常见构建目录和仓库外符号链接；
- 遮盖常见 OpenAI、GitHub、AWS、密码、secret 和 token 格式；
- 输出 Markdown 或 JSON，并说明每个文件为什么被选中；
- 不发网络请求，核心没有运行时依赖。

项目刚发布，目前最需要的是实际维护场景的反馈：例如 issue 分类、PR 评审、发布准备或跨模块缺陷定位。欢迎试用后提交一个最小可复现的 issue，或分享你觉得上下文选择失准的场景。生成的上下文可能包含私有代码，请在提交给第三方服务前先人工审查。

仓库地址：<https://github.com/YOUR_GITHUB_USERNAME/reposift>

路线图和贡献方式都在 README 中。感谢大家的使用反馈和代码审阅。
```

## 英文版标题

```text
Show HN: RepoSift - reviewable, budgeted repository context for AI coding agents
```

## 英文版正文

```markdown
I built **[RepoSift](https://github.com/YOUR_GITHUB_USERNAME/reposift)**, a local-first, zero-runtime-dependency Python CLI that turns a repository plus a task into a compact, reviewable context bundle for AI coding agents.

```bash
reposift . -q "fix OAuth refresh token race" --budget 12000 -o context.md
```

It ranks paths and file contents against the task, keeps the result within an approximate token budget, honors `.gitignore` when Git is available, skips common sensitive paths and binaries, redacts common secret patterns, and produces Markdown or JSON with an explanation of every selected file. It makes no network requests.

I would value feedback from maintainers who use agents for issue triage, PR review, release preparation, or cross-module debugging. In particular, I am looking for public, minimal reproductions where the current lexical ranking selects the wrong context. Please review generated bundles before sharing them with third-party services.

Repository: <https://github.com/YOUR_GITHUB_USERNAME/reposift>
```

## 发布节奏

1. GitHub 发布：建立首个 `v0.1.0` Release，README 加入 20-60 秒终端演示 GIF 或短视频。
2. 开发者论坛：按上文发布，并在回复中给出固定版本、测试命令和路线图链接。
3. 技术社区：根据每个社区的发帖规则调整标题和正文，回答具体使用问题；不跨社区重复刷屏。
4. 维护跟进：把真实反馈转为公开 issue，合并贡献时引用 issue，定期发布 changelog。
5. 申请：累积可核验的实际采用和维护记录后，使用 `APPLICATION.zh-CN.md` 填写官方表单。
