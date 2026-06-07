from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOCAL_LIBRARY_DIR = ROOT / "05_CSV文献整理与清单"
DOCS_LIBRARY_DIR = ROOT / "docs" / "literature_library"

LOCAL_MAIN = LOCAL_LIBRARY_DIR / "relevant_literature_categorized_with_local_files.csv"
LOCAL_MD = LOCAL_LIBRARY_DIR / "relevant_literature_categorized_with_local_files.md"

DOCS_CURRENT = DOCS_LIBRARY_DIR / "literature_library_current.csv"
DOCS_NEW = DOCS_LIBRARY_DIR / "new_image_literature_20260607.csv"
DOCS_MD = DOCS_LIBRARY_DIR / "literature_library_current.md"
DOCS_README = DOCS_LIBRARY_DIR / "README.md"

FIELDS = [
    "Category",
    "Year",
    "Title",
    "Authors",
    "Journal",
    "Why relevant",
    "Source files",
    "DOI",
    "URL",
    "Item Type",
    "Record type",
    "Local files",
]


NEW_RECORDS = [
    {
        "Category": "05 计算建模与机器学习：解码、仿真、闭环刺激优化",
        "Year": "2017",
        "Title": "Model-Agnostic Meta-Learning for Fast Adaptation of Deep Networks",
        "Authors": "Chelsea Finn; Pieter Abbeel; Sergey Levine",
        "Journal": "ICML / arXiv",
        "Why relevant": "元学习经典方法，适合放入AI辅助光刺激生成、少样本适应和跨动物/跨会话模型迁移的方法储备。",
        "Source files": "new image library 2026-06-07",
        "DOI": "",
        "URL": "https://arxiv.org/abs/1703.03400",
        "Item Type": "conferencePaper",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/00580e9731781f392af073865a6657a8.jpg",
    },
    {
        "Category": "04 V1-V2-V4视觉表征与层级机制：颜色、形状、皮层图谱",
        "Year": "1985",
        "Title": "The contrast sensitivity of human colour vision to red-green and blue-yellow chromatic gratings",
        "Authors": "Kathy T. Mullen",
        "Journal": "Journal of Physiology",
        "Why relevant": "颜色视觉心理物理经典文献，提供红-绿、蓝-黄通道的空间频率/对比敏感度基线，可用于设计V4颜色刺激参数。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1113/jphysiol.1985.sp015591",
        "URL": "https://pubmed.ncbi.nlm.nih.gov/3999044/",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/0078aff02564a0ddbdcaa61f50e1d850.jpg",
    },
    {
        "Category": "03 光遗传与光学脑机接口：opsin、光刺激平台、光控行为",
        "Year": "2024/2025",
        "Title": "Iso-orientation bias of layer 2/3 connections: the unifying mechanism of spontaneous, visually and optogenetically driven V1 dynamics",
        "Authors": "Tibor Rozsa; Remy Cagnol; Jan Antolik",
        "Journal": "bioRxiv preprint",
        "Why relevant": "直接连接L2/3横向连接、方向选择性、视觉诱发活动和图案化光刺激，是解释V1光刺激传播与iso-orientation招募的理论模型。",
        "Source files": "new image library 2026-06-07",
        "DOI": "",
        "URL": "https://sciencecast.org/casts/ak173u0x4mil",
        "Item Type": "preprint",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/0a43701d57f7e17b0cab649ea67c63c3.jpg",
    },
    {
        "Category": "07 基础视觉神经科学与参考书：眼动、丘脑皮层、经典背景",
        "Year": "2010/2011",
        "Title": "Bayesian Nonparametric Models",
        "Authors": "Peter Orbanz; Yee Whye Teh",
        "Journal": "Encyclopedia of Machine Learning / tutorial chapter",
        "Why relevant": "贝叶斯非参数方法参考资料，适合作为聚类、隐变量模型、文献主题建模和神经群体状态建模的统计背景。",
        "Source files": "new image library 2026-06-07",
        "DOI": "",
        "URL": "https://www.stats.ox.ac.uk/~teh/research/npbayes/OrbTeh2010a.pdf",
        "Item Type": "bookSection",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/115bd35e108e0143bfb61d6edba41904.jpg",
    },
    {
        "Category": "07 基础视觉神经科学与参考书：眼动、丘脑皮层、经典背景",
        "Year": "1999",
        "Title": "Development and Organization of Ocular Dominance Bands in Primary Visual Cortex of the Sable Ferret",
        "Authors": "E. S. Ruthazer; G. E. Baker; M. P. Stryker",
        "Journal": "Journal of Comparative Neurology",
        "Why relevant": "视觉皮层发育和眼优势带形成经典背景，可为你之前讨论的发育/可塑性脉络提供参考。",
        "Source files": "new image library 2026-06-07",
        "DOI": "",
        "URL": "https://ruthazerlab.mcgill.ca/publications/Ruthazer.Stryker.CN99.pdf",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/172b81369f1fada54cca3920b1cf11ae.jpg",
    },
    {
        "Category": "05 计算建模与机器学习：解码、仿真、闭环刺激优化",
        "Year": "2023",
        "Title": "V1T: large-scale mouse V1 response prediction using a Vision Transformer",
        "Authors": "Bryan M. Li; Isabel M. Cornacchia; Nathalie L. Rochefort; Arno Onken",
        "Journal": "Transactions on Machine Learning Research",
        "Why relevant": "用Vision Transformer预测小鼠V1自然视觉反应，适合作为视觉皮层encoding model和AI预测神经活动的关键方法文献。",
        "Source files": "new image library 2026-06-07",
        "DOI": "",
        "URL": "https://openreview.net/forum?id=qHZs2p4ZD4",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/231b96b931d9ec5b11212c513ec8a6d2.jpg",
    },
    {
        "Category": "05 计算建模与机器学习：解码、仿真、闭环刺激优化",
        "Year": "2021",
        "Title": "Evolving the olfactory system with machine learning",
        "Authors": "Peter Y. Wang; Yi Sun; Richard Axel; L. F. Abbott; Guangyu Robert Yang",
        "Journal": "Neuron",
        "Why relevant": "虽然是嗅觉系统，但展示了任务优化神经网络可自发形成类似生物回路的结构，可作为AI解释感觉系统结构的类比文献。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1016/j.neuron.2021.09.010",
        "URL": "https://doi.org/10.1016/j.neuron.2021.09.010",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/2e94d89785530b899545242d7b1a768f.jpg",
    },
    {
        "Category": "04 V1-V2-V4视觉表征与层级机制：颜色、形状、皮层图谱",
        "Year": "2018",
        "Title": "The Human Connectome Project 7 Tesla retinotopy dataset: Description and population receptive field analysis",
        "Authors": "Noah C. Benson; Keith V. Jamison; Michael J. Arcaro; An T. Vu; Matthew F. Glasser; Timothy S. Coalson; David C. Van Essen; Essa Yacoub; Kamil Ugurbil; Jonathan Winawer; Kendrick Kay",
        "Journal": "Journal of Vision",
        "Why relevant": "7T retinotopy和pRF分析的重要资源文献，可支撑V1/V2/V4 retinotopic mapping、foveal/foveolar定位和视觉假体布局设计。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1167/18.13.23",
        "URL": "https://doi.org/10.1167/18.13.23",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/36be9686d984dc76c8e9afa96c084f05.jpg",
    },
    {
        "Category": "05 计算建模与机器学习：解码、仿真、闭环刺激优化",
        "Year": "2015",
        "Title": "Learning Spatiotemporal Features with 3D Convolutional Networks",
        "Authors": "Du Tran; Lubomir Bourdev; Rob Fergus; Lorenzo Torresani; Manohar Paluri",
        "Journal": "ICCV",
        "Why relevant": "3D CNN时空特征学习经典文献，可为旋转物体、动态形状、运动方向刺激和视频神经解码提供模型背景。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1109/ICCV.2015.510",
        "URL": "https://arxiv.org/abs/1412.0767",
        "Item Type": "conferencePaper",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/43fc56568a1405fe254c015b59b9e92c.jpg",
    },
    {
        "Category": "04 V1-V2-V4视觉表征与层级机制：颜色、形状、皮层图谱",
        "Year": "1996",
        "Title": "A model of ganglion cell topography in the retina of the monkey and the application to sensory cortical scaling",
        "Authors": "P. Azzopardi; A. Cowey",
        "Journal": "Neuroscience",
        "Why relevant": "视网膜神经节细胞拓扑和皮层放大因子模型，可为V1/V4刺激点位、视野位置和皮层距离换算提供背景。",
        "Source files": "new image library 2026-06-07",
        "DOI": "",
        "URL": "",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/483f46c45d6c1e39a292b2549754ada1.jpg",
    },
    {
        "Category": "03 光遗传与光学脑机接口：opsin、光刺激平台、光控行为",
        "Year": "2014",
        "Title": "Optogenetic Assessment of Horizontal Interactions in Primary Visual Cortex",
        "Authors": "Xiaoying Huang; Yishai M. Elyada; William H. Bosking; David Fitzpatrick",
        "Journal": "Journal of Neuroscience",
        "Why relevant": "用空间图案化光遗传刺激研究V1水平连接，是你们设计图案化光刺激和解释局部-远程招募的核心背景文献。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1523/JNEUROSCI.4116-13.2014",
        "URL": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3972723/",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/4d880189e9440fa464ff4454efcd4928.jpg | 文献阅读_6/文献库/8f0ba888ecab6e33d081aa955a4602a9.jpg",
    },
    {
        "Category": "04 V1-V2-V4视觉表征与层级机制：颜色、形状、皮层图谱",
        "Year": "2000",
        "Title": "Parallel Pathways for Spectral Coding in Primate Retina",
        "Authors": "Dennis M. Dacey",
        "Journal": "Annual Review of Neuroscience",
        "Why relevant": "灵长类视网膜光谱编码并行通路综述，适合连接视网膜颜色机制、V1颜色输入和V4颜色表征。",
        "Source files": "new image library 2026-06-07",
        "DOI": "",
        "URL": "https://daceyretinalab.org/publications/landing/",
        "Item Type": "review",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/4e509e4f83083190ee4ea863f8ab3235.jpg",
    },
    {
        "Category": "07 基础视觉神经科学与参考书：眼动、丘脑皮层、经典背景",
        "Year": "2012",
        "Title": "Matrix Calculus: Derivation and Simple Application",
        "Authors": "Hu Pili",
        "Journal": "technical note",
        "Why relevant": "矩阵求导参考资料，适合支撑回归、PCA、PLS、神经解码和优化模型推导。",
        "Source files": "new image library 2026-06-07",
        "DOI": "",
        "URL": "",
        "Item Type": "technicalReport",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/66973a82dfb0b19594bf4bb12543dcad.jpg",
    },
    {
        "Category": "04 V1-V2-V4视觉表征与层级机制：颜色、形状、皮层图谱",
        "Year": "1993",
        "Title": "Color, contrast sensitivity, and the cone mosaic",
        "Authors": "David R. Williams; David H. Brainard; Michael J. McMahon; Ivan Navarro",
        "Journal": "Proceedings of the National Academy of Sciences",
        "Why relevant": "连接颜色对比敏感度与视锥采样/锥体马赛克，为颜色刺激设计和视网膜限制因素提供基础。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1073/pnas.90.21.9770",
        "URL": "https://pmc.ncbi.nlm.nih.gov/articles/PMC47655/",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/703dca781e56caa502057ad8d276c4a9.jpg",
    },
    {
        "Category": "04 V1-V2-V4视觉表征与层级机制：颜色、形状、皮层图谱",
        "Year": "1991",
        "Title": "Human peripheral spatial resolution for achromatic and chromatic stimuli: limits imposed by optical and retinal factors",
        "Authors": "Stephen J. Anderson; Kathy T. Mullen; Robert F. Hess",
        "Journal": "Journal of Physiology",
        "Why relevant": "中心-外周视觉分辨率、色觉/亮度刺激空间分辨率限制的经典心理物理文献，可辅助选择刺激大小、偏心度和颜色条件。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1113/jphysiol.1991.sp018781",
        "URL": "https://doi.org/10.1113/jphysiol.1991.sp018781",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/85dc5d770120f96cae2259b069c0fc95.jpg",
    },
    {
        "Category": "04 V1-V2-V4视觉表征与层级机制：颜色、形状、皮层图谱",
        "Year": "1993",
        "Title": "Efficiency in detection of isoluminant and isochromatic interference fringes",
        "Authors": "Nobutoshi Sekiguchi; David R. Williams; David H. Brainard",
        "Journal": "Journal of the Optical Society of America A",
        "Why relevant": "隔离亮度/等亮颜色刺激并分析理想观察者效率，有助于设计V4颜色任务时控制亮度伪影。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1364/JOSAA.10.002118",
        "URL": "https://opg.optica.org/josaa/abstract.cfm?uri=josaa-10-10-2118",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/91a7652c6ab6d8a9cf82614a9bc91018.jpg | 文献阅读_6/文献库/db08c2141f9ebb6aef440ae325d2bdb9.jpg",
    },
    {
        "Category": "04 V1-V2-V4视觉表征与层级机制：颜色、形状、皮层图谱",
        "Year": "2007",
        "Title": "The machinery of colour vision",
        "Authors": "Samuel G. Solomon; Peter Lennie",
        "Journal": "Nature Reviews Neuroscience",
        "Why relevant": "颜色视觉机制综述，适合作为V4颜色表征、cone-opponent通路和皮层颜色加工的入门综述。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1038/nrn2094",
        "URL": "https://doi.org/10.1038/nrn2094",
        "Item Type": "review",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/91e157013c53285b2c01e3376dff3c31.jpg",
    },
    {
        "Category": "04 V1-V2-V4视觉表征与层级机制：颜色、形状、皮层图谱",
        "Year": "2007",
        "Title": "The length of Henle fibers in the human retina and a model of ganglion receptive field density in the visual field",
        "Authors": "Neville Drasdo; C. A. Millican; C. L. Katholi; C. A. Curcio",
        "Journal": "Vision Research",
        "Why relevant": "提供人类视网膜到视野的神经节细胞/感受野密度模型，可作为retinotopy、皮层放大和视觉假体布局的基础参数文献。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1016/j.visres.2007.01.007",
        "URL": "https://doi.org/10.1016/j.visres.2007.01.007",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/d41ee9cc65ad4d3512346b486f494c90.jpg",
    },
    {
        "Category": "01 核心视觉脑机接口：皮层写入、形状/字母/磷光点知觉",
        "Year": "2025",
        "Title": "Optimal placement of high-channel visual prostheses in human retinotopic visual cortex",
        "Authors": "Niklas H. van Hoof; Merve Dogan; Chen Chen; Omid A. Khosravi; Pieter R. Roelfsema",
        "Journal": "Journal of Neural Engineering",
        "Why relevant": "高通道视觉皮层假体的电极布局与retinotopic cortex优化，非常贴近视觉BCI、形状写入和刺激位点选择。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1088/1741-2552/adaeef",
        "URL": "https://doi.org/10.1088/1741-2552/adaeef",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/e653b9ab95c61c380d932bf896dbe5cf.jpg",
    },
    {
        "Category": "04 V1-V2-V4视觉表征与层级机制：颜色、形状、皮层图谱",
        "Year": "2025",
        "Title": "Multiple loci for foveolar vision in macaque monkey visual cortex",
        "Authors": "Miaozhen Qian; Jiahong Wang; Yang Gao; Jing Chen; Jia Ming Hu; Anna Wang Roe; Xiaotong Zhang; others",
        "Journal": "Nature Neuroscience",
        "Why relevant": "发现猕猴中央凹/小凹视觉在V1-V4/TEO存在多个皮层位点和foveolar core，是你们做V4颜色/形状/高精细视觉表征的重要新背景。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1038/s41593-024-01810-4",
        "URL": "https://www.nature.com/articles/s41593-024-01810-4",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/ebf1946f5a52285a1c431bac35f464d2.jpg",
    },
    {
        "Category": "04 V1-V2-V4视觉表征与层级机制：颜色、形状、皮层图谱",
        "Year": "2022",
        "Title": "Perceptual hue, lightness, and chroma are represented in a multidimensional functional anatomical map in macaque V1",
        "Authors": "Ming Li; Niansheng Ju; Rundong Jiang; Fang Liu; Hongfei Jiang; Stephen Macknik; Susana Martinez-Conde; Shiming Tang",
        "Journal": "Progress in Neurobiology",
        "Why relevant": "直接研究猕猴V1中hue、lightness、chroma的功能解剖图谱，是V4颜色课题前端输入表征的关键背景。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1016/j.pneurobio.2022.102251",
        "URL": "https://doi.org/10.1016/j.pneurobio.2022.102251",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/f0d07d1ed2153a534fdb666d5521b974.jpg",
    },
    {
        "Category": "07 基础视觉神经科学与参考书：眼动、丘脑皮层、经典背景",
        "Year": "2005",
        "Title": "The Reentry Hypothesis: The Putative Interaction of the Frontal Eye Field, Ventrolateral Prefrontal Cortex, and Areas V4, IT for Attention and Eye Movement",
        "Authors": "Fred H. Hamker",
        "Journal": "Cerebral Cortex",
        "Why relevant": "注意、眼动、FEF-V4/IT交互的理论背景，可用于解释视觉任务中眼动/注意对V4活动和行为的影响。",
        "Source files": "new image library 2026-06-07",
        "DOI": "",
        "URL": "",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/fa655b523f441ee76682f660db8fcce7.jpg",
    },
    {
        "Category": "05 计算建模与机器学习：解码、仿真、闭环刺激优化",
        "Year": "2020",
        "Title": "Systematic Integration of Structural and Functional Data into Multi-scale Models of Mouse Primary Visual Cortex",
        "Authors": "Yazan N. Billeh; Binghuang Cai; S. L. Gratiy; Kael Dai; R. Iyer; Nathan W. Gouwens; Reza Abbasi-Asl; X. Jia; Joshua H. Siegle; Shawn Olsen; Christof Koch; Stefan Mihalas; Anton Arkhipov",
        "Journal": "Neuron",
        "Why relevant": "将结构、细胞类型和功能数据整合为小鼠V1多尺度模型，是构建皮层网络仿真和解释刺激传播的关键计算背景。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1016/j.neuron.2020.01.040",
        "URL": "https://doi.org/10.1016/j.neuron.2020.01.040",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/ff735fbef364e33b616f2580cfc9f373.jpg",
    },
    {
        "Category": "05 计算建模与机器学习：解码、仿真、闭环刺激优化",
        "Year": "2022",
        "Title": "A data-based large-scale model for primary visual cortex enables brain-like robust and versatile visual processing",
        "Authors": "Guozhang Chen; Franz Scherr; Wolfgang Maass",
        "Journal": "Science Advances",
        "Why relevant": "基于V1大规模生物模型完成多种视觉任务，适合连接神经网络仿真、L5 readout和行为解码。",
        "Source files": "new image library 2026-06-07",
        "DOI": "10.1126/sciadv.abq7592",
        "URL": "https://doi.org/10.1126/sciadv.abq7592",
        "Item Type": "journalArticle",
        "Record type": "Image-derived metadata",
        "Local files": "文献阅读_6/文献库/ff735fbef364e33b616f2580cfc9f373.jpg",
    },
]


IMAGE_INVENTORY = [
    ("00580e9731781f392af073865a6657a8.jpg", "confirmed_unique", "Model-Agnostic Meta-Learning for Fast Adaptation of Deep Networks", "05 计算建模与机器学习", "title page"),
    ("0078aff02564a0ddbdcaa61f50e1d850.jpg", "confirmed_unique", "The contrast sensitivity of human colour vision to red-green and blue-yellow chromatic gratings", "04 V1-V2-V4视觉表征与层级机制", "title page"),
    ("0a43701d57f7e17b0cab649ea67c63c3.jpg", "confirmed_unique", "Iso-orientation bias of layer 2/3 connections", "03 光遗传与光学脑机接口", "preprint title page"),
    ("115bd35e108e0143bfb61d6edba41904.jpg", "confirmed_unique", "Bayesian Nonparametric Models", "07 基础视觉神经科学与参考书", "chapter/tutorial page"),
    ("172b81369f1fada54cca3920b1cf11ae.jpg", "confirmed_unique", "Development and Organization of Ocular Dominance Bands in Primary Visual Cortex of the Sable Ferret", "07 基础视觉神经科学与参考书", "title page"),
    ("182e227dd54be6e92608d44528761c91.jpg", "needs_review", "Unidentified body/figure page", "08 本地散落文献", "not a clear title page"),
    ("1efad0b7a42f690bac7fb00d54e9bc21.jpg", "duplicate_or_body_page", "ChR2 / optogenetic activation body page", "03 光遗传与光学脑机接口", "likely related to existing optogenetics paper; title not visible"),
    ("231b96b931d9ec5b11212c513ec8a6d2.jpg", "confirmed_unique", "V1T: large-scale mouse V1 response prediction using a Vision Transformer", "05 计算建模与机器学习", "title page"),
    ("2456a1d75201c4997f05b90bc13596d9.jpg", "duplicate_or_body_page", "ChR2 / localized activation body page", "03 光遗传与光学脑机接口", "title not visible"),
    ("259b9c50cea16ff3716fa5665970111b.jpg", "duplicate_or_body_page", "Human peripheral spatial resolution body page", "04 V1-V2-V4视觉表征与层级机制", "likely page from Anderson/Mullen/Hess 1991"),
    ("2e94d89785530b899545242d7b1a768f.jpg", "confirmed_unique", "Evolving the olfactory system with machine learning", "05 计算建模与机器学习", "title page; lower page also shows Billeh 2020 stack"),
    ("30ce68aa83d34e8169a754661228bc7f.jpg", "duplicate_or_body_page", "V1T / model workflow body page", "05 计算建模与机器学习", "title not visible"),
    ("36be9686d984dc76c8e9afa96c084f05.jpg", "confirmed_unique", "The Human Connectome Project 7 Tesla retinotopy dataset", "04 V1-V2-V4视觉表征与层级机制", "title page"),
    ("3ea4915421f8726963179eb81c6f60e4.jpg", "needs_review", "Ideal observer / psychophysics body page", "08 本地散落文献", "not a clear title page"),
    ("428c682afaa4c7bda5665f1214a861e9.jpg", "duplicate_or_body_page", "Ganglion cell receptive field density appendix/model page", "04 V1-V2-V4视觉表征与层级机制", "likely related to retina topography papers"),
    ("43fc56568a1405fe254c015b59b9e92c.jpg", "confirmed_unique", "Learning Spatiotemporal Features with 3D Convolutional Networks", "05 计算建模与机器学习", "title page"),
    ("483f46c45d6c1e39a292b2549754ada1.jpg", "confirmed_unique", "A model of ganglion cell topography in the retina of the monkey and the application to sensory cortical scaling", "04 V1-V2-V4视觉表征与层级机制", "title page"),
    ("4d880189e9440fa464ff4454efcd4928.jpg", "confirmed_unique", "Optogenetic Assessment of Horizontal Interactions in Primary Visual Cortex", "03 光遗传与光学脑机接口", "title page, upside down"),
    ("4e509e4f83083190ee4ea863f8ab3235.jpg", "confirmed_unique", "Parallel Pathways for Spectral Coding in Primate Retina", "04 V1-V2-V4视觉表征与层级机制", "title page"),
    ("66973a82dfb0b19594bf4bb12543dcad.jpg", "confirmed_unique", "Matrix Calculus: Derivation and Simple Application", "07 基础视觉神经科学与参考书", "technical note title page"),
    ("6ca750366b4362237f220af4e6f65bf4.jpg", "duplicate_or_body_page", "Color contrast sensitivity body page", "04 V1-V2-V4视觉表征与层级机制", "title not visible"),
    ("703dca781e56caa502057ad8d276c4a9.jpg", "confirmed_unique", "Color, contrast sensitivity, and the cone mosaic", "04 V1-V2-V4视觉表征与层级机制", "title page, upside down"),
    ("7c653247d656cab1000cc5b7ed9421da.jpg", "needs_review", "Retina / contrast model figure page", "08 本地散落文献", "not a clear title page"),
    ("85dc5d770120f96cae2259b069c0fc95.jpg", "confirmed_unique", "Human peripheral spatial resolution for achromatic and chromatic stimuli", "04 V1-V2-V4视觉表征与层级机制", "title page"),
    ("87b7b9829284112ba948f3d77c9f92.jpg", "duplicate_or_body_page", "Reference page from color vision paper", "04 V1-V2-V4视觉表征与层级机制", "references only"),
    ("8f0ba888ecab6e33d081aa955a4602a9.jpg", "duplicate_or_body_page", "Optogenetic Assessment body page", "03 光遗传与光学脑机接口", "same theme as Huang et al. 2014"),
    ("91a7652c6ab6d8a9cf82614a9bc91018.jpg", "confirmed_unique", "Efficiency in detection of isoluminant and isochromatic interference fringes", "04 V1-V2-V4视觉表征与层级机制", "title page"),
    ("91e157013c53285b2c01e3376dff3c31.jpg", "confirmed_unique", "The machinery of colour vision", "04 V1-V2-V4视觉表征与层级机制", "review title page"),
    ("9fcc7d573542c17e968fd21ff9f0408e.jpg", "duplicate_or_body_page", "Ideal observer / color psychophysics body page", "04 V1-V2-V4视觉表征与层级机制", "title not visible"),
    ("af0a7a5581b184a7f8f36bf5c03769a0.jpg", "duplicate_or_body_page", "Visual acuity / contrast sensitivity methods page", "04 V1-V2-V4视觉表征与层级机制", "title not visible"),
    ("c017a8c9af0a1ff242cf6356f65c263a.jpg", "duplicate_or_body_page", "Color vision contrast body page", "04 V1-V2-V4视觉表征与层级机制", "title not visible"),
    ("c26f0499abece91f96b0f78282003265.jpg", "duplicate_or_body_page", "Retinal ganglion/cone ratio body page", "04 V1-V2-V4视觉表征与层级机制", "title not visible"),
    ("cbf15ce0d8fb73c38bf03f889b062702.jpg", "needs_review", "Visual field/retinotopy body page", "08 本地散落文献", "not a clear title page"),
    ("d41ee9cc65ad4d3512346b486f494c90.jpg", "confirmed_unique", "The length of Henle fibers in the human retina and a model of ganglion receptive field density in the visual field", "04 V1-V2-V4视觉表征与层级机制", "title page"),
    ("db08c2141f9ebb6aef440ae325d2bdb9.jpg", "duplicate_or_body_page", "Efficiency in detection of isoluminant and isochromatic interference fringes", "04 V1-V2-V4视觉表征与层级机制", "duplicate title page"),
    ("e653b9ab95c61c380d932bf896dbe5cf.jpg", "confirmed_unique", "Optimal placement of high-channel visual prostheses in human retinotopic visual cortex", "01 核心视觉脑机接口", "title page"),
    ("ebf1946f5a52285a1c431bac35f464d2.jpg", "confirmed_unique", "Multiple loci for foveolar vision in macaque monkey visual cortex", "04 V1-V2-V4视觉表征与层级机制", "title page, upside down"),
    ("f0d07d1ed2153a534fdb666d5521b974.jpg", "confirmed_unique", "Perceptual hue, lightness, and chroma are represented in a multidimensional functional anatomical map in macaque V1", "04 V1-V2-V4视觉表征与层级机制", "title page"),
    ("fa655b523f441ee76682f660db8fcce7.jpg", "confirmed_unique", "The Reentry Hypothesis", "07 基础视觉神经科学与参考书", "title page"),
    ("ff735fbef364e33b616f2580cfc9f373.jpg", "mixed_stack", "Stack image: Billeh 2020; Chen 2022; Finn 2017", "05 计算建模与机器学习", "multiple visible title pages in one photo"),
]


def read_existing(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return [{key: row.get(key, "") for key in FIELDS} for row in csv.DictReader(f)]


def write_csv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})


def make_markdown(rows: list[dict[str, str]]) -> str:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["Category"]].append(row)
    lines = [
        "# 视觉光遗传与BCI相关文献库",
        "",
        "更新时间：2026-06-07",
        "",
        "这份清单整合了旧的分类文献库和 `文献阅读_6/文献库` 中 40 张新截图识别出的文献。CSV 版适合导入 Excel、Zotero 或后续文献助手；Markdown 版适合快速浏览。",
        "",
    ]
    for category in sorted(grouped):
        items = sorted(grouped[category], key=lambda r: (r.get("Year", ""), r.get("Title", "")))
        lines.append(f"## {category}")
        lines.append("")
        for item in items:
            year = item.get("Year", "")
            title = item.get("Title", "")
            authors = item.get("Authors", "")
            journal = item.get("Journal", "")
            doi = item.get("DOI", "")
            url = item.get("URL", "")
            why = item.get("Why relevant", "")
            link = f" DOI: {doi}" if doi else ""
            if url:
                link += f" | {url}"
            lines.append(f"- **{title}** ({year})")
            lines.append(f"  - Authors/Venue: {authors}; {journal}{link}")
            lines.append(f"  - Why relevant: {why}")
        lines.append("")
    return "\n".join(lines)


def make_readme() -> str:
    return """# Literature Library

This folder is the GitHub-friendly version of the local classified literature library.

Files:

- `literature_library_current.csv`: merged current library, including earlier classified literature and newly identified image-based papers from 2026-06-07.
- `literature_library_current.md`: readable Markdown view of the same library.
- `new_image_literature_20260607.csv`: per-image inventory for the 40 JPG files in `文献阅读_6/文献库`.

Notes:

- The original JPG/PDF/PPT files are not uploaded by default because the repository ignores large local research assets.
- `Local files` preserves the original local path fragment so the source image can be found on this computer.
- Rows marked as `Image-derived metadata` should be checked again if you need formal citation-quality metadata.
"""


def main() -> None:
    existing = read_existing(LOCAL_MAIN)
    existing_titles = {row["Title"].strip().lower() for row in existing if row.get("Title")}

    merged = list(existing)
    added = []
    for record in NEW_RECORDS:
        title_key = record["Title"].strip().lower()
        if title_key not in existing_titles:
            merged.append(record)
            added.append(record)
            existing_titles.add(title_key)

    merged = sorted(merged, key=lambda r: (r.get("Category", ""), r.get("Year", ""), r.get("Title", "")))

    write_csv(LOCAL_MAIN, merged, FIELDS)
    LOCAL_MD.parent.mkdir(parents=True, exist_ok=True)
    LOCAL_MD.write_text(make_markdown(merged), encoding="utf-8")

    write_csv(DOCS_CURRENT, merged, FIELDS)
    DOCS_MD.write_text(make_markdown(merged), encoding="utf-8")
    DOCS_README.write_text(make_readme(), encoding="utf-8")

    image_fields = ["Source image", "Status", "Matched title", "Category", "Notes"]
    image_rows = [
        {
            "Source image": image,
            "Status": status,
            "Matched title": title,
            "Category": category,
            "Notes": notes,
        }
        for image, status, title, category, notes in IMAGE_INVENTORY
    ]
    write_csv(DOCS_NEW, image_rows, image_fields)

    print(f"Existing rows: {len(existing)}")
    print(f"Added rows: {len(added)}")
    print(f"Merged rows: {len(merged)}")
    print(f"Wrote: {LOCAL_MAIN}")
    print(f"Wrote: {DOCS_CURRENT}")
    print(f"Wrote: {DOCS_NEW}")


if __name__ == "__main__":
    main()
