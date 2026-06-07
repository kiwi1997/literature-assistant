# Research Assistant User Manual

中文完整手册见：

```text
04_文献检索助手_程序与输出/ResearchAssistant_用户使用手册_20260607.md
```

Quick start on Windows:

```powershell
git clone https://github.com/kiwi1997/literature-assistant.git
cd literature-assistant
py -m pip install -r ".\04_文献检索助手_程序与输出\requirements.txt"
cd ".\04_文献检索助手_程序与输出"
py .\research_assistant_web.py --root ".." --out ".\literature_assistant_web_output" --port 8765
```

Then open:

```text
http://127.0.0.1:8765
```

To include Zotero PDFs on this computer:

```powershell
py .\research_assistant_web.py --root ".." --extra-root "C:\Users\wqh\Zotero\storage" --out ".\literature_assistant_web_output" --port 8765
```

Or double-click:

```text
04_文献检索助手_程序与输出\start_research_assistant_with_zotero.bat
```

The GitHub-friendly literature library is in:

```text
docs/literature_library/
```

Key files:

- `literature_library_current.csv`
- `literature_library_current.md`
- `new_image_literature_20260607.csv`
