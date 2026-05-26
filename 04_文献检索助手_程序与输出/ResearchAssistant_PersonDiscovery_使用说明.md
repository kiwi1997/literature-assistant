# Research Assistant：Person Discovery 使用说明

## 功能

现在 `literature_assistant.py` 支持人物发现功能，可以：

- 输入研究方向，自动排序相关领域人物；
- 为每个关键人物生成独立 Markdown 档案；
- 在档案中列出代表作、研究贡献、与你课题的关系；
- 从本地文献库中匹配相关文件作为证据；
- 输出总索引 `person_discovery.md` 和结构化数据 `persons_index.json`。

## 推荐运行命令

在当前文件夹运行：

```powershell
py .\literature_assistant.py --root . --out literature_assistant_output --persons --person-query "视觉皮层功能组织 V1 V2 V4 光遗传 视觉脑机接口 shape color optogenetic visual cortex" --top-people 18
```

如果要扫描整个实验室目录，可以运行：

```powershell
py .\literature_assistant.py --root "C:\Users\wqh\Desktop\20250101 临港实验室" --out "5组会文献阅读\literature_assistant_output" --persons --person-query "V1 V2 V4 visual cortex optogenetic BCI shape color motion" --top-people 20
```

## 输出位置

- `literature_assistant_output/person_discovery.md`：人物发现总览。
- `literature_assistant_output/persons/`：每个人物的独立档案。
- `literature_assistant_output/persons_index.json`：可供后续网页/GUI 调用的结构化索引。
- `literature_assistant_output/review.md`：原有文献综述输出。
- `literature_assistant_output/library.json`：原有文献库结构化输出。

## 当前内置人物库

目前已内置这些方向的人物：

- 视觉皮层表征：David Hubel、Torsten Wiesel、Anna Wang Roe、Bevil Conway。
- 视觉脑机接口：Pieter Roelfsema、Michael Beauchamp、Daniel Yoshor、Eduardo Fernández、Peter Schiller。
- 光遗传/光学接口：Karl Deisseroth、Ed Boyden、Botond Roska、José-Alain Sahel、Hao Li。
- 计算模型与 AI：Jack Gallant、Kendrick Kay、James DiCarlo、Daniel Yamins、Eero Simoncelli。

## 后续升级方向

- 增加联网检索：Crossref、PubMed、Semantic Scholar。
- 自动补 DOI、年份、期刊和 PDF 链接。
- 根据人物档案自动生成 PPT 学术谱系图。
- 在前端加入搜索框，实现类似“输入研究方向 → 自动发现领域人物”的交互界面。

