# Research Assistant 用户使用手册

更新时间：2026-06-07

这个文献助手现在建议按“代码和轻量文献库上 GitHub，PDF/JPG/PPT 原件留在本地或云盘”的方式使用。这样另一台电脑可以快速 clone 仓库，先拿到工具、CSV 文献库和说明文档；大体积文献原件再按需要从 Zotero、云盘或实验室电脑复制。

## 1. 当前固定入口

文献助手主程序在：

```text
04_文献检索助手_程序与输出\
```

最简单启动方式是双击：

```text
04_文献检索助手_程序与输出\start_research_assistant.bat
```

启动后浏览器打开：

```text
http://127.0.0.1:8765
```

这个脚本会自动把扫描根目录设为整个仓库，也就是 `5组会文献阅读` 文件夹。

如果要同时检索 Zotero 里的 PDF，双击：

```text
04_文献检索助手_程序与输出\start_research_assistant_with_zotero.bat
```

这个脚本会额外扫描：

```text
C:\Users\wqh\Zotero\storage
```

注意：Zotero 里 PDF 很多时，第一次搜索会慢一些。你的当前 Zotero storage 中大约有 900 多个 PDF。

## 2. 命令行启动

如果双击没有反应，可以用 PowerShell：

```powershell
cd "C:\Users\wqh\Desktop\20250101 临港实验室\5组会文献阅读\04_文献检索助手_程序与输出"
py .\research_assistant_web.py --root ".." --out ".\literature_assistant_web_output" --port 8765
```

然后打开：

```text
http://127.0.0.1:8765
```

如果 8765 端口被占用，换一个端口：

```powershell
py .\research_assistant_web.py --root ".." --out ".\literature_assistant_web_output" --port 8877
```

浏览器打开：

```text
http://127.0.0.1:8877
```

如果命令行也要同时扫描 Zotero PDF：

```powershell
py .\research_assistant_web.py --root ".." --extra-root "C:\Users\wqh\Zotero\storage" --out ".\literature_assistant_web_output" --port 8765
```

## 3. 扫描另一台电脑上的科研数据

假设另一台电脑的主要数据在：

```text
E:\LabData\VisualCortexProject
```

运行：

```powershell
cd "D:\literature-assistant\04_文献检索助手_程序与输出"
py .\research_assistant_web.py --root "E:\LabData\VisualCortexProject" --out ".\literature_assistant_web_output" --port 8765
```

这样网页助手会扫描另一台电脑自己的数据目录，而不是依赖这台电脑的本地路径。

## 4. 生成领域人物和学术谱系 PPT

离线版：

```powershell
cd "D:\literature-assistant\04_文献检索助手_程序与输出"
py .\research_assistant_plus.py --root ".." --out ".\literature_assistant_output_plus" --query "V1 V2 V4 visual cortex optogenetic BCI shape color motion color vision" --top-people 12 --ppt
```

联网补 DOI、年份、期刊、PDF 链接：

```powershell
$env:CROSSREF_MAILTO="你的邮箱"
$env:NCBI_EMAIL="你的邮箱"
py .\research_assistant_plus.py --root ".." --out ".\literature_assistant_output_plus" --query "V1 V2 V4 visual cortex optogenetic BCI shape color motion color vision" --top-people 12 --online --source-limit 2 --title-limit 1 --ppt
```

输出位置：

```text
04_文献检索助手_程序与输出\literature_assistant_output_plus\
```

常见文件：

```text
person_discovery_plus.md
person_discovery_plus.json
person_academic_lineage_auto.pptx
persons_plus\
```

## 5. GitHub 文献库位置

已经整理成适合 GitHub 同步的轻量文献库：

```text
docs\literature_library\literature_library_current.csv
docs\literature_library\literature_library_current.md
docs\literature_library\new_image_literature_20260607.csv
```

其中：

- `literature_library_current.csv`：当前整合后的总文献库。
- `literature_library_current.md`：按主题浏览的 Markdown 版本。
- `new_image_literature_20260607.csv`：这次 40 张 JPG 截图的逐图识别状态。

## 6. 在另一台电脑上访问

第一次使用：

```powershell
git clone https://github.com/kiwi1997/literature-assistant.git
cd literature-assistant
py -m pip install -r ".\04_文献检索助手_程序与输出\requirements.txt"
```

然后启动：

```powershell
cd ".\04_文献检索助手_程序与输出"
py .\research_assistant_web.py --root ".." --out ".\literature_assistant_web_output" --port 8765
```

以后只需要：

```powershell
git pull
```

就能同步最新代码、手册和 CSV 文献库。

## 7. 常见问题

如果 `py` 无法识别，把命令里的 `py` 改成 `python`。

如果网页打不开，先看 PowerShell 窗口有没有报错；如果只是端口占用，换成 `8877` 或 `8899`。

如果 PDF 提取结果很差，多半是扫描版 PDF，需要 OCR；目前助手对可复制文本的 PDF 效果最好。

如果路径变化，优先改 `--root` 后面的路径；程序文件本身不需要跟着数据移动。
