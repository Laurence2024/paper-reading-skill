# Paper Reading Skill

> WorkBuddy Skill — 生物医学药学及自然科学领域文献精读工具

面向生物学、医学、药学及自然科学（基础化学、公共卫生等）领域的学术文献，提供从文献获取到结构化精读报告的完整工作流。报告以**准确、客观、有依据**为核心准则，严格区分事实与推论，并支持与 **Zotero** 联动写回精读卡片。

---

## 功能特性

### 文献获取
- **多种输入方式**：文献标题、DOI 号、或直接上传 PDF/Word 原文文档
- **自动全网检索**：通过学术数据库、PMC、Europe PMC 等开放获取源自动下载全文
- **Zotero 集成**：自动匹配 Zotero 库中已有文献条目

### 图表智能裁切
- **只保留"图+图注"**：自动去除页眉、正文段落、页脚，每张图完整保留面板字母、坐标轴、刻度、统计标记、比例尺、图例、分子量标记等所有标注
- **忠实于文献原文**：图表内容不做任何修改、裁剪或裁切
- **自动定位图注**：通过 PDF structure JSON 精确定位 "Figure N" 图注坐标
- **纯图页支持**：机制总图等无图注的全页图像可通过参数手动指定裁切
- **零第三方依赖**：裁切脚本仅使用 Python 标准库 + Windows GDI+

### 结构化精读报告（8 部分）

| 部分 | 名称 | 说明 |
|------|------|------|
| 1 | 摘要翻译 | 准确详实的中文翻译（不计入字数限制） |
| 2 | 研究背景与科学问题 | 领域现状、核心问题、研究意义 |
| 3 | 研究方法与实验设计 | 方法概述及设计合理性评估 |
| 4 | 关键结果与图表解读 | 图片嵌入为主，图文对应解读（核心部分） |
| 5 | 作者结论 | 区分明确结论与推测结论 |
| 6 | 批判性思考 | 不足/存疑/需完善/建议（核心部分） |
| 7 | 应用前景与启发思考 | 应用方向、借鉴启发 |
| 8（可选） | 与个人研究的关联分析 | 仅当用户主动提供研究方向时启用 |

### 证据置信度标注
报告关键论述旁标注证据来源等级：
- `[原文]` — 直接来自文献原文的事实陈述
- `[图表数据]` — 基于图表数据得出的判断
- `[推论]` — 分析者基于证据的合理推断，须附依据
- `[存疑]` — 证据不足或存在争议的判断

### 关键术语表
自动提取文献中的专业术语/缩写（如 CRISPR-Cas9、ELISA、IC50、ORR 等），给出简明中文解释，降低跨方向阅读门槛。

### 相关文献推荐
基于当前精读文献的研究方向，自动推荐 3~5 篇高度相关文献，优先推荐近 3 年高引或高水平期刊文献，每篇附推荐理由。

### Zotero 联动
- 精读报告完成后同步生成结构化精读卡片
- 按 DOI 优先、标题次之匹配 Zotero 库中条目
- 将精读卡片作为子笔记（child note）写回对应条目

### 质量准则
- **准确性红线**：所有事实性陈述忠实于文献原文，不得篡改、臆造
- **全面且精炼**：内容全面完整，专业表述，杜绝赘述（精炼 ≠ 省略）
- **事实与推论分离**：所有推论/猜想必须明确标注并附依据
- **篇幅控制**：分析正文 ≤ 2000 字（摘要翻译、图表图片、术语表、文献推荐不计入）

---

## 安装方法

详细的安装步骤请参阅 **[INSTALL.md](INSTALL.md)**，包含环境要求验证、三种安装方式（下载 ZIP / Git Clone / WorkBuddy 安装）、安装验证、Zotero 联动配置和常见问题排查。

### 快速开始

1. **环境要求**：WorkBuddy 5.x + Python 3.8~3.12 + Windows 10+
2. **下载**：`git clone https://github.com/Laurence2024/paper-reading-skill.git paper-reading`
3. **放置**：将 `paper-reading` 文件夹放到 `C:\Users\<你的用户名>\.workbuddy\skills\` 下
4. **重启** WorkBuddy
5. **验证**：对话中输入 `精读这篇文献，<DOI>`

> 完整步骤和故障排查见 [INSTALL.md](INSTALL.md)。

### 前置依赖

| 依赖 | 必需性 | 说明 |
|------|--------|------|
| [WorkBuddy](https://www.workbuddy.cn) | 必需 | 桌面端 5.x 及以上 |
| workbuddy-pdf skill | 必需 | WorkBuddy 内置，用于 PDF 渲染和结构提取 |
| Python 3.8~3.12 | 必需 | 裁切脚本仅用标准库，无需第三方包（不支持 3.13） |
| Windows GDI+ | 必需 | 系统自带（gdiplus.dll），用于图片裁切 |
| Zotero + Zotero MCP 连接器 | 可选 | 用于精读卡片写回 |

---

## 使用方法

### 基本用法

在 WorkBuddy 对话中提供文献信息并表达精读意图：

```
精读这篇文献，10.1002/jcsm.12867
```

或直接上传 PDF：

```
精读这个 PDF
```

### 带个人研究关联分析

```
精读该文章，10.1002/jcsm.12867。我计划要开发IL-6靶点关于肌肉疾病模型的体外实验方法，帮我分析可参考性
```

### 触发词

精读、文献精读、paper reading、深度阅读文献、解读文献、分析这篇 paper、精读 DOI、精读标题、精读 PDF、精读文档

---

## 文件结构

```
paper-reading/
├── SKILL.md                              # 主文件：触发条件、工作流程、报告结构、质量准则
├── INSTALL.md                            # 安装指南（详细步骤、环境要求、FAQ）
├── LICENSE                               # MIT 许可证
├── README.md                             # 本文件
├── references/
│   ├── report_structure_guide.md         # 报告各部分详细格式、证据标注规范、批判检查清单
│   ├── figure_extraction_guide.md        # 图表提取完整工作流（技术详述）
│   ├── figure_extraction_manual.md       # 图表提取操作手册（快速参考，含验证清单）
│   └── zotero_integration.md             # Zotero 联动工作流、精读卡片结构
└── scripts/
    └── crop_figures.py                   # 图表裁切脚本（Python 标准库 + GDI+）
```

---

## 图表裁切工作流

```
PDF 文件
  │
  ├─ workbuddy-pdf -f png --dpi 200     → 全页 PNG（保留所有矢量标注）
  ├─ workbuddy-pdf -f structure --json  → 结构 JSON（文本块精确坐标）
  │
  └─ python crop_figures.py <json> <png_dir> <output_dir> --dpi 200
        │
        ├─ 自动裁切有图注页面 → fig1~figN_cropped.png
        ├─ 提示无文本块页面 → ViewImage 确认 → --pure-figure-pages 指定
        │
        └─ ViewImage 验证 → 嵌入报告
```

### 裁切脚本用法

```bash
python crop_figures.py <structure_json> <png_pages_dir> <output_dir> [--dpi 200] [--pure-figure-pages "11:7"]
```

| 参数 | 说明 |
|------|------|
| `structure_json` | workbuddy-pdf `-f structure --json` 的输出路径 |
| `png_pages_dir` | workbuddy-pdf `-f png --dpi <N>` 的输出目录 |
| `output_dir` | 裁切后图片输出目录 |
| `--dpi N` | 渲染 DPI（默认 200，需与全页渲染一致） |
| `--pure-figure-pages` | 手动指定无图注的纯图页，格式 `page_idx:fig_num`，多页逗号分隔 |

---

## 领域范围

- **核心领域**：生物学、医学、药学（含生物化学、临床医学、药理学、分子生物学、转化医学等）
- **扩展领域**：基础化学、公共卫生及其他自然科学相关学科

---

## 贡献指南

欢迎提交 Issue 和 Pull Request 来改进本 skill。以下是常见的改进方向：

1. **图表裁切算法优化**：针对不同期刊版式调整裁切参数
2. **跨平台支持**：当前裁切脚本依赖 Windows GDI+，欢迎补充 macOS/Linux 支持
3. **报告结构优化**：调整报告各部分内容要求
4. **新功能**：如引用网络分析、方法论对比等
5. **领域扩展**：适配更多学科领域的特殊需求

### 开发说明

- 裁切脚本 `scripts/crop_figures.py` 仅使用 Python 标准库（json, re, os, ctypes, sys, argparse）
- 不依赖 PIL/PyMuPDF/numpy 等第三方库
- Windows 平台使用 GDI+（gdiplus.dll）进行图片加载和保存
- 详细工作流参见 `references/figure_extraction_guide.md` 和 `references/figure_extraction_manual.md`

---

## 许可证

[MIT License](LICENSE)
