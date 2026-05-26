# Research Assistant 迁移部署指南

目标：把这台电脑上的文献助手迁移到另一台电脑，同时让它能扫描另一台电脑上的主要科研数据。

## 一、推荐方案

最推荐做法是：**助手和数据分开迁移**。

- 助手：打包成 `ResearchAssistant_Portable.zip`，拷到另一台电脑。
- 科研数据：保留在另一台电脑原来的文件夹里。
- 运行时：用 `--root` 指向另一台电脑的数据目录。

这样最干净，因为你的主要数据本来就在另一台电脑上，不需要重复复制几十 GB 的 PDF、PPT、CSV 或实验文件。

## 二、在当前电脑打包

在当前目录打开 PowerShell：

```powershell
cd "C:\Users\wqh\Desktop\20250101 临港实验室\5组会文献阅读"
.\package_research_assistant.ps1
```

会生成：

```text
ResearchAssistant_Portable\
ResearchAssistant_Portable.zip
```

如果你也想把当前文件夹里的 PDF、PPT、CSV、Markdown 等文献一起打包：

```powershell
.\package_research_assistant.ps1 -IncludeLiterature
```

注意：如果文献很多，zip 会比较大。一般建议先只打包助手。

## 三、复制到另一台电脑

把 `ResearchAssistant_Portable.zip` 复制到另一台电脑，例如：

```text
D:\ResearchAssistant_Portable\
```

解压后目录大概是：

```text
D:\ResearchAssistant_Portable\
  literature_assistant.py
  research_assistant_plus.py
  research_assistant_web.py
  _vendor_pypdf\
  _vendor_pptx\
  start_research_assistant.bat
  run_example_offline.bat
```

## 四、另一台电脑需要准备什么

最低要求：

1. Windows
2. Python 3.9 或更高版本
3. PowerShell 或 CMD

检查 Python：

```powershell
py --version
```

如果 `py` 不能用，可以试：

```powershell
python --version
```

如果 Python 没装，安装 Python 后勾选 “Add Python to PATH”。

## 五、启动网页助手

在另一台电脑解压目录中双击：

```text
start_research_assistant.bat
```

或手动运行：

```powershell
cd "D:\ResearchAssistant_Portable"
py .\research_assistant_web.py --root . --out literature_assistant_web_output --port 8765
```

然后浏览器打开：

```text
http://127.0.0.1:8765
```

## 六、扫描另一台电脑上的科研数据

如果你的主要数据在：

```text
E:\LabData\VisualCortexProject
```

那就这样启动：

```powershell
cd "D:\ResearchAssistant_Portable"
py .\research_assistant_web.py --root "E:\LabData\VisualCortexProject" --out "D:\ResearchAssistant_Portable\literature_assistant_web_output" --port 8765
```

这样网页助手会扫描 `E:\LabData\VisualCortexProject` 里的 PDF、PPTX、Markdown、TXT、JSON、BibTeX、RIS 等文件。

## 七、命令行生成人物发现和 PPT

离线版本：

```powershell
py .\research_assistant_plus.py --root "E:\LabData\VisualCortexProject" --out "D:\ResearchAssistant_Portable\literature_assistant_output_plus" --query "V1 V2 V4 visual cortex optogenetic BCI shape color motion" --top-people 12 --ppt
```

联网补 DOI、年份、期刊和 PDF 链接：

```powershell
py .\research_assistant_plus.py --root "E:\LabData\VisualCortexProject" --out "D:\ResearchAssistant_Portable\literature_assistant_output_plus" --query "V1 V2 V4 visual cortex optogenetic BCI shape color motion" --top-people 12 --online --source-limit 2 --title-limit 1 --ppt
```

输出会在：

```text
D:\ResearchAssistant_Portable\literature_assistant_output_plus\
```

包括：

- `person_discovery_plus.md`
- `person_discovery_plus.json`
- `persons_plus\`
- `person_academic_lineage_auto.pptx`

## 八、联网检索建议

联网功能可以不配置 API key，但 Semantic Scholar 或 PubMed 可能限流。建议设置：

```powershell
$env:CROSSREF_MAILTO="你的邮箱"
$env:NCBI_EMAIL="你的邮箱"
$env:SEMANTIC_SCHOLAR_API_KEY="你的 Semantic Scholar API key"
```

如果只想先快速跑通，不要勾选“联网补全元数据”；等人物列表稳定后，再联网补 DOI 和 PDF。

## 九、常见问题

### 1. Python 找不到

把命令里的 `py` 改成 `python`：

```powershell
python .\research_assistant_web.py --root . --out literature_assistant_web_output --port 8765
```

### 2. 端口 8765 被占用

换一个端口：

```powershell
py .\research_assistant_web.py --root . --out literature_assistant_web_output --port 8877
```

然后打开：

```text
http://127.0.0.1:8877
```

### 3. PPT 生成失败

优先确认 `_vendor_pptx` 文件夹是否一起复制过去。这个文件夹里包含 `python-pptx` 相关依赖。

### 4. PDF 读取失败

优先确认 `_vendor_pypdf` 文件夹是否一起复制过去。扫描版 PDF 如果没有可复制文本，可能只能提取到很少内容，需要 OCR。

## 十、建议的最终目录结构

```text
D:\ResearchAssistant_Portable\
  literature_assistant.py
  research_assistant_plus.py
  research_assistant_web.py
  _vendor_pypdf\
  _vendor_pptx\
  start_research_assistant.bat
  run_example_offline.bat
  literature_assistant_web_output\
  literature_assistant_output_plus\

E:\LabData\VisualCortexProject\
  papers\
  ppt\
  data_notes\
  experiment_docs\
```

一句话：助手放在一个固定目录，科研数据放在原来的大目录；每次运行时用 `--root` 指向数据目录。
