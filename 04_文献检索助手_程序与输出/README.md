# Literature Assistant

本项目是一个本地文献管理助手，用于扫描当前目录中的文献和笔记，自动生成：

- 同类文献主题归类
- 每篇文献的主要内容摘要
- 方法标签、关键词和相近文献
- 可直接用于 literature review 的中文结构草案
- Zotero 导出文件的元数据读取

## 快速开始

在项目目录运行：

```powershell
py -m pip install -r requirements.txt
py literature_assistant.py
```

输出会生成在：

```text
literature_assistant_output/review.md
literature_assistant_output/library.json
```

## 和 Zotero 配合

推荐使用“导出文件联动”，不直接修改 Zotero 数据库。

1. 在 Zotero 中选中文献或 collection。
2. 右键选择 `Export Items...`，或使用 `File > Export Library...`。
3. 格式选择 `BibTeX`、`RIS` 或 `CSL JSON`。
4. 勾选 notes/abstract（如果 Zotero 当前版本提供该选项）。
5. 把导出的 `.bib`、`.ris` 或 `.json` 放到本项目目录。
6. 重新运行：

```powershell
py literature_assistant.py
```

脚本会读取题名、作者、年份、期刊、DOI、摘要和关键词，并把它们纳入归类与 review。

## Git 同步建议

Git 仓库只同步代码和说明文档，不同步大文件文献库。推荐分工：

- Git：同步 `literature_assistant.py`、`README.md`、`requirements.txt`、`.gitignore`
- Zotero：同步文献条目、标签、笔记、PDF 附件
- 云盘：同步特别大的实验材料、PPT、图片导出或中间结果

另一台电脑首次使用：

```powershell
git clone <你的仓库地址>
cd <仓库目录>
py -m pip install -r requirements.txt
py literature_assistant.py
```

## 常用命令

扫描当前目录：

```powershell
py literature_assistant.py
```

指定扫描目录和输出目录：

```powershell
py literature_assistant.py --root "D:\ZoteroExport" --out "review_output"
```

## 当前能力边界

- 摘要和分类是离线规则版，适合快速整理和初筛。
- PDF 文本质量依赖 PDF 本身是否可复制文字；扫描版 PDF 需要 OCR 后效果更好。
- 后续可以接入本地大模型或 OpenAI API，把“规则摘要”升级为“精读式 review”。
