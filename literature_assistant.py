#!/usr/bin/env python3
"""Offline literature management assistant for local reading folders.

The script scans PDF/Markdown/TXT/JSON/PPTX files, extracts text, assigns broad
research themes, and writes a Chinese review-oriented report.
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import re
import sys
import zipfile
from dataclasses import dataclass, field
from html import unescape
from pathlib import Path
from typing import Any, Iterable
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parent
VENDOR = ROOT / "_vendor_pypdf"
if VENDOR.exists():
    sys.path.insert(0, str(VENDOR))


SUPPORTED_SUFFIXES = {".pdf", ".md", ".txt", ".json", ".pptx", ".bib", ".ris"}
IGNORE_DIR_PARTS = {
    "node_modules",
    "_vendor_pypdf",
    "pdf1_page_exports",
    "pdf2_page_exports",
    "pdf1_contact_sheets",
    "pdf2_contact_sheets",
    "ppt_slide_exports",
    "ppt_contact_sheets",
    "literature_assistant_output",
    "__pycache__",
}
IGNORE_FILENAMES = {
    "README.md",
    "CHANGELOG.md",
    "LICENSE",
    "requirements.txt",
}

STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "that",
    "this",
    "from",
    "are",
    "was",
    "were",
    "have",
    "has",
    "using",
    "into",
    "between",
    "their",
    "these",
    "those",
    "which",
    "about",
    "after",
    "before",
    "across",
    "through",
    "show",
    "shown",
    "study",
    "paper",
    "figure",
    "result",
    "results",
    "method",
    "methods",
    "analysis",
}

CATEGORY_KEYWORDS = {
    "视觉皮层与表征": [
        "visual",
        "vision",
        "cortex",
        "cortical",
        "v1",
        "v2",
        "v4",
        "orientation",
        "retinotopic",
        "encoding",
        "representation",
        "image",
        "stimulus",
        "stimuli",
        "perception",
        "object",
        "视觉",
        "皮层",
        "表征",
        "图像",
        "编码",
        "感知",
    ],
    "光遗传与因果操控": [
        "opto",
        "optogenetic",
        "optogenetics",
        "stimulation",
        "photostimulation",
        "manipulation",
        "causal",
        "ensemble",
        "activation",
        "inhibition",
        "chrmine",
        "channelrhodopsin",
        "光遗传",
        "光刺激",
        "因果",
        "操控",
        "刺激",
    ],
    "神经活动记录技术": [
        "recording",
        "calcium",
        "imaging",
        "electrophysiology",
        "two-photon",
        "miniscope",
        "voltage",
        "spike",
        "neuropixels",
        "signal",
        "记录",
        "成像",
        "钙",
        "电生理",
        "神经活动",
    ],
    "AI解码与生成模型": [
        "ai",
        "deep",
        "learning",
        "neural network",
        "diffusion",
        "clip",
        "dino",
        "decoder",
        "latent",
        "model",
        "prediction",
        "reconstruction",
        "dreamdiffusion",
        "生成",
        "解码",
        "模型",
        "人工智能",
        "潜空间",
    ],
    "可塑性与学习": [
        "plasticity",
        "learning",
        "adaptation",
        "training",
        "experience",
        "memory",
        "critical period",
        "可塑性",
        "学习",
        "训练",
        "适应",
        "记忆",
    ],
    "神经调控与临床转化": [
        "neuromodulation",
        "therapy",
        "clinical",
        "pacemaker",
        "cardiogenic",
        "disease",
        "treatment",
        "closed-loop",
        "translational",
        "调控",
        "临床",
        "治疗",
        "闭环",
        "转化",
    ],
}

METHOD_HINTS = {
    "two-photon": "双光子/光学成像",
    "calcium": "钙成像",
    "electrophysiology": "电生理记录",
    "neuropixels": "Neuropixels 高通量记录",
    "optogenetic": "光遗传操控",
    "photostimulation": "光刺激",
    "diffusion": "扩散/生成模型",
    "clip": "CLIP 表征空间",
    "dino": "DINO/ViT 表征",
    "encoding": "encoding model",
    "decoder": "decoding model",
    "closed-loop": "闭环实验设计",
}


@dataclass
class Document:
    path: Path
    title: str
    text: str
    kind: str
    metadata: dict[str, str] = field(default_factory=dict)
    category_scores: dict[str, int] = field(default_factory=dict)
    categories: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    summary: list[str] = field(default_factory=list)
    methods: list[str] = field(default_factory=list)
    similarities: list[tuple[str, float]] = field(default_factory=list)


def decode_text(raw: bytes) -> str:
    for enc in ("utf-8-sig", "utf-8", "gb18030", "utf-16", "latin1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="ignore")


def clean_text(text: str) -> str:
    text = unescape(text)
    text = re.sub(r"\r\n?", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_pdf(path: Path) -> tuple[str, str]:
    try:
        from pypdf import PdfReader
    except Exception as exc:  # pragma: no cover
        return path.stem, f"[PDF extraction unavailable: {exc}]"

    try:
        reader = PdfReader(str(path))
        title = ""
        if reader.metadata and reader.metadata.title:
            title = str(reader.metadata.title).strip()
        pages = []
        for page in reader.pages:
            try:
                pages.append(page.extract_text() or "")
            except Exception:
                pages.append("")
        return title or infer_title("\n".join(pages), path), clean_text("\n".join(pages))
    except Exception as exc:
        return path.stem, f"[PDF extraction failed: {exc}]"


def extract_pptx(path: Path) -> tuple[str, str]:
    try:
        chunks = []
        with zipfile.ZipFile(path) as zf:
            slide_names = sorted(
                n
                for n in zf.namelist()
                if n.startswith("ppt/slides/slide") and n.endswith(".xml")
            )
            for name in slide_names:
                root = ElementTree.fromstring(zf.read(name))
                paragraphs = []
                for para in root.iter():
                    if not para.tag.endswith("}p"):
                        continue
                    runs = [
                        node.text.strip()
                        for node in para.iter()
                        if node.tag.endswith("}t") and node.text and node.text.strip()
                    ]
                    if runs:
                        paragraphs.append("".join(runs))
                if paragraphs:
                    chunks.append("\n".join(paragraphs))
        text = clean_text("\n".join(chunks))
        return infer_title(text, path), text
    except Exception as exc:
        return path.stem, f"[PPTX extraction failed: {exc}]"


def collect_json_text(obj: Any) -> Iterable[str]:
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key.lower() in {"text", "title", "abstract", "body", "caption"} and isinstance(value, str):
                yield value
            else:
                yield from collect_json_text(value)
    elif isinstance(obj, list):
        for item in obj:
            yield from collect_json_text(item)


def extract_json(path: Path) -> tuple[str, str]:
    text = decode_text(path.read_bytes())
    try:
        obj = json.loads(text)
        extracted = "\n".join(collect_json_text(obj))
        return infer_title(extracted or text, path), clean_text(extracted or text)
    except json.JSONDecodeError:
        return infer_title(text, path), clean_text(text)


def extract_bibtex(path: Path) -> tuple[str, str, dict[str, str]]:
    text = clean_text(decode_text(path.read_bytes()))
    fields = {}
    for key in ("title", "author", "year", "journal", "booktitle", "doi", "abstract", "keywords"):
        match = re.search(
            rf"\b{key}\s*=\s*[\{{\"](.+?)[\}}\"]\s*,?\s*(?=\n\s*\w+\s*=|\n\s*\}}|$)",
            text,
            flags=re.IGNORECASE | re.DOTALL,
        )
        if match:
            value = re.sub(r"\s+", " ", match.group(1)).strip("{} ")
            fields[key.lower()] = value
    title = fields.get("title") or infer_title(text, path)
    readable = "\n".join(
        f"{key}: {value}" for key, value in fields.items() if value
    ) or text
    return title, clean_text(readable), fields


def extract_ris(path: Path) -> tuple[str, str, dict[str, str]]:
    text = clean_text(decode_text(path.read_bytes()))
    tag_map = {
        "TI": "title",
        "T1": "title",
        "AU": "author",
        "PY": "year",
        "Y1": "year",
        "JO": "journal",
        "JF": "journal",
        "JA": "journal",
        "DO": "doi",
        "AB": "abstract",
        "KW": "keywords",
    }
    values: dict[str, list[str]] = collections.defaultdict(list)
    for line in text.splitlines():
        match = re.match(r"^([A-Z0-9]{2})\s*-\s*(.*)$", line.strip())
        if match and match.group(1) in tag_map:
            values[tag_map[match.group(1)]].append(match.group(2).strip())
    fields = {key: "; ".join(items) for key, items in values.items()}
    title = fields.get("title") or infer_title(text, path)
    readable = "\n".join(f"{key}: {value}" for key, value in fields.items()) or text
    return title, clean_text(readable), fields


def extract_plain(path: Path) -> tuple[str, str]:
    text = clean_text(decode_text(path.read_bytes()))
    return infer_title(text, path), text


def infer_title(text: str, path: Path) -> str:
    for line in text.splitlines()[:40]:
        stripped = re.sub(r"^[#*\-\d.\s]+", "", line).strip()
        if 8 <= len(stripped) <= 180 and not stripped.lower().startswith(("abstract", "keywords")):
            return stripped
    return path.stem


def tokenize(text: str) -> list[str]:
    english = re.findall(r"[A-Za-z][A-Za-z0-9\-]{2,}", text.lower())
    chinese = re.findall(r"[\u4e00-\u9fff]{2,}", text)
    return [w for w in english + chinese if w not in STOPWORDS and not w.isdigit()]


def split_sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[。！？!?\.])\s+", text)
    cleaned = []
    for sentence in parts:
        sentence = sentence.strip()
        if 45 <= len(sentence) <= 360:
            cleaned.append(sentence)
    return cleaned[:300]


def score_categories(text: str, tokens: list[str]) -> dict[str, int]:
    lower = text.lower()
    token_counts = collections.Counter(tokens)
    scores = {}
    for category, keys in CATEGORY_KEYWORDS.items():
        score = 0
        for key in keys:
            if re.search(r"[\u4e00-\u9fff]", key):
                score += lower.count(key.lower()) * 3
            elif " " in key:
                score += lower.count(key) * 3
            else:
                score += token_counts[key.lower()] * 2
        scores[category] = score
    return scores


def top_keywords(tokens: list[str], limit: int = 12) -> list[str]:
    counts = collections.Counter(tokens)
    generic = {
        "data",
        "cells",
        "cell",
        "brain",
        "neural",
        "neurons",
        "activity",
        "may",
        "can",
        "one",
        "also",
        "based",
    }
    return [word for word, _ in counts.most_common(60) if word not in generic][:limit]


def summarize(text: str, keywords: list[str], limit: int = 4) -> list[str]:
    sentences = split_sentences(text)
    if not sentences:
        return []
    keyset = {k.lower() for k in keywords[:12]}
    scored = []
    for idx, sentence in enumerate(sentences):
        lower = sentence.lower()
        score = sum(1 for key in keyset if key in lower)
        score += max(0, 4 - idx // 3)
        if re.search(r"\b(we|this study|results|show|demonstrate|propose|found|reveals?)\b", lower):
            score += 2
        if any(mark in lower for mark in ("conclusion", "summary", "综上", "说明", "提示")):
            score += 2
        scored.append((score, idx, sentence))
    selected = sorted(sorted(scored, reverse=True)[:limit], key=lambda item: item[1])
    return [sentence for _, _, sentence in selected]


def detect_methods(text: str) -> list[str]:
    lower = text.lower()
    methods = []
    for key, label in METHOD_HINTS.items():
        if key in lower:
            methods.append(label)
    return methods[:6]


def vector(tokens: list[str]) -> dict[str, float]:
    counts = collections.Counter(tokens)
    return {k: float(v) for k, v in counts.items() if k not in STOPWORDS}


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    overlap = set(a) & set(b)
    if not overlap:
        return 0.0
    dot = sum(a[k] * b[k] for k in overlap)
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


def should_scan(path: Path, root: Path) -> bool:
    rel_parts = set(path.relative_to(root).parts)
    if rel_parts & IGNORE_DIR_PARTS:
        return False
    if path.name in IGNORE_FILENAMES:
        return False
    if path.name.startswith("~$"):
        return False
    return path.suffix.lower() in SUPPORTED_SUFFIXES


def load_documents(root: Path) -> list[Document]:
    docs = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or not should_scan(path, root):
            continue
        suffix = path.suffix.lower()
        metadata: dict[str, str] = {}
        if suffix == ".pdf":
            title, text = extract_pdf(path)
        elif suffix == ".pptx":
            title, text = extract_pptx(path)
        elif suffix == ".json":
            title, text = extract_json(path)
        elif suffix == ".bib":
            title, text, metadata = extract_bibtex(path)
        elif suffix == ".ris":
            title, text, metadata = extract_ris(path)
        else:
            title, text = extract_plain(path)
        if len(text.strip()) < 80:
            continue
        docs.append(Document(path=path, title=title, text=text, kind=suffix.lstrip("."), metadata=metadata))
    return docs


def analyze(docs: list[Document], root: Path) -> None:
    vectors = {}
    for doc in docs:
        tokens = tokenize(doc.text + " " + doc.path.stem)
        doc.category_scores = score_categories(doc.text + " " + doc.path.stem, tokens)
        ranked_categories = sorted(doc.category_scores.items(), key=lambda item: item[1], reverse=True)
        doc.categories = [name for name, score in ranked_categories[:3] if score > 0] or ["待人工判定"]
        doc.keywords = top_keywords(tokens)
        doc.summary = summarize(doc.text, doc.keywords)
        doc.methods = detect_methods(doc.text)
        vectors[str(doc.path.relative_to(root))] = vector(tokens)

    for doc in docs:
        rel = str(doc.path.relative_to(root))
        sims = []
        for other_rel, other_vec in vectors.items():
            if other_rel == rel:
                continue
            sim = cosine(vectors[rel], other_vec)
            if sim >= 0.08:
                sims.append((other_rel, round(sim, 3)))
        doc.similarities = sorted(sims, key=lambda item: item[1], reverse=True)[:5]


def chinese_review_angle(doc: Document) -> str:
    cats = set(doc.categories)
    if "光遗传与因果操控" in cats and "视觉皮层与表征" in cats:
        return "适合放在“视觉表征能否被因果写入/扰动”的段落，重点比较刺激目标、网络层级和行为读出。"
    if "AI解码与生成模型" in cats:
        return "适合放在“模型如何连接神经活动与视觉表征”的段落，重点提炼 latent space、预测目标和验证指标。"
    if "神经活动记录技术" in cats:
        return "适合作为方法学背景，说明记录尺度、信号质量、时空分辨率和后续建模可行性。"
    if "可塑性与学习" in cats:
        return "适合支撑经验依赖变化或训练效应，注意区分短时适应、长期可塑性和任务学习。"
    return "适合作为相关背景或对照文献，后续可人工补充实验对象、关键图和局限性。"


def write_outputs(docs: list[Document], root: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = []
    for doc in docs:
        payload.append(
            {
                "path": str(doc.path.relative_to(root)),
                "title": doc.title,
                "kind": doc.kind,
                "metadata": doc.metadata,
                "categories": doc.categories,
                "category_scores": doc.category_scores,
                "keywords": doc.keywords,
                "methods": doc.methods,
                "summary": doc.summary,
                "similar_documents": doc.similarities,
                "review_angle": chinese_review_angle(doc),
            }
        )
    (out_dir / "library.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    by_category: dict[str, list[Document]] = collections.defaultdict(list)
    for doc in docs:
        by_category[doc.categories[0]].append(doc)

    lines = [
        "# 文献管理助手自动综述",
        "",
        f"- 扫描目录：`{root}`",
        f"- 纳入文件：{len(docs)} 篇/份",
        f"- 输出数据：`{out_dir / 'library.json'}`",
        "",
        "## 一、主题归类总览",
        "",
    ]
    for category, items in sorted(by_category.items(), key=lambda item: (-len(item[1]), item[0])):
        lines.append(f"### {category}（{len(items)}）")
        for doc in items:
            rel = doc.path.relative_to(root)
            lines.append(f"- `{rel}`：{doc.title}")
        lines.append("")

    lines.extend(
        [
            "## 二、逐篇主要内容与 Review 位置",
            "",
        ]
    )
    for doc in docs:
        rel = doc.path.relative_to(root)
        lines.append(f"### {doc.title}")
        lines.append(f"- 文件：`{rel}`")
        lines.append(f"- 类型：{doc.kind}")
        if doc.metadata:
            meta_bits = []
            for key in ("author", "year", "journal", "doi"):
                if doc.metadata.get(key):
                    meta_bits.append(f"{key}: {doc.metadata[key]}")
            if meta_bits:
                lines.append(f"- Zotero 元数据：{'；'.join(meta_bits)}")
        lines.append(f"- 主题：{'；'.join(doc.categories)}")
        if doc.methods:
            lines.append(f"- 方法标签：{'；'.join(doc.methods)}")
        if doc.keywords:
            lines.append(f"- 高频关键词：{', '.join(doc.keywords[:10])}")
        lines.append("- 主要内容：")
        if doc.summary:
            for sentence in doc.summary:
                lines.append(f"  - {sentence}")
        else:
            lines.append("  - 文本抽取不足，需要人工补充。")
        lines.append(f"- Review 放置建议：{chinese_review_angle(doc)}")
        if doc.similarities:
            lines.append("- 相近文献：")
            for similar, score in doc.similarities[:3]:
                lines.append(f"  - `{similar}`（相似度 {score}）")
        lines.append("")

    lines.extend(
        [
            "## 三、可直接用于综述的结构草案",
            "",
            "1. 研究问题：视觉皮层多层级表征如何被记录、建模，并通过光遗传等手段进行因果操控。",
            "2. 方法基础：先交代神经活动记录技术的尺度、信号类型与限制，再说明 encoding/decoding model 如何把神经活动映射到视觉特征空间。",
            "3. 因果证据：整理光遗传、群体刺激、闭环操控等研究，比较其是否真正改变 V1/V2/V4 表征或行为。",
            "4. AI 连接点：把 CLIP/DINO/diffusion 等生成式或表征模型作为“神经活动到视觉语义空间”的桥梁，强调验证指标不能只看生成图像是否好看。",
            "5. 空白与课题机会：目前许多工作停留在解码或相关预测，真正面向跨层级视觉表征写入、闭环优化光刺激模式的研究仍有空间。",
            "",
            "## 四、下一步人工精读清单",
            "",
            "- 给每篇文献补充 DOI、年份、物种、脑区、关键图编号和主要局限。",
            "- 对同一主题下的文献做对照表：实验对象、记录/操控技术、模型输入输出、验证指标、结论强度。",
            "- 对 PDF 文本抽取失败或乱码的文件，建议另存为可复制文本 PDF 后重新运行本脚本。",
        ]
    )
    (out_dir / "review.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a local literature review report.")
    parser.add_argument("--root", default=".", help="folder to scan")
    parser.add_argument("--out", default="literature_assistant_output", help="output folder")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    out_dir = (root / args.out).resolve()
    docs = load_documents(root)
    analyze(docs, root)
    write_outputs(docs, root, out_dir)
    print(f"Scanned {len(docs)} files")
    print(f"Wrote {out_dir / 'review.md'}")
    print(f"Wrote {out_dir / 'library.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
