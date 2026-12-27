<div align="center">

# RepoSift

**只把真正相关的仓库上下文交给 AI 编程助手。**

[English](README.md) · [路线图](ROADMAP.md) · [参与贡献](CONTRIBUTING.md)

</div>

RepoSift 是一个本地优先的小型 CLI。它根据任务描述筛选和排序代码文件，在近似 token 预算内生成 Markdown 或 JSON 上下文包，并在输出前跳过敏感文件、遮盖常见密钥。

它没有运行时依赖，也不会把数据发送到网络。

## 30 秒上手

需要 Python 3.10 或更高版本。

```bash
pipx install "git+https://github.com/alc1995121-lang/reposift.git#subdirectory=reposift"
reposift . --query "修复 OAuth refresh token 并发问题" --budget 12000 -o context.md
```

发布到 PyPI 后，可使用 `pipx install reposift`。开发环境可从源码安装：

```bash
git clone https://github.com/alc1995121-lang/reposift.git
cd reposift/reposift
python -m pip install -e .
reposift . -q "增加 JSON 输出" -o context.md
```

检查生成的 `context.md`，然后把它交给你正在使用的 AI 编程助手。
请把输出写到仓库目录外，或把它加入忽略规则，避免旧的上下文包在下一次扫描时成为输入。

## 主要能力

- 根据任务关键词对路径和文件内容进行可解释排序，中文查询按双字词组匹配；
- 在近似 token 预算内选择和截断内容；
- Git 仓库中自动遵守 `.gitignore`；
- 跳过二进制、私钥、`.env`、依赖和构建目录；
- 遮盖常见 OpenAI、GitHub、AWS、Slack、JWT、Bearer token、PEM 私钥、密码和 secret 格式；
- 输出 Markdown 或结构化 JSON，结果稳定、方便审查。

## 常用命令

```bash
# 生成 8000 token 左右的上下文
reposift . -q "定位支付回调重复处理" -o context.md

# 给自动化流程生成 JSON
reposift . -q "检查权限边界" -f json -o context.json

# 限制最多选择 12 个文件
reposift . -q "发布流程" -b 4000 --max-files 12
```

## 安全边界

密钥遮盖只是最后一道防线，并不等同于专业密钥扫描。把生成文件交给第三方服务前，请先人工检查。token 数量采用 UTF-8 字节估算，会与具体模型的 tokenizer 存在差异。

## 项目状态

RepoSift 当前为 alpha 版本，重点是打磨可靠的本地上下文选择。后续计划见 [ROADMAP.md](ROADMAP.md)，贡献方式见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

[MIT](LICENSE)
