#!/usr/bin/env python3
"""Research Assistant Plus: online literature metadata + person lineage PPT.

This module keeps the original offline `literature_assistant.py` as the local
document engine, then adds:

- Crossref, PubMed and Semantic Scholar metadata enrichment.
- DOI/year/venue/PDF-link filling for person representative works.
- Markdown/JSON person discovery outputs.
- A PPTX academic lineage map generated from discovered people.
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
VENDOR_PPTX = ROOT / "_vendor_pptx"
if VENDOR_PPTX.exists():
    sys.path.insert(0, str(VENDOR_PPTX))

import literature_assistant as local_engine


USER_AGENT = (
    "ResearchAssistantPlus/0.2 "
    "(local academic assistant; metadata enrichment; mailto:unknown@example.com)"
)


@dataclass
class PaperRecord:
    title: str
    year: str = ""
    venue: str = ""
    doi: str = ""
    url: str = ""
    pdf_url: str = ""
    authors: list[str] = field(default_factory=list)
    abstract: str = ""
    source: str = ""
    citation_count: int | None = None
    external_ids: dict[str, str] = field(default_factory=dict)

    def key(self) -> str:
        if self.doi:
            return "doi:" + self.doi.lower().strip()
        return "title:" + normalize_title(self.title)


def normalize_title(title: str) -> str:
    text = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", (title or "").lower())
    return " ".join(text.split())[:160]


def first_text(value: Any) -> str:
    if isinstance(value, list):
        for item in value:
            if isinstance(item, str) and item.strip():
                return item.strip()
    if isinstance(value, str):
        return value.strip()
    return ""


def year_from_parts(*values: Any) -> str:
    for value in values:
        if not value:
            continue
        if isinstance(value, dict):
            parts = value.get("date-parts") or []
            if parts and parts[0]:
                return str(parts[0][0])
        match = re.search(r"\b(19|20)\d{2}\b", str(value))
        if match:
            return match.group(0)
    return ""


def doi_url(doi: str) -> str:
    return f"https://doi.org/{doi}" if doi else ""


def fetch_json(url: str, timeout: int = 8, extra_headers: dict[str, str] | None = None) -> dict[str, Any]:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    headers.update(extra_headers or {})
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8", errors="replace"))


def safe_query(params: dict[str, Any]) -> str:
    return urllib.parse.urlencode({k: v for k, v in params.items() if v not in ("", None)})


def search_crossref(query: str, limit: int = 5) -> tuple[list[PaperRecord], list[str]]:
    errors: list[str] = []
    mailto = os.environ.get("CROSSREF_MAILTO", "").strip()
    params = {
        "query.bibliographic": query,
        "rows": max(1, min(limit, 20)),
        "select": "DOI,title,container-title,published-print,published-online,issued,URL,author,link,is-referenced-by-count",
    }
    if mailto:
        params["mailto"] = mailto
    url = "https://api.crossref.org/v1/works?" + safe_query(params)
    try:
        data = fetch_json(url)
    except Exception as exc:
        return [], [f"Crossref failed for '{query}': {exc}"]

    records: list[PaperRecord] = []
    for item in data.get("message", {}).get("items", []):
        title = first_text(item.get("title"))
        if not title:
            continue
        doi = str(item.get("DOI") or "").strip()
        pdf_url = ""
        for link in item.get("link", []) or []:
            if "pdf" in str(link.get("content-type", "")).lower():
                pdf_url = link.get("URL", "")
                break
        authors = []
        for author in item.get("author", [])[:8]:
            name = " ".join(
                part for part in [author.get("given", ""), author.get("family", "")] if part
            ).strip()
            if name:
                authors.append(name)
        records.append(
            PaperRecord(
                title=title,
                year=year_from_parts(item.get("published-print"), item.get("published-online"), item.get("issued")),
                venue=first_text(item.get("container-title")),
                doi=doi,
                url=item.get("URL") or doi_url(doi),
                pdf_url=pdf_url,
                authors=authors,
                source="Crossref",
                citation_count=item.get("is-referenced-by-count"),
            )
        )
    return records, errors


def search_semantic_scholar(query: str, limit: int = 5) -> tuple[list[PaperRecord], list[str]]:
    params = {
        "query": query,
        "limit": max(1, min(limit, 20)),
        "fields": ",".join(
            [
                "title",
                "year",
                "venue",
                "authors",
                "abstract",
                "url",
                "externalIds",
                "openAccessPdf",
                "citationCount",
                "influentialCitationCount",
            ]
        ),
    }
    url = "https://api.semanticscholar.org/graph/v1/paper/search?" + safe_query(params)
    headers = {}
    api_key = os.environ.get("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    if api_key:
        headers["x-api-key"] = api_key
    try:
        data = fetch_json(url, extra_headers=headers)
    except Exception as exc:
        return [], [f"Semantic Scholar failed for '{query}': {exc}"]

    records: list[PaperRecord] = []
    for item in data.get("data", []) or []:
        title = item.get("title") or ""
        if not title:
            continue
        external_ids = {str(k): str(v) for k, v in (item.get("externalIds") or {}).items() if v}
        doi = external_ids.get("DOI", "")
        pdf_info = item.get("openAccessPdf") or {}
        records.append(
            PaperRecord(
                title=title,
                year=str(item.get("year") or ""),
                venue=item.get("venue") or "",
                doi=doi,
                url=item.get("url") or doi_url(doi),
                pdf_url=pdf_info.get("url") or "",
                authors=[a.get("name", "") for a in (item.get("authors") or [])[:8] if a.get("name")],
                abstract=item.get("abstract") or "",
                source="Semantic Scholar",
                citation_count=item.get("citationCount"),
                external_ids=external_ids,
            )
        )
    return records, []


def search_pubmed(query: str, limit: int = 5) -> tuple[list[PaperRecord], list[str]]:
    errors: list[str] = []
    params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json",
        "retmax": max(1, min(limit, 20)),
    }
    email = os.environ.get("NCBI_EMAIL", "").strip()
    api_key = os.environ.get("NCBI_API_KEY", "").strip()
    if email:
        params["email"] = email
    if api_key:
        params["api_key"] = api_key

    search_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + safe_query(params)
    try:
        search_data = fetch_json(search_url)
    except Exception as exc:
        return [], [f"PubMed ESearch failed for '{query}': {exc}"]
    ids = search_data.get("esearchresult", {}).get("idlist", [])
    if not ids:
        return [], []

    summary_params = {
        "db": "pubmed",
        "id": ",".join(ids),
        "retmode": "json",
    }
    if email:
        summary_params["email"] = email
    if api_key:
        summary_params["api_key"] = api_key
    summary_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?" + safe_query(summary_params)
    try:
        summary_data = fetch_json(summary_url)
    except Exception as exc:
        return [], [f"PubMed ESummary failed for '{query}': {exc}"]

    records: list[PaperRecord] = []
    result = summary_data.get("result", {})
    for pmid in result.get("uids", []):
        item = result.get(pmid, {})
        title = item.get("title") or ""
        if not title:
            continue
        doi = ""
        pmc = ""
        for article_id in item.get("articleids", []) or []:
            id_type = article_id.get("idtype")
            if id_type == "doi":
                doi = article_id.get("value", "")
            elif id_type == "pmc":
                pmc = article_id.get("value", "")
        records.append(
            PaperRecord(
                title=title.rstrip("."),
                year=year_from_parts(item.get("pubdate"), item.get("sortpubdate")),
                venue=item.get("fulljournalname") or item.get("source") or "",
                doi=doi,
                url=doi_url(doi) or f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                pdf_url=f"https://www.ncbi.nlm.nih.gov/pmc/articles/{pmc}/pdf/" if pmc else "",
                authors=[a.get("name", "") for a in (item.get("authors") or [])[:8] if a.get("name")],
                source="PubMed",
                external_ids={"PMID": str(pmid), **({"PMCID": pmc} if pmc else {})},
            )
        )
    return records, errors


def merge_records(records: list[PaperRecord]) -> list[PaperRecord]:
    merged: dict[str, PaperRecord] = {}
    for record in records:
        if not record.title:
            continue
        key = record.key()
        existing = merged.get(key)
        if not existing:
            merged[key] = record
            continue
        existing.year = existing.year or record.year
        existing.venue = existing.venue or record.venue
        existing.doi = existing.doi or record.doi
        existing.url = existing.url or record.url
        existing.pdf_url = existing.pdf_url or record.pdf_url
        existing.abstract = existing.abstract or record.abstract
        existing.authors = existing.authors or record.authors
        if record.citation_count is not None and (
            existing.citation_count is None or record.citation_count > existing.citation_count
        ):
            existing.citation_count = record.citation_count
        existing.external_ids.update(record.external_ids)
        sources = {s.strip() for s in existing.source.split("+") if s.strip()}
        sources.add(record.source)
        existing.source = "+".join(sorted(sources))
    return sorted(
        merged.values(),
        key=lambda r: (int(r.year) if r.year.isdigit() else 0, r.citation_count or 0, r.title),
        reverse=True,
    )


def search_all_sources(query: str, limit: int = 5, pause: float = 0.15) -> tuple[list[PaperRecord], list[str]]:
    all_records: list[PaperRecord] = []
    all_errors: list[str] = []
    for searcher in (search_semantic_scholar, search_crossref, search_pubmed):
        records, errors = searcher(query, limit=limit)
        all_records.extend(records)
        all_errors.extend(errors)
        time.sleep(pause)
    return merge_records(all_records), all_errors


def enrich_person_works(
    person: dict[str, Any],
    query: str,
    source_limit: int = 2,
    title_enrich_limit: int = 1,
) -> tuple[list[PaperRecord], list[str]]:
    records: list[PaperRecord] = []
    errors: list[str] = []
    broad_query = " ".join([person["name"], query or "visual cortex optogenetics neuroscience"]).strip()
    broad_records, broad_errors = search_all_sources(broad_query, limit=source_limit)
    records.extend(broad_records)
    errors.extend(broad_errors)

    for work in person.get("works", [])[:title_enrich_limit]:
        title = work.get("title", "")
        if not title:
            continue
        title_records, title_errors = search_all_sources(title, limit=2)
        if title_records:
            records.extend(title_records[:2])
        else:
            records.append(
                PaperRecord(
                    title=title,
                    year=work.get("year", ""),
                    venue=work.get("venue", ""),
                    doi=work.get("doi", ""),
                    url=doi_url(work.get("doi", "")),
                    source="local registry",
                )
            )
        errors.extend(title_errors)
    return merge_records(records), errors


def registry_records(person: dict[str, Any]) -> list[PaperRecord]:
    records = []
    for work in person.get("works", []):
        records.append(
            PaperRecord(
                title=work.get("title", ""),
                year=work.get("year", ""),
                venue=work.get("venue", ""),
                doi=work.get("doi", ""),
                url=doi_url(work.get("doi", "")),
                source="local registry",
            )
        )
    return records


def paper_to_json(record: PaperRecord) -> dict[str, Any]:
    return {
        "title": record.title,
        "year": record.year,
        "venue": record.venue,
        "doi": record.doi,
        "url": record.url,
        "pdf_url": record.pdf_url,
        "authors": record.authors,
        "abstract": record.abstract[:900],
        "source": record.source,
        "citation_count": record.citation_count,
        "external_ids": record.external_ids,
    }


def evidence_to_json(evidence: list[dict[str, str]]) -> list[dict[str, str]]:
    return sorted(evidence, key=lambda x: x.get("year", ""), reverse=True)


def discover_people(
    docs: list[Any],
    query: str,
    top_people: int,
    online: bool = False,
    source_limit: int = 2,
    title_enrich_limit: int = 1,
) -> tuple[list[dict[str, Any]], list[str]]:
    ranked = []
    for person in local_engine.PERSON_REGISTRY:
        score, evidence = local_engine.score_person(person, query, docs)
        ranked.append((score, person, evidence))
    ranked.sort(key=lambda item: (item[0], len(item[2]), item[1]["name"]), reverse=True)
    selected = ranked[:top_people]

    output: list[dict[str, Any]] = []
    errors: list[str] = []
    for score, person, evidence in selected:
        if online:
            records, person_errors = enrich_person_works(
                person,
                query,
                source_limit=source_limit,
                title_enrich_limit=title_enrich_limit,
            )
            errors.extend(person_errors)
        else:
            records = registry_records(person)
        output.append(
            {
                "name": person["name"],
                "score": score,
                "themes": person.get("themes", []),
                "why": person.get("why", ""),
                "project_angle": person.get("project_angle", ""),
                "evidence": evidence_to_json(evidence),
                "works": [paper_to_json(record) for record in records[:14]],
            }
        )
    return output, errors


def markdown_link(label: str, url: str) -> str:
    return f"[{label}]({url})" if url else label


def write_plus_outputs(result: dict[str, Any], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    persons_dir = out_dir / "persons_plus"
    persons_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "person_discovery_plus.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    lines = [
        "# Research Assistant Plus: Person Discovery",
        "",
        f"- 查询方向：{result['query'] or '未指定'}",
        f"- 本地文献数：{result['document_count']}",
        f"- 联网检索：{'开启' if result['online'] else '关闭'}",
        f"- 生成人物数：{len(result['people'])}",
        "",
    ]
    if result.get("errors"):
        lines.extend(["## 检索提示", ""])
        for err in result["errors"][:20]:
            lines.append(f"- {err}")
        lines.append("")

    lines.extend(["## 人物总览", ""])
    for idx, person in enumerate(result["people"], 1):
        slug = local_engine.safe_slug(person["name"])
        profile_path = persons_dir / f"{slug}.md"
        lines.append(f"### {idx}. {person['name']}（score={person['score']}）")
        lines.append(f"- 档案：`{profile_path}`")
        lines.append(f"- 关键词：{' / '.join(person['themes'][:8])}")
        lines.append(f"- 为什么重要：{person['why']}")
        lines.append(f"- 与课题关系：{person['project_angle']}")
        top_works = person.get("works", [])[:3]
        if top_works:
            lines.append("- 代表文献：")
            for work in top_works:
                doi = markdown_link("DOI", f"https://doi.org/{work['doi']}") if work.get("doi") else "DOI 待补"
                pdf = markdown_link("PDF", work.get("pdf_url", "")) if work.get("pdf_url") else "PDF 待找"
                lines.append(
                    f"  - {work.get('year') or '年份待补'} | {work['title']} | "
                    f"{work.get('venue') or '期刊待补'} | {doi} | {pdf}"
                )
        lines.append("")

    (out_dir / "person_discovery_plus.md").write_text("\n".join(lines), encoding="utf-8")

    for person in result["people"]:
        slug = local_engine.safe_slug(person["name"])
        profile_lines = [
            f"# {person['name']}",
            "",
            "## 为什么重要",
            person["why"],
            "",
            "## 与当前课题的关系",
            person["project_angle"],
            "",
            "## 关键词",
            " / ".join(person["themes"]),
            "",
            "## 自动补全后的代表文献",
            "",
            "| Year | Title | Venue | DOI | PDF | Source |",
            "|---|---|---|---|---|---|",
        ]
        for work in person.get("works", []):
            doi = markdown_link(work.get("doi", "") or "待补", f"https://doi.org/{work.get('doi', '')}" if work.get("doi") else "")
            pdf = markdown_link("PDF", work.get("pdf_url", "")) if work.get("pdf_url") else "待找"
            title = work["title"].replace("|", "/")
            venue = (work.get("venue") or "待补").replace("|", "/")
            profile_lines.append(
                f"| {work.get('year') or '待补'} | {title} | {venue} | {doi} | {pdf} | {work.get('source') or ''} |"
            )
        profile_lines.extend(["", "## 本地文献证据", ""])
        if person.get("evidence"):
            for item in person["evidence"]:
                profile_lines.append(f"- {item.get('year') or '年份待核'} | {item['title']}")
                profile_lines.append(f"  - 文件：`{item.get('path')}`")
                profile_lines.append(f"  - 匹配原因：{item.get('reasons')}")
        else:
            profile_lines.append("- 本地文献库暂未直接匹配。")
        profile_lines.append("")
        (persons_dir / f"{slug}.md").write_text("\n".join(profile_lines), encoding="utf-8")


def assign_lane(person: dict[str, Any]) -> str:
    blob = " ".join(person.get("themes", []) + [person.get("why", ""), person.get("project_angle", "")]).lower()
    if any(k in blob for k in ["optogen", "opsin", "channelrhodopsin", "gene therapy", "chrmine"]):
        return "Optogenetics / optical interface"
    if any(k in blob for k in ["prosthesis", "brain-computer", "phosphene", "bci"]):
        return "Visual BCI / cortical writing"
    if any(k in blob for k in ["deep", "encoding", "decoding", "ai", "model", "diffusion", "natural image"]):
        return "Computational models / AI"
    return "Visual cortical representation"


def add_text(slide: Any, text: str, x: float, y: float, w: float, h: float, size: int = 16, bold: bool = False, color: tuple[int, int, int] = (30, 37, 48)) -> Any:
    from pptx.dml.color import RGBColor
    from pptx.util import Inches, Pt

    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    run = p.runs[0]
    run.font.name = "Microsoft YaHei"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*color)
    return box


def add_rect(slide: Any, text: str, x: float, y: float, w: float, h: float, fill: tuple[int, int, int], text_color: tuple[int, int, int] = (30, 37, 48), size: int = 11, bold: bool = True) -> Any:
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Inches, Pt

    shp = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = RGBColor(*fill)
    shp.line.color.rgb = RGBColor(210, 218, 228)
    tf = shp.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    run.font.name = "Microsoft YaHei"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*text_color)
    return shp


def make_person_lineage_ppt(result: dict[str, Any], out_path: Path) -> None:
    try:
        from pptx import Presentation
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
        from pptx.util import Inches, Pt
    except Exception as exc:
        raise RuntimeError(f"python-pptx is required for PPT generation: {exc}") from exc

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    bg = (247, 249, 252)
    ink = (28, 36, 48)
    muted = (88, 100, 118)
    colors = {
        "Visual cortical representation": (57, 104, 181),
        "Optogenetics / optical interface": (54, 145, 106),
        "Visual BCI / cortical writing": (210, 112, 47),
        "Computational models / AI": (126, 88, 176),
    }

    def background(slide: Any) -> None:
        rect = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        rect.fill.solid()
        rect.fill.fore_color.rgb = RGBColor(*bg)
        rect.line.fill.background()

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background(slide)
    add_text(slide, "Academic Lineage Map", 0.55, 0.35, 4.8, 0.35, size=13, bold=True, color=(46, 133, 150))
    add_text(slide, "视觉光遗传脑机接口：自动生成学术谱系图", 0.55, 0.78, 8.8, 0.55, size=27, bold=True, color=ink)
    add_text(slide, f"Query: {result['query']}", 0.58, 1.35, 11.6, 0.32, size=11, color=muted)

    lanes: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for person in result["people"]:
        lanes[assign_lane(person)].append(person)

    lane_order = [
        "Visual cortical representation",
        "Optogenetics / optical interface",
        "Visual BCI / cortical writing",
        "Computational models / AI",
    ]
    x_positions = [0.7, 3.85, 7.0, 10.15]
    for lane, x in zip(lane_order, x_positions):
        add_rect(slide, lane, x, 1.95, 2.55, 0.42, colors[lane], text_color=(255, 255, 255), size=9.5)
        for i, person in enumerate(lanes.get(lane, [])[:5]):
            y = 2.55 + i * 0.76
            summary = person["project_angle"][:54] + ("..." if len(person["project_angle"]) > 54 else "")
            add_rect(slide, f"{person['name']}\n{summary}", x, y, 2.55, 0.62, (255, 255, 255), text_color=ink, size=8.2, bold=False)

    add_rect(
        slide,
        "你的课题位置：用光刺激写入 V1/V2/V4 表征，记录下游网络活动，并用行为与解码模型验证是否形成可读出的视觉内容",
        1.05,
        6.35,
        11.2,
        0.55,
        (35, 54, 91),
        text_color=(255, 255, 255),
        size=12,
    )

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background(slide)
    add_text(slide, "Top People", 0.55, 0.38, 3.2, 0.35, size=13, bold=True, color=(46, 133, 150))
    add_text(slide, "人物发现排序：从本地文献证据到联网元数据", 0.55, 0.78, 8.5, 0.55, size=26, bold=True, color=ink)
    max_score = max([p["score"] for p in result["people"]] or [1])
    for i, person in enumerate(result["people"][:10]):
        y = 1.6 + i * 0.48
        add_text(slide, f"{i+1}. {person['name']}", 0.8, y, 2.4, 0.26, size=10, bold=True, color=ink)
        width = 6.6 * (person["score"] / max_score if max_score else 0.1)
        add_rect(slide, "", 3.15, y + 0.02, width, 0.22, (84, 142, 210), size=1)
        add_text(slide, f"{person['score']} | {len(person.get('works', []))} works", 10.05, y, 2.0, 0.26, size=9, color=muted)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background(slide)
    add_text(slide, "Representative Works", 0.55, 0.38, 3.2, 0.35, size=13, bold=True, color=(46, 133, 150))
    add_text(slide, "代表文献时间轴：自动补 DOI、年份、期刊和 PDF 链接", 0.55, 0.78, 9.6, 0.55, size=24, bold=True, color=ink)
    works = []
    for person in result["people"][:8]:
        for work in person.get("works", [])[:3]:
            works.append((work.get("year") or "", person["name"], work))
    works.sort(key=lambda item: item[0], reverse=True)
    for i, (year, name, work) in enumerate(works[:14]):
        y = 1.55 + i * 0.38
        add_rect(slide, year or "n/a", 0.75, y, 0.75, 0.24, (225, 235, 248), size=8.5)
        title = work["title"][:82] + ("..." if len(work["title"]) > 82 else "")
        doi_mark = "DOI" if work.get("doi") else "DOI?"
        pdf_mark = "PDF" if work.get("pdf_url") else "PDF?"
        add_text(slide, f"{name}: {title}", 1.7, y - 0.01, 8.2, 0.26, size=8.8, color=ink)
        add_text(slide, f"{work.get('venue') or 'venue?'} | {doi_mark} | {pdf_mark}", 10.0, y - 0.01, 2.7, 0.26, size=8, color=muted)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background(slide)
    add_text(slide, "Project Planning", 0.55, 0.38, 3.2, 0.35, size=13, bold=True, color=(46, 133, 150))
    add_text(slide, "把谱系图转成博士课题路线", 0.55, 0.78, 7.8, 0.55, size=26, bold=True, color=ink)
    cards = [
        ("表征定位", "先用视觉刺激定位 V1/V2/V4 中 shape、color、motion、curvature 等表征域。"),
        ("因果写入", "用 tuned optical stimulation 激活特定表征集群，比较随机刺激和视觉刺激条件。"),
        ("网络传播", "刺激 V1 或 V2 后记录 V4/下游响应，检验跨层级传播是否预测行为。"),
        ("AI 闭环", "用 encoding/decoding model 预测哪种光刺激最接近目标表征，再由行为实验验证。"),
    ]
    for i, (title, desc) in enumerate(cards):
        x = 0.85 + (i % 2) * 6.05
        y = 1.85 + (i // 2) * 1.75
        add_rect(slide, title, x, y, 2.0, 0.42, (35, 54, 91), text_color=(255, 255, 255), size=12)
        add_rect(slide, desc, x, y + 0.52, 5.25, 0.78, (255, 255, 255), text_color=ink, size=12, bold=False)
    add_rect(slide, "下一步：把人物档案、代表文献、实验范式和你们实验组已有数据连接成一个可迭代的课题地图。", 1.0, 6.1, 11.2, 0.55, (238, 244, 241), text_color=ink, size=13)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out_path)


def run_discovery(
    root: Path,
    out_dir: Path,
    query: str,
    top_people: int = 12,
    online: bool = False,
    source_limit: int = 2,
    title_enrich_limit: int = 1,
    make_ppt: bool = False,
    extra_roots: list[Path] | None = None,
) -> dict[str, Any]:
    root = root.resolve()
    out_dir = out_dir.resolve()
    scan_roots = [root]
    for extra_root in extra_roots or []:
        resolved = extra_root.resolve()
        if resolved.exists() and resolved not in scan_roots:
            scan_roots.append(resolved)

    docs = []
    seen_paths = set()
    for scan_root in scan_roots:
        for doc in local_engine.load_documents(scan_root):
            key = str(doc.path.resolve())
            if key in seen_paths:
                continue
            seen_paths.add(key)
            docs.append(doc)
    local_engine.analyze(docs, root)
    people, errors = discover_people(
        docs=docs,
        query=query,
        top_people=top_people,
        online=online,
        source_limit=source_limit,
        title_enrich_limit=title_enrich_limit,
    )
    result = {
        "query": query,
        "root": str(root),
        "extra_roots": [str(path) for path in scan_roots[1:]],
        "out_dir": str(out_dir),
        "document_count": len(docs),
        "online": online,
        "people": people,
        "errors": errors,
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    write_plus_outputs(result, out_dir)
    if make_ppt:
        ppt_path = out_dir / "person_academic_lineage_auto.pptx"
        make_person_lineage_ppt(result, ppt_path)
        result["ppt_path"] = str(ppt_path)
        (out_dir / "person_discovery_plus.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Research Assistant Plus")
    parser.add_argument("--root", default=".", help="folder to scan")
    parser.add_argument("--extra-root", action="append", default=[], help="additional folder to scan")
    parser.add_argument("--out", default="literature_assistant_output_plus", help="output folder")
    parser.add_argument("--query", "--person-query", dest="query", default="", help="research direction")
    parser.add_argument("--top-people", type=int, default=12)
    parser.add_argument("--online", action="store_true", help="enable Crossref/PubMed/Semantic Scholar")
    parser.add_argument("--source-limit", type=int, default=2, help="records per online source")
    parser.add_argument("--title-limit", type=int, default=1, help="representative works to title-enrich per person")
    parser.add_argument("--ppt", action="store_true", help="generate person academic lineage PPT")
    args = parser.parse_args()

    result = run_discovery(
        root=Path(args.root),
        out_dir=Path(args.out),
        query=args.query,
        top_people=args.top_people,
        online=args.online,
        source_limit=args.source_limit,
        title_enrich_limit=args.title_limit,
        make_ppt=args.ppt,
        extra_roots=[Path(path) for path in args.extra_root],
    )
    print(f"Scanned {result['document_count']} local files")
    print(f"Wrote {Path(result['out_dir']) / 'person_discovery_plus.md'}")
    print(f"Wrote {Path(result['out_dir']) / 'person_discovery_plus.json'}")
    print(f"Wrote {Path(result['out_dir']) / 'persons_plus'}")
    if result.get("ppt_path"):
        print(f"Wrote {result['ppt_path']}")
    if result["errors"]:
        print(f"Metadata warnings: {len(result['errors'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
