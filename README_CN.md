# Paper Audit · 论文自查

[English](README.md) · [索引模板](examples/Published_Papers/information.md) · [MIT 许可证](LICENSE)

用 PDF 和可选的 GitHub 仓库链接检查已发表论文，无需 LaTeX 源码。脚本先定位可能重复的数据，Codex 再结合原页、文献和代码核对证据。

## 安装

准备 Git 和 Codex 能调用的 Python 3.11 或 3.12。建议先激活虚拟环境。以下命令适用于首次安装，若自定义了 CODEX_HOME，请将仓库放在该目录的 skills 子目录。

**Windows · PowerShell**
```powershell
$skill = "$HOME/.codex/skills/paper-audit"
git clone https://github.com/jiangqy/paper-audit.git $skill
python -m pip install -r "$skill/requirements.txt"
```

**macOS / Linux**
```bash
skill="$HOME/.codex/skills/paper-audit"
git clone https://github.com/jiangqy/paper-audit.git "$skill"
python -m pip install -r "$skill/requirements.txt"
```

安装后新建 Codex 会话，未识别时重启 Codex。已通过 Git 安装的用户可在仓库内运行 `git pull --ff-only`，再安装更新后的依赖。

## 整理论文并开始检查

在仓库外建立 Published_Papers 文件夹，直接放入 PDF。复制 [information.md 模板](examples/Published_Papers/information.md) 到该目录，按实际文件修改条目。示例不附论文原件。建议使用完整文件名和仓库根地址，没有代码填 N/A。也可使用列表格式。

```markdown
- IJCAI15_SGH.pdf, https://github.com/jiangqy/SGH-IJCAI2015
- Example.pdf, N/A
```

有索引时，脚本列出并跳过未登记的 PDF。无索引时，扫描顶层全部 PDF。在 Codex 中打开论文文件夹，任选一条指令。

```text
$paper-audit 全面检查当前目录的论文，生成中文报告。
$paper-audit 对照发表时的代码，检查 IJCAI15_SGH 的实验设置。
$paper-audit 按数据集、划分、K 和码长分组，跨论文核对 MAP。
$paper-audit 增量检查新增或变化的论文，并与历史结果比较。
```

Codex 根据可用工具和来源核对引用、基线、图片、公式和仓库历史。默认生成中文报告。汇总见 `reports/Summary.md`，单篇见 `reports/<论文主名>/Audit.md`，跨篇见 `reports/Cross_Paper_Audit/Audit.md`。

## 只运行本地初筛

在仓库根目录执行，将 Published_Papers 换成论文目录的实际路径。

```sh
python scripts/scan.py "Published_Papers"
python scripts/scan.py "Published_Papers" --paper IJCAI15_SGH
python scripts/scan.py "Published_Papers" --incremental
```

脚本通过 pdfplumber 提取文字和表格。如果两行各有至少三个小数，且完整小数序列相同，就列为候选。相同基线也可能合法复用。脚本本身不下载代码、不核验引用，也不会生成完整审查报告。

论文目录下的 `cache/paper-audit/Screening.md` 给出 PDF 页码和提取文本行号。`scan.json` 记录索引提示、提取错误和缓存路径。每次运行会更新这两份摘要。增量模式按 PDF 内容和仓库链接复用页面缓存。即使命令正常退出，也要查看单篇错误。扫描件、双栏排版和舍入差异需回到原页复核。

## 隐私与结论边界

论文、提取文字和报告应妥善保管。本地初筛可离线运行。Codex 审查可能通过所配置的模型处理材料并访问公开来源，敏感材料请先确认单位规定。异常需人工复核，仅凭公开代码无法确认历史实验实际运行情况或认定学术不端。

## 开发与测试

测试临时生成模拟 PDF，无需真实论文或 GitHub 凭据。GitHub Actions 配置覆盖 Windows、Linux 和 Python 3.11、3.12。

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```
