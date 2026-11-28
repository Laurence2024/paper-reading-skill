# 图表提取指南

本文件定义 paper-reading skill 从 PDF 中自动提取图表图片的完整工作流——**只保留"图+图注"，去除页眉、正文段落和页脚**。

---

## 总体原则

1. 精读报告第 4 部分（关键结果与图表解读）**必须优先以图片形式嵌入图表**。
2. **图表必须严格忠实于文献原文**——完整保留所有标注信息，包括：面板字母（A/B/C/D）、坐标轴标签、刻度值、单位、误差线、统计学显著性标记（*/**/***）、比例尺（scale bar）、图例（legend）、颜色编码、分子量标记（MW/kDa）、Figure 图注全文等。
3. **每张图只保留"图 + 图注"**——裁掉页眉、正文段落（Results/Discussion 等两栏文字）、页脚/期刊信息。图片下方报告中的文字解读保留。
4. **不做任何修改、裁剪或裁切**图表内容本身——裁切只针对页面边距区域（页眉上方、正文段落、页脚），图表及其图注的任何部分不得裁掉。
5. 仅在图片提取确实失败时，才使用结构化文字描述作为替代，并注明原因。

---

## 图表提取工作流

### 第 1 步：获取 PDF 文件（按优先级）

| 优先级 | 来源 | 获取方式 |
|--------|------|---------|
| 1 | 用户直接上传的 PDF | 直接使用用户提供的文件路径 |
| 2 | Zotero 附件中的 PDF | 通过 Zotero MCP `get_content` 获取内容；通过本地 Zotero 存储路径获取 PDF 文件 |
| 3 | 开放获取下载 | 从作者机构仓库、edoc、PMC、Europe PMC 等开放获取源下载 |

**Zotero PDF 文件定位：**
- Zotero 本地存储路径通常为：`C:/Users/<username>/Zotero/storage/<attachmentKey>/`
- 若本地存储为空（云同步未下载），需从开放获取源下载
- 通过 Zotero MCP `search_library` 检索文献获取 `attachmentKey`

**开放获取 PDF 下载：**
- 检索文献 DOI 后，尝试以下来源（按速度和成功率排序）：
  1. 作者机构仓库（如 edoc.mdc-berlin.de）
  2. Europe PMC: `https://europepmc.org/backend/ptpmcrender.cgi?accid=PMC<id>`
  3. PMC: `https://www.ncbi.nlm.nih.gov/pmc/articles/PMC<id>/pdf/`
  4. Wiley/期刊官网（可能有 Cloudflare 防护）
- 下载命令：`curl -L -C - -o "<output.pdf>" --max-time 300 -H "User-Agent: Mozilla/5.0" "<url>"`
- 断点续传：使用 `-C -` 参数，可在中断后继续下载
- 验证：检查文件头是否为 `%PDF-`（`head -c 5 <file>`），文件大小是否合理（通常 > 1MB）

### 第 2 步：全页渲染为 PNG + 提取结构 JSON（核心步骤）

**前提：** workbuddy-pdf skill 已安装（WorkBuddy 内置 skill）

**需要同时生成两类输出：**
1. **全页 PNG 图片**（用于裁切源图）
2. **structure JSON**（用于精确定位图注位置，指导裁切）

**命令（Git Bash）：**
```bash
PDF_SKILL_DIR="D:/Softwares/WorkBuddy/versions/<version>/resources/app.asar.unpacked/resources/plugins/workbuddy-builtin/skills/workbuddy-pdf"

# 渲染全页 PNG（200 DPI）
mkdir -p /tmp/pdf_pages
sh "$PDF_SKILL_DIR/scripts/run.sh" "<pdf_path>" "/tmp/pdf_pages" -f png --dpi 200

# 提取结构 JSON（含每个文本块的精确坐标）
mkdir -p /tmp/pdf_structure
sh "$PDF_SKILL_DIR/scripts/run.sh" "<pdf_path>" "/tmp/pdf_structure/structure.json" -f structure --json
```

**参数说明：**
- `-f png --dpi 200`：渲染整页为 PNG。200 DPI 在清晰度和文件大小间取得平衡。
- `-f structure --json`：输出 JSON 结构，含每个文本块的 `source.box: {x, y, width, height}` 和 `page`，用于精确定位"Figure N"图注位置。
- **必须两者都用**：PNG 提供图像源，JSON 提供裁切坐标依据。

**输出：**
- `/tmp/pdf_pages/page-0001.png`、`page-0002.png`、... ：每页一张 PNG
- `/tmp/pdf_structure/structure.json`：结构化文本块坐标数据

### 第 3 步：运行裁切脚本（自动裁切有图注的页面）

**脚本位置：** `skills/paper-reading/scripts/crop_figures.py`

**工作原理：**
1. 解析 structure JSON，定位所有以 "Figure N" 开头的图注块的精确坐标
2. 检测图注延续块（以 "A)" "B)" 等 panel 标签开头、紧邻图注之后的 block）
3. 裁切区域 = `[页眉下方 55pt, 图注结束后第一个正文段落开始处]`
4. 跳过顶部两栏正文延续（从上一页延续过来的 Results 段落）
5. 无图注的纯图页（如机制总图）用固定比例处理

**命令（Git Bash，调用 python）：**
```bash
python "C:/Users/<username>/.workbuddy/skills/paper-reading/scripts/crop_figures.py" \
  "/tmp/pdf_structure/structure.json" \
  "/tmp/pdf_pages" \
  "<report_dir>/figures" \
  --dpi 200
```

**脚本会自动：**
- 裁切所有有 "Figure N" 图注的页面，输出 `figN_cropped.png`
- 提示无文本块的页面（可能是纯图页/机制图），列出 page index 供确认

**脚本输出示例：**
```
找到 6 个 Figure 图注:
  Figure 1 (page 4): ...
  ...
Figure 1 (page 4): crop=[top=55.0pt(152px), bottom=718.6pt(1996px)]
...
[提示] 以下页面无文本块（可能是纯图页/机制图），未自动裁切:
  page 11 (page-0012.png) - 如需裁切，用 --pure-figure-pages 11:<fig_num> 指定
  ...
=== 完成: 成功 6 张, 失败 0 张 ===
```

### 第 4 步：确认并裁切纯图页（机制总图等）

部分文献的最后一张图是全页机制总图（如 "Figure 7: 机制示意图"），这类页面通常**无文本块**（纯图像），structure JSON 无法检测到图注。

**处理流程：**
1. 查看脚本输出的"[提示]"列表
2. 用 **ViewImage** 查看这些页面，确认是否为图表页：
   ```
   ViewImage(image_path="/tmp/pdf_pages/page-0012.png",
             query="这是否是一个完整的机制示意图/图表页？页面上是否有正文段落？")
   ```
3. 确认是纯图页后，用 `--pure-figure-pages` 参数重新运行脚本：
   ```bash
   python "C:/Users/<username>/.workbuddy/skills/paper-reading/scripts/crop_figures.py" \
     "/tmp/pdf_structure/structure.json" \
     "/tmp/pdf_pages" \
     "<report_dir>/figures" \
     --dpi 200 \
     --pure-figure-pages "11:7"
   ```
   - 格式：`page_index:figure_num`（page_index 为 0-based）
   - 多页用逗号分隔：`"11:7,15:8"`
   - 纯图页使用固定比例裁切：顶部 41%（正文结束）至底部 94%（页脚开始前）

### 第 5 步：验证裁切效果（必须执行）

用 **ViewImage** 检查每张裁切后的图片，确认以下要点：

**验证清单：**
- [ ] 面板字母（A, B, C, D...）完整可见，未被裁切
- [ ] 坐标轴标签和刻度值可见
- [ ] 误差线和统计学显著性标记（*, **, ***）可见
- [ ] 比例尺（scale bar）和单位标注可见
- [ ] 图例（legend）颜色说明可见
- [ ] 分子量标记（MW/kDa）可见（Western blot 图）
- [ ] Figure 图注（caption）全文完整，未被截断
- [ ] **无正文段落残留**（页面下方不应有 Results/Discussion 两栏文字）
- [ ] **无页眉残留**（页面顶部不应有期刊名/页码）
- [ ] **无页脚残留**（页面底部不应有期刊版权信息）
- [ ] 图顶部未被过度裁切（panel 标签上方的标题/坐标轴完整）

**若裁切不理想：**
- 图顶部被裁切 → 脚本中 `crop_top` 阈值需调大（当前默认 55pt）
- 图注被截断 → 检查图注延续块检测逻辑（panel 标签正则）
- 正文残留 → 检查 `crop_bottom` 的正文检测阈值
- 纯图页比例不准 → 调整 `--pure-figure-pages` 对应的固定比例（当前 0.41/0.94）

### 第 6 步：在报告中嵌入图片

在精读报告第 4 部分的每个 Figure 小节中嵌入裁切后的图片：

```markdown
### Figure N：[图表标题]

![Figure N - 图+图注（忠实于文献原文）](figures/figN_cropped.png)

> [图表内容的文字解读，逐一说明各面板（A, B, C, D）的内容和数据]
```

**嵌入要求：**
- 图片路径：`figures/figN_cropped.png`（N 为 Figure 编号）
- 图片下方保留文字解读（引用块格式），逐一说明各面板内容和数据，与图片中的标注对应
- 不得对图片做任何修改、裁剪、拼接或标注覆盖

---

## 降级方案

当图表提取失败时（PDF 无法获取、加密、workbuddy-pdf 不可用、裁切脚本失败等），按以下格式进行文字描述：

```markdown
### Figure N：[图表标题]

> ⚠️ 图表图片未能提取（原因：[具体原因]），以下为文字描述。
>
> 图表类型：[Western blot / 柱状图 / 显微镜图 / 机制图等]
> 面板 A：[详细描述，包括坐标轴、数据点、统计标记]
> 面板 B：[详细描述]
> ...
> 图注：[Figure legend 原文翻译]
```

---

## 技术实现说明

### 裁切脚本依赖
- **Python 3.x**（仅使用标准库：json, re, os, ctypes, sys, argparse）
- **Windows GDI+**（gdiplus.dll，系统自带，用于图片加载和保存）
- **无需安装第三方库**（不依赖 PIL/PyMuPDF/numpy 等）

### 裁切算法核心逻辑

**有图注的页面（Figure 1-6 等）：**
1. 从 structure JSON 定位 "Figure N" 图注块的 y 坐标
2. `crop_top` = max(55pt, 顶部正文延续结束位置 + 2pt) —— 跳过页眉和从上一页延续的两栏正文
3. 检测图注延续：图注后紧邻（gap < 15pt）且以 "A)" "B)" 等 panel 标签开头的 block，扩展图注结束位置
4. `crop_bottom` = 图注结束后第一个正文段落（role=body, len>50）的开始位置；若无正文则图注结束 + 5pt

**无图注的纯图页（机制总图等）：**
1. structure JSON 中该页无文本块（或只有页眉/页脚短文本）
2. 使用固定比例：`crop_top = H * 0.41`（顶部正文约在 41% 处结束），`crop_bottom = H * 0.94`（底部页脚约在 94% 处开始）
3. 需通过 ViewImage 确认比例是否适用当前文献（不同期刊版式可能不同）

### 注意事项
1. **全页渲染 vs 嵌入图片提取**：始终使用 `-f png --dpi 200` 全页渲染。`--image-dir` 提取嵌入图片会丢失矢量标注，不可用。
2. **structure JSON 必需**：裁切脚本依赖 structure JSON 的文本块坐标定位图注，不能仅有 PNG。
3. **图表跨页**：极少数情况下一个 Figure 跨两页，需分别裁切两页或在文字中说明。
4. **DPI 一致性**：裁切脚本的 `--dpi` 参数必须与全页渲染时使用的 DPI 一致，否则坐标换算错误。
5. **临时文件清理**：提取完成后可清理 `/tmp/pdf_pages/` 和 `/tmp/pdf_structure/` 临时目录，但报告目录中的 `figures/` 文件夹需保留。
