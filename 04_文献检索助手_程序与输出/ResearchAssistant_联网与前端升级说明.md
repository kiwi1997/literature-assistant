# Research Assistant 联网与前端升级说明

这次升级把原来的本地文献整理脚本扩展成一个更像“人物发现引擎”的版本，保留本地扫描能力，同时新增联网元数据、自动 PPT 和网页交互界面。

## 新增文件

- `research_assistant_plus.py`：联网检索与人物谱系生成主程序。
- `research_assistant_web.py`：本地网页前端，提供“输入研究方向 -> 自动发现人物”的搜索框。
- `literature_assistant_output_plus/`：命令行版本默认输出目录。
- `literature_assistant_web_output/`：网页版本默认输出目录。

## 已实现功能

1. 联网检索
   - Crossref：补 DOI、期刊、年份、引用相关元数据。
   - PubMed：补 PMID、DOI、期刊、年份；如果有 PMCID，会尝试给出 PMC PDF 链接。
   - Semantic Scholar：补 DOI、年份、期刊/会议、作者、开放获取 PDF 链接、引用数。

2. 自动补全文献元数据
   - 对人物代表作进行标题检索。
   - 对“人物名 + 研究方向”进行主题检索。
   - 合并重复结果，优先用 DOI 去重，没有 DOI 时用标题去重。

3. 人物档案输出
   - `person_discovery_plus.md`：人物总览。
   - `person_discovery_plus.json`：结构化数据，方便后续接数据库或前端。
   - `persons_plus/*.md`：每位学者的独立档案，包括代表作、DOI、年份、期刊、PDF 链接、本地证据。

4. 自动生成 PPT 学术谱系图
   - `person_academic_lineage_auto.pptx`
   - 包含人物谱系、代表文献时间轴、课题定位和后续实验路线。

5. 本地前端
   - 提供搜索框、人物数量设置、是否联网、是否生成 PPT。
   - 输出人物卡片、代表文献表格、DOI/PDF 链接和生成文件路径。

## 命令行用法

离线生成：

```powershell
py .\research_assistant_plus.py --root . --out literature_assistant_output_plus --query "V1 V2 V4 visual cortex optogenetic BCI shape color motion" --top-people 12 --ppt
```

联网补全：

```powershell
py .\research_assistant_plus.py --root . --out literature_assistant_output_plus --query "V1 V2 V4 visual cortex optogenetic BCI shape color motion" --top-people 12 --online --source-limit 3 --ppt
```

启动网页：

```powershell
py .\research_assistant_web.py --root . --out literature_assistant_web_output --port 8765
```

然后打开：

```text
http://127.0.0.1:8765
```

## 建议的环境变量

这些不是必须的，但能让 API 更稳定。

```powershell
$env:CROSSREF_MAILTO="你的邮箱"
$env:NCBI_EMAIL="你的邮箱"
$env:NCBI_API_KEY="你的 NCBI API key"
$env:SEMANTIC_SCHOLAR_API_KEY="你的 Semantic Scholar API key"
```

没有 API key 时也可以运行，只是 Semantic Scholar 和 NCBI 可能更容易限流。

## 后续可继续升级

- 把 `person_discovery_plus.json` 接入 SQLite，形成可长期维护的人物/论文数据库。
- 增加合作网络图：人物之间共同作者、共同主题、共同方法。
- 增加“按课题自动推荐实验范式”：例如 shape、color、motion、V1/V2/V4、optogenetic stimulation。
- 增加“自动组会 PPT 模式”：输入一个主题，输出 8-12 页完整中文汇报 PPT。
