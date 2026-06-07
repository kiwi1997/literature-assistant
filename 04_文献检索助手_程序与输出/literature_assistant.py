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
    "literature_assistant_output_plus",
    "literature_assistant_web_output",
    "literature_assistant_output_plus_online_test",
    "__pycache__",
}
IGNORE_FILENAMES = {
    "README.md",
    "CHANGELOG.md",
    "LICENSE",
    "requirements.txt",
}

IGNORE_FILENAME_PATTERNS = [
    r"^make_.*",
    r"^organize_.*",
    r"^integrate_.*",
    r"^categorize_.*",
    r"^pending_pdf_metadata_probe.*",
    r"^csv_literature_categorized.*",
    r"^relevant_literature_categorized.*",
    r"^local_scattered_literature_inventory.*",
    r"^persons_index.*",
    r"^person_discovery.*",
    r".*学术谱系图.*",
    r".*领域关键人物.*",
    r".*分门别类.*",
    r".*课题规划.*",
    r".*综述与课题设计.*",
    r".*DreamDiffusion对视觉光遗传课题的启发.*",
]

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

PERSON_REGISTRY = [
    {
        "name": "Anna Wang Roe",
        "aliases": ["Anna Wang Roe", "Anna Roe", "Wang Roe", "Roe"],
        "themes": ["视觉皮层功能组织", "macaque V1", "V2", "V4", "optical imaging", "functional domains", "color", "shape", "orientation"],
        "why": "灵长类视觉皮层功能图谱、颜色/形状 domain 和 V1/V2/V4 微网络研究的重要人物，非常贴近 V1/V2/V4 功能连接与光刺激课题。",
        "project_angle": "适合用来支撑“先定位功能 domain，再做光刺激因果验证”的研究路线。",
        "works": [
            {"year": "2025", "title": "Selective activation of mesoscale functional circuits via multichannel infrared stimulation", "venue": "Cell Reports Methods", "doi": "", "note": "开发多通道红外刺激技术，用于皮层中尺度功能回路的选择性激活。"},
            {"year": "2024", "title": "Multiple loci for foveolar vision in macaque monkey visual cortex", "venue": "Nature Neuroscience", "doi": "", "note": "提示中央凹视觉并非单一皮层位置，而是多位点组织。"},
            {"year": "2024", "title": "Mesoscale organization of ventral and dorsal visual pathways in macaque monkey revealed by optical imaging", "venue": "Progress in Neurobiology", "doi": "", "note": "用光学成像揭示腹侧/背侧视觉通路的中尺度组织。"},
            {"year": "2023", "title": "Spatial frequency representation in V2 and V4 of macaque monkey", "venue": "eLife", "doi": "", "note": "比较 V2 和 V4 的空间频率表征。"},
            {"year": "2022", "title": "Functionally specific and sparse domain-based micro-networks in monkey V1 and V2", "venue": "Current Biology", "doi": "", "note": "提出 V1/V2 中功能特异、稀疏、domain-based 的微网络。"},
        ],
    },
    {
        "name": "David Hubel",
        "aliases": ["David Hubel", "Hubel"],
        "themes": ["V1", "simple cells", "complex cells", "orientation selectivity", "ocular dominance", "visual cortex"],
        "why": "奠定 V1 局部特征编码和皮层柱状组织的经典框架。",
        "project_angle": "用于解释为什么视觉皮层可以按方向、眼优势、空间位置等维度被组织和定位。",
        "works": [
            {"year": "1962", "title": "Receptive fields, binocular interaction and functional architecture in the cat's visual cortex", "venue": "Journal of Physiology", "doi": "", "note": "经典 V1 receptive field 与 functional architecture 研究。"},
            {"year": "1995", "title": "Eye, Brain, and Vision", "venue": "Book", "doi": "", "note": "视觉神经科学入门经典。"},
        ],
    },
    {
        "name": "Torsten Wiesel",
        "aliases": ["Torsten Wiesel", "Wiesel"],
        "themes": ["V1", "ocular dominance", "critical period", "visual cortex", "development"],
        "why": "与 Hubel 共同建立视觉皮层特征编码、眼优势柱和发育可塑性框架。",
        "project_angle": "用于讲清 V1 功能组织和视觉经验依赖可塑性的历史来源。",
        "works": [
            {"year": "1962", "title": "Receptive fields, binocular interaction and functional architecture in the cat's visual cortex", "venue": "Journal of Physiology", "doi": "", "note": "V1 功能组织经典研究。"},
        ],
    },
    {
        "name": "Bevil Conway",
        "aliases": ["Bevil Conway", "Conway"],
        "themes": ["color", "chromatic", "V1", "V2", "V4", "macaque", "color patches"],
        "why": "系统研究灵长类颜色视觉及 V1/V2/V4 色彩表征层级。",
        "project_angle": "适合支撑 V4 颜色表征、颜色 domain 和跨层级颜色编码的课题设计。",
        "works": [
            {"year": "2020", "title": "Hierarchical Representation for Chromatic Processing across Macaque V1, V2, and V4", "venue": "Neuron", "doi": "10.1016/j.neuron.2020.07.037", "note": "直接对应 V1/V2/V4 颜色层级表征。"},
        ],
    },
    {
        "name": "Pieter Roelfsema",
        "aliases": ["Pieter Roelfsema", "Roelfsema"],
        "themes": ["visual prosthesis", "neuroprosthesis", "monkey visual cortex", "shape perception", "attention", "BCI"],
        "why": "猕猴视觉皮层高通道刺激诱发形状知觉的重要推动者。",
        "project_angle": "适合作为“形状刺激 + 视觉皮层写入 + 行为报告”的核心参照。",
        "works": [
            {"year": "2020", "title": "Shape perception via a high-channel-count neuroprosthesis in monkey visual cortex", "venue": "Science", "doi": "10.1126/science.abd7435", "note": "多电极刺激让猕猴识别简单形状和字母。"},
        ],
    },
    {
        "name": "Michael Beauchamp",
        "aliases": ["Michael Beauchamp", "Beauchamp"],
        "themes": ["form vision", "dynamic stimulation", "human visual cortex", "visual prosthesis", "phosphene"],
        "why": "动态刺激人类视觉皮层产生 form vision 的关键作者。",
        "project_angle": "启发光刺激不只做静态点阵，也可以做时序扫描/轨迹刺激。",
        "works": [
            {"year": "2020", "title": "Dynamic Stimulation of Visual Cortex Produces Form Vision in Sighted and Blind Humans", "venue": "Cell", "doi": "10.1016/j.cell.2020.04.033", "note": "动态描画式皮层刺激产生字母/形状知觉。"},
        ],
    },
    {
        "name": "Daniel Yoshor",
        "aliases": ["Daniel Yoshor", "Yoshor"],
        "themes": ["human visual cortex", "electrical stimulation", "form vision", "visual prosthesis"],
        "why": "人类视觉皮层刺激和 form vision 研究的重要临床神经科学家。",
        "project_angle": "用于比较电刺激与光刺激在人类/灵长类皮层写入上的差异。",
        "works": [
            {"year": "2020", "title": "Dynamic Stimulation of Visual Cortex Produces Form Vision in Sighted and Blind Humans", "venue": "Cell", "doi": "10.1016/j.cell.2020.04.033", "note": "动态皮层刺激路线。"},
        ],
    },
    {
        "name": "Eduardo Fernández",
        "aliases": ["Eduardo Fernández", "Eduardo Fernandez", "Fernández", "Fernandez"],
        "themes": ["human occipital cortex", "intracortical array", "visual percepts", "visual prosthesis"],
        "why": "人类枕叶皮层微电极阵列诱发视觉感知的代表人物。",
        "project_angle": "适合用作临床皮层视觉假体对照，讨论光遗传相对电刺激的潜在优势。",
        "works": [
            {"year": "2021", "title": "Visual percepts evoked with an intracortical 96-channel microelectrode array inserted in human occipital cortex", "venue": "Journal of Clinical Investigation", "doi": "10.1172/JCI151331", "note": "人类枕叶皮层微电极阵列诱发视觉 percept。"},
        ],
    },
    {
        "name": "Peter Schiller",
        "aliases": ["Peter Schiller", "Schiller"],
        "themes": ["V1 stimulation", "striate cortex", "phosphene", "electrical stimulation", "macaque"],
        "why": "早期用 V1 电刺激研究猕猴感知光点大小和颜色的关键人物。",
        "project_angle": "用于搭建从单点光点写入到复杂形状写入的历史脉络。",
        "works": [
            {"year": "2011", "title": "New methods devised specify the size and color of the spots monkeys see when striate cortex (area V1) is electrically stimulated", "venue": "PNAS", "doi": "10.1073/pnas.1108337108", "note": "V1 电刺激诱发光点大小/颜色。"},
        ],
    },
    {
        "name": "Karl Deisseroth",
        "aliases": ["Karl Deisseroth", "Deisseroth"],
        "themes": ["optogenetics", "opsin", "ChR2", "CLARITY", "causal manipulation", "neural circuits"],
        "why": "光遗传学奠基人物之一，将光控神经元活动变成神经科学基础工具。",
        "project_angle": "用于说明视觉皮层光刺激实验的工具基础和因果操控逻辑。",
        "works": [
            {"year": "2005", "title": "Millisecond-timescale, genetically targeted optical control of neural activity", "venue": "Nature Neuroscience", "doi": "", "note": "光遗传学奠基工作之一。"},
            {"year": "2013", "title": "CLARITY", "venue": "Nature", "doi": "", "note": "组织透明化和全脑结构观察工具。"},
        ],
    },
    {
        "name": "Ed Boyden",
        "aliases": ["Ed Boyden", "Edward Boyden", "Boyden"],
        "themes": ["optogenetics", "neuroengineering", "expansion microscopy", "brain-computer interface"],
        "why": "光遗传、神经工程和脑接口技术的重要推动者。",
        "project_angle": "用于强调光学接口作为神经工程平台的潜力，而不仅是一个刺激工具。",
        "works": [
            {"year": "2005", "title": "Millisecond-timescale, genetically targeted optical control of neural activity", "venue": "Nature Neuroscience", "doi": "", "note": "光遗传早期代表作。"},
        ],
    },
    {
        "name": "Botond Roska",
        "aliases": ["Botond Roska", "Roska"],
        "themes": ["retinal optogenetics", "vision restoration", "blindness", "visual therapy"],
        "why": "视网膜光遗传视觉恢复和临床转化的重要人物。",
        "project_angle": "可用于说明光遗传视觉修复已经进入转化阶段，但皮层写入仍有空间。",
        "works": [
            {"year": "2021", "title": "Partial recovery of visual function in a blind patient after optogenetic therapy", "venue": "Nature Medicine", "doi": "10.1038/s41591-021-01351-4", "note": "视网膜光遗传治疗临床案例。"},
        ],
    },
    {
        "name": "José-Alain Sahel",
        "aliases": ["José-Alain Sahel", "Jose-Alain Sahel", "Sahel"],
        "themes": ["retinal prosthesis", "optogenetic therapy", "vision restoration", "blindness"],
        "why": "视觉修复、视网膜假体和光遗传治疗转化的重要人物。",
        "project_angle": "适合放在视觉假体和临床视觉恢复背景中。",
        "works": [
            {"year": "2021", "title": "Partial recovery of visual function in a blind patient after optogenetic therapy", "venue": "Nature Medicine", "doi": "10.1038/s41591-021-01351-4", "note": "光遗传视觉治疗转化。"},
        ],
    },
    {
        "name": "Hao Li",
        "aliases": ["Hao Li", "Li, Hao"],
        "themes": ["mesoscale optogenetics", "primate cortex", "ChRmine", "photostimulation", "optical BCI"],
        "why": "灵长类中尺度光遗传刺激平台相关工作与本课题实验技术高度贴近。",
        "project_angle": "适合支撑猕猴 V1/V2/V4 中尺度光刺激系统设计。",
        "works": [
            {"year": "2026", "title": "A mesoscale optogenetics system for precise and robust stimulation of the primate cortex", "venue": "Neuron", "doi": "10.1016/j.neuron.2025.12.001", "note": "灵长类皮层稳定、精确光刺激平台。"},
        ],
    },
    {
        "name": "Jack Gallant",
        "aliases": ["Jack Gallant", "Gallant"],
        "themes": ["encoding model", "natural vision", "fMRI", "visual cortex", "voxelwise modeling"],
        "why": "自然视觉刺激下视觉皮层 encoding model 的重要代表。",
        "project_angle": "适合支撑“用模型连接视觉刺激、神经活动和行为”的方法路线。",
        "works": [
            {"year": "2024", "title": "The Voxelwise Modeling framework: a tutorial introduction to fitting encoding models to fMRI data", "venue": "Tutorial", "doi": "", "note": "encoding model 教程式入口。"},
        ],
    },
    {
        "name": "Kendrick Kay",
        "aliases": ["Kendrick Kay", "Kay"],
        "themes": ["encoding model", "visual cortex", "fMRI", "natural images", "computational model"],
        "why": "视觉皮层 encoding/decoding 和自然图像建模的重要方法学人物。",
        "project_angle": "适合帮助设计 V1/V2/V4 表征空间和模型验证指标。",
        "works": [
            {"year": "2024", "title": "The Voxelwise Modeling framework: a tutorial introduction to fitting encoding models to fMRI data", "venue": "Tutorial", "doi": "", "note": "voxelwise/encoding model 方法入口。"},
        ],
    },
    {
        "name": "James DiCarlo",
        "aliases": ["James DiCarlo", "DiCarlo"],
        "themes": ["ventral stream", "object recognition", "macaque IT", "deep neural networks", "visual cortex"],
        "why": "灵长类腹侧视觉通路、物体识别和 DNN 对齐的重要人物。",
        "project_angle": "适合把 V4/IT 高级表征和 AI 模型连接起来。",
        "works": [
            {"year": "2014", "title": "Performance-optimized hierarchical models predict neural responses in higher visual cortex", "venue": "PNAS", "doi": "", "note": "DNN 与高级视觉皮层反应的早期代表工作。"},
        ],
    },
    {
        "name": "Daniel Yamins",
        "aliases": ["Daniel Yamins", "Yamins"],
        "themes": ["deep neural networks", "visual cortex", "hierarchical model", "object recognition"],
        "why": "用任务优化深度模型解释灵长类视觉皮层反应的重要人物。",
        "project_angle": "适合支撑 AI 模型作为视觉表征先验，用于生成/优化刺激。",
        "works": [
            {"year": "2014", "title": "Performance-optimized hierarchical models predict neural responses in higher visual cortex", "venue": "PNAS", "doi": "", "note": "深度视觉模型与皮层表征对齐。"},
        ],
    },
    {
        "name": "Eero Simoncelli",
        "aliases": ["Eero Simoncelli", "Simoncelli"],
        "themes": ["natural image statistics", "visual perception", "computational neuroscience", "encoding"],
        "why": "视觉统计、感知模型和计算神经科学的重要人物。",
        "project_angle": "适合支撑自然视觉刺激、图像统计和神经表征之间的理论关系。",
        "works": [
            {"year": "2001", "title": "Natural image statistics and neural representation", "venue": "Annual Review of Neuroscience", "doi": "", "note": "自然图像统计与神经表征经典综述。"},
        ],
    },
]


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
    if any(re.match(pattern, path.name, flags=re.IGNORECASE) for pattern in IGNORE_FILENAME_PATTERNS):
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


def relative_label(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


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
        vectors[relative_label(doc.path, root)] = vector(tokens)

    for doc in docs:
        rel = relative_label(doc.path, root)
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
                "path": relative_label(doc.path, root),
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
            rel = relative_label(doc.path, root)
            lines.append(f"- `{rel}`：{doc.title}")
        lines.append("")

    lines.extend(
        [
            "## 二、逐篇主要内容与 Review 位置",
            "",
        ]
    )
    for doc in docs:
        rel = relative_label(doc.path, root)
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


def safe_slug(text: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9\u4e00-\u9fff]+", "_", text).strip("_")
    return slug or "person"


def contains_phrase(blob: str, phrase: str) -> bool:
    phrase = phrase.strip().lower()
    if not phrase:
        return False
    if len(phrase) <= 4 and re.match(r"^[a-z]+$", phrase):
        return re.search(rf"\b{re.escape(phrase)}\b", blob) is not None
    return phrase in blob


def compact_title_key(title: str) -> str:
    text = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", title.lower())
    return " ".join(text.split())


def document_year(doc: Document) -> str:
    for value in (doc.metadata.get("year"), doc.title, doc.path.stem):
        if not value:
            continue
        match = re.search(r"\b(19|20)\d{2}\b", str(value))
        if match:
            return match.group(0)
    return ""


def document_doi(doc: Document) -> str:
    if doc.metadata.get("doi"):
        return doc.metadata["doi"]
    match = re.search(r"\b10\.\d{4,9}/[-._;()/:A-Za-z0-9]+\b", doc.text[:10000])
    return match.group(0).rstrip(".") if match else ""


def doc_person_match(doc: Document, person: dict[str, Any]) -> list[str]:
    text_probe = " ".join(
        [
            doc.title,
            doc.path.stem,
            str(doc.metadata),
            doc.text[:6000],
        ]
    ).lower()
    reasons = []
    for alias in person["aliases"]:
        if contains_phrase(text_probe, alias.lower()):
            reasons.append(f"出现姓名/别名：{alias}")
            break
    doc_title_key = compact_title_key(doc.title + " " + doc.path.stem)
    for work in person.get("works", []):
        work_key = compact_title_key(work["title"])
        if work_key and (work_key in doc_title_key or doc_title_key in work_key):
            reasons.append(f"匹配代表作：{work['title']}")
            break
    return reasons


def score_person(person: dict[str, Any], query: str, docs: list[Document]) -> tuple[int, list[dict[str, str]]]:
    q = query.lower()
    query_tokens = tokenize(query)
    person_blob = " ".join(
        [
            person["name"],
            " ".join(person["aliases"]),
            " ".join(person["themes"]),
            person["why"],
            person["project_angle"],
        ]
    ).lower()
    score = 0
    if contains_phrase(q, person["name"].lower()):
        score += 40
    for alias in person["aliases"]:
        if contains_phrase(q, alias.lower()):
            score += 25
    for token in query_tokens:
        if token.lower() in person_blob:
            score += 4
    for theme in person["themes"]:
        if contains_phrase(q, theme.lower()):
            score += 8

    evidence = []
    for doc in docs:
        reasons = doc_person_match(doc, person)
        if not reasons:
            continue
        score += 8 + min(len(reasons), 3)
        evidence.append(
            {
                "title": doc.title,
                "path": str(doc.path),
                "rel_path": str(doc.path),
                "year": document_year(doc),
                "doi": document_doi(doc),
                "reasons": "；".join(reasons),
            }
        )
    if not query:
        score += len(evidence) * 3 + len(person.get("works", []))
    return score, evidence


def sort_year_desc(items: list[dict[str, str]]) -> list[dict[str, str]]:
    def key(item: dict[str, str]) -> tuple[int, str]:
        try:
            year = int(item.get("year") or item.get("year", "0") or "0")
        except ValueError:
            year = 0
        return (-year, item.get("title", ""))

    return sorted(items, key=key)


def representative_work_lines(person: dict[str, Any], evidence: list[dict[str, str]]) -> list[str]:
    seen = set()
    rows = []
    for work in person.get("works", []):
        title_key = compact_title_key(work["title"])
        seen.add(title_key)
        doi = work.get("doi", "")
        doi_text = f" DOI: {doi}" if doi else ""
        rows.append(
            {
                "year": work.get("year", ""),
                "title": work["title"],
                "venue": work.get("venue", ""),
                "doi": doi,
                "note": work.get("note", ""),
                "source": "registry",
                "line": f"- **{work.get('year', '')}** {work['title']}，{work.get('venue', '')}.{doi_text} {work.get('note', '')}".strip(),
            }
        )
    for item in evidence:
        title_key = compact_title_key(item["title"])
        if title_key in seen:
            continue
        seen.add(title_key)
        doi_text = f" DOI: {item['doi']}" if item.get("doi") else ""
        rows.append(
            {
                "year": item.get("year", ""),
                "title": item["title"],
                "venue": "",
                "doi": item.get("doi", ""),
                "note": "本地文献库匹配到的相关文件。",
                "source": "local",
                "line": f"- **{item.get('year', '') or '年份待核对'}** {item['title']}.{doi_text} 本地文献库匹配到的相关文件。",
            }
        )
    rows = sort_year_desc(rows)
    return [row["line"] for row in rows]


def write_person_profile(
    person: dict[str, Any],
    evidence: list[dict[str, str]],
    score: int,
    query: str,
    persons_dir: Path,
) -> None:
    lines = [
        f"# {person['name']}",
        "",
        "## 为什么重要",
        person["why"],
        "",
        "## 和当前课题的关系",
        person["project_angle"],
        "",
        "## 关键词",
        "、".join(person["themes"]),
        "",
        "## 代表作品（按时间倒序）",
        "",
    ]
    lines.extend(representative_work_lines(person, evidence))
    lines.extend(["", "## 本地文献证据", ""])
    if evidence:
        for item in sort_year_desc(evidence):
            doi_text = f" DOI: {item['doi']}" if item.get("doi") else ""
            lines.append(f"- **{item.get('year') or '年份待核对'}** {item['title']}.{doi_text}")
            lines.append(f"  - 文件：`{item['path']}`")
            lines.append(f"  - 匹配原因：{item['reasons']}")
    else:
        lines.append("- 当前本地文献库没有直接匹配到文件，建议后续补充 PDF 或 RIS/BibTeX 元数据。")
    lines.extend(
        [
            "",
            "## Research Assistant 建议",
            f"- 当前查询：{query or '未指定，按本地文献和内置谱系综合排序'}",
            f"- 匹配分数：{score}",
            "- 使用方式：如果要做组会或开题，可以把本页作为人物背景，再把代表作拆成“历史贡献、技术路线、与我课题的连接”三段讲。",
            "",
        ]
    )
    (persons_dir / f"{safe_slug(person['name'])}.md").write_text("\n".join(lines), encoding="utf-8")


def write_person_discovery_outputs(
    docs: list[Document],
    root: Path,
    out_dir: Path,
    query: str = "",
    top_n: int = 16,
) -> None:
    persons_dir = out_dir / "persons"
    persons_dir.mkdir(parents=True, exist_ok=True)

    ranked = []
    for person in PERSON_REGISTRY:
        score, evidence = score_person(person, query, docs)
        ranked.append((score, person, evidence))
    ranked.sort(key=lambda item: (item[0], len(item[2])), reverse=True)
    selected = ranked[:top_n]

    index_payload = []
    for score, person, evidence in selected:
        write_person_profile(person, evidence, score, query, persons_dir)
        index_payload.append(
            {
                "name": person["name"],
                "score": score,
                "themes": person["themes"],
                "why": person["why"],
                "project_angle": person["project_angle"],
                "evidence_count": len(evidence),
                "profile": str(persons_dir / f"{safe_slug(person['name'])}.md"),
            }
        )

    (out_dir / "persons_index.json").write_text(
        json.dumps(index_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    lines = [
        "# Person Discovery：领域人物发现",
        "",
        f"- 查询方向：{query or '未指定，按本地文献和内置人物谱系综合排序'}",
        f"- 扫描文献数：{len(docs)}",
        f"- 生成人物档案：{len(selected)}",
        f"- 人物档案目录：`{persons_dir}`",
        "",
        "## Top 人物",
        "",
    ]
    for rank, (score, person, evidence) in enumerate(selected, 1):
        profile = persons_dir / f"{safe_slug(person['name'])}.md"
        lines.append(f"### {rank}. {person['name']}（score={score}，本地证据 {len(evidence)}）")
        lines.append(f"- 档案：`{profile}`")
        lines.append(f"- 关键词：{'、'.join(person['themes'][:8])}")
        lines.append(f"- 为什么重要：{person['why']}")
        lines.append(f"- 课题连接：{person['project_angle']}")
        if evidence:
            lines.append("- 本地匹配文献：")
            for item in sort_year_desc(evidence)[:5]:
                lines.append(f"  - {item.get('year') or '年份待核对'}｜{item['title']}")
        lines.append("")

    lines.extend(
        [
            "## 后续可扩展功能",
            "",
            "- 增加 Crossref / Semantic Scholar / PubMed API，按研究方向联网补全最新论文和 DOI。",
            "- 给每个人物生成“合作者网络”和“代表作时间轴”。",
            "- 把人物档案与 PPT 自动生成模块连接，直接生成学术谱系图。",
            "",
        ]
    )
    (out_dir / "person_discovery.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a local literature review report.")
    parser.add_argument("--root", default=".", help="folder to scan")
    parser.add_argument("--out", default="literature_assistant_output", help="output folder")
    parser.add_argument("--persons", action="store_true", help="generate Person Discovery profiles")
    parser.add_argument("--person-query", default="", help="research direction for Person Discovery ranking")
    parser.add_argument("--top-people", type=int, default=16, help="number of person profiles to generate")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    out_dir = (root / args.out).resolve()
    docs = load_documents(root)
    analyze(docs, root)
    write_outputs(docs, root, out_dir)
    if args.persons or args.person_query:
        write_person_discovery_outputs(
            docs=docs,
            root=root,
            out_dir=out_dir,
            query=args.person_query,
            top_n=args.top_people,
        )
    print(f"Scanned {len(docs)} files")
    print(f"Wrote {out_dir / 'review.md'}")
    print(f"Wrote {out_dir / 'library.json'}")
    if args.persons or args.person_query:
        print(f"Wrote {out_dir / 'person_discovery.md'}")
        print(f"Wrote {out_dir / 'persons'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
