# 图表提取操作手册

> paper-reading skill 图表提取快速参考指南
> 目标：从文献 PDF 中提取每张图表，**只保留"图+图注"**，去除页眉、正文段落、页脚。

---

## 一、前提准备

| 项目 | 要求 |
|------|------|
| PDF 文件 | 用户上传 / Zotero 附件 / 开放获取下载（优先级从高到低） |
| workbuddy-pdf skill | WorkBuddy 内置，需已安装 |
| Python 3.x | 系统自带即可，脚本仅用标准库（无需安装第三方包） |
| Windows GDI+ | 系统自带（gdiplus.dll） |

---

## 二、操作步骤

### 步骤 1：获取 PDF 文件

**优先级顺序：**

- [ ] **① 用户直接上传** → 直接使用用户提供的文件路径
- [ ] **② Zotero 附件** → 通过 Zotero MCP `search_library` 检索 → 获取 `attachmentKey` → 本地路径 `C:/Users/<username>/Zotero/storage/<attachmentKey>/`
- [ ] **③ 开放获取下载** → 检索 DOI 后下载

**开放获取下载命令：**
```bash
curl -L -C - -o "/tmp/paper.pdf" --max-time 300 -H "User-Agent: Mozilla/5.0" "<url>"
```

**下载来源（按成功率排序）：**
1. 作者机构仓库（如 edoc.mdc-berlin.de）
2. Europe PMC：`https://europepmc.org/backend/ptpmcrender.cgi?accid=PMC<id>`
3. PMC：`https://www.ncbi.nlm.nih.gov/pmc/articles/PMC<id>/pdf/`
4. 期刊官网（可能有 Cloudflare 防护）

**验证 PDF 完整性：**
```bash
head -c 5 /tmp/paper.pdf   # 应输出 %PDF-
wc -c /tmp/paper.pdf        # 文件大小应 > 1MB
```

- [ ] PDF 文件头为 `%PDF-`
- [ ] 文件大小合理（通常 > 1MB）

---

### 步骤 2：全页渲染 PNG + 提取结构 JSON

**必须同时生成两类输出**（缺一不可）：
- 全页 PNG → 提供图像源
- structure JSON → 提供文本块坐标，用于定位图注

**命令：**
```bash
PDF_SKILL_DIR="D:/Softwares/WorkBuddy/versions/<version>/resources/app.asar.unpacked/resources/plugins/workbuddy-builtin/skills/workbuddy-pdf"

# ① 全页渲染 PNG（200 DPI）
mkdir -p /tmp/pdf_pages
sh "$PDF_SKILL_DIR/scripts/run.sh" "/tmp/paper.pdf" "/tmp/pdf_pages" -f png --dpi 200

# ② 提取结构 JSON
mkdir -p /tmp/pdf_structure
sh "$PDF_SKILL_DIR/scripts/run.sh" "/tmp/paper.pdf" "/tmp/pdf_structure/structure.json" -f structure --json
```

**验证输出：**
```bash
ls /tmp/pdf_pages/page-*.png | wc -l    # PNG 文件数量应与 PDF 页数一致
wc -c /tmp/pdf_structure/structure.json  # JSON 文件应非空
```

- [ ] `/tmp/pdf_pages/` 下生成了 page-0001.png、page-0002.png ...
- [ ] `/tmp/pdf_structure/structure.json` 文件存在且非空

**退出码处理：**
| 退出码 | 含义 | 处理 |
|--------|------|------|
| 0 | 成功 | 继续 |
| 4 | PDF 无法读取 | 重新下载 PDF |
| 69 | 组件未就绪 | 等待几秒后重试 |
| 127 | CLI 不可用 | 降级为文字描述 |

---

### 步骤 3：运行裁切脚本（自动裁切有图注的页面）

**命令：**
```bash
python "C:/Users/<username>/.workbuddy/skills/paper-reading/scripts/crop_figures.py" \
  "/tmp/pdf_structure/structure.json" \
  "/tmp/pdf_pages" \
  "<report_dir>/figures" \
  --dpi 200
```

**脚本自动完成：**
1. 解析 JSON，定位所有 "Figure N" 图注的精确坐标
2. 检测图注延续块（以 "A)" "B)" 等 panel 标签开头、紧邻图注的 block）
3. 裁切区域 = [页眉下方 55pt, 图注结束后第一个正文段落开始处]
4. 跳过顶部两栏正文延续
5. 输出 `figN_cropped.png`，并提示无文本块的页面

**预期输出示例：**
```
找到 6 个 Figure 图注:
  Figure 1 (page 4): y=596.7-713.6 | Figure 1 The IL-6 pathway is activated...
  ...
=== 完成: 成功 6 张, 失败 0 张 ===

[提示] 以下页面无文本块（可能是纯图页/机制图），未自动裁切:
  page 11 (page-0012.png) - 如需裁切，用 --pure-figure-pages 11:<fig_num> 指定
```

- [ ] 脚本成功运行，输出 `figN_cropped.png` 文件
- [ ] 记录脚本提示的"无文本块页面"列表（步骤 4 需用）

---

### 步骤 4：确认并裁切纯图页（机制总图等）

部分文献最后一张图是全页机制总图，无文本块，脚本无法自动检测。

**确认流程：**
1. 查看步骤 3 输出的"[提示]"列表
2. 用 ViewImage 查看每个提示页面：
   ```
   ViewImage(
     image_path="/tmp/pdf_pages/page-0012.png",
     query="这是否是一个完整的机制示意图/图表页？页面上是否有正文段落？"
   )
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

**参数格式：** `page_index:figure_num`（page_index 为 0-based）
- 单页：`"11:7"`
- 多页：`"11:7,15:8"`
- 纯图页使用固定比例裁切：顶部 41%（正文结束）至底部 94%（页脚开始前）

- [ ] 用 ViewImage 逐一确认提示页面
- [ ] 确认的纯图页通过 `--pure-figure-pages` 参数裁切

---

### 步骤 5：验证裁切效果（必须执行）

用 **ViewImage** 检查每张裁切后的图片。

**验证清单（每张图逐项检查）：**

- [ ] **面板字母**（A, B, C, D...）完整可见，未被裁切
- [ ] **坐标轴标签和刻度值**可见
- [ ] **误差线**和统计学显著性标记（*, **, ***）可见
- [ ] **比例尺**（scale bar）和单位标注可见
- [ ] **图例**（legend）颜色说明可见
- [ ] **分子量标记**（MW/kDa）可见（Western blot 图）
- [ ] **Figure 图注全文**完整，未被截断
- [ ] **无正文段落残留**（页面下方不应有 Results/Discussion 两栏文字）
- [ ] **无页眉残留**（页面顶部不应有期刊名/页码）
- [ ] **无页脚残留**（页面底部不应有期刊版权信息）
- [ ] **图顶部未被过度裁切**（panel 标签上方的标题/坐标轴完整）

**验证不通过的排查方法：**

| 问题 | 原因 | 解决 |
|------|------|------|
| 图顶部被裁切（panel 字母缺失） | `crop_top` 过大 | 脚本中调整 `crop_top` 阈值（当前默认 55pt） |
| 图注被截断 | 图注延续块未检测到 | 检查 panel 标签正则 `^\s*\(?[A-Z]\)` 是否匹配 |
| 正文段落残留 | 正文检测阈值过严 | 检查 `crop_bottom` 的 body 检测条件 |
| 纯图页比例不准 | 期刊版式不同 | 调整固定比例（当前 0.41/0.94），用 ViewImage 确认正文/页脚位置 |

---

### 步骤 6：嵌入精读报告

在报告第 4 部分的每个 Figure 小节中嵌入图片：

```markdown
### Figure N：[图表标题]

![Figure N - 图+图注（忠实于文献原文）](figures/figN_cropped.png)

> [图表内容的文字解读，逐一说明各面板（A, B, C, D）的内容和数据]
```

**嵌入要求：**
- 图片路径：`figures/figN_cropped.png`（N 为 Figure 编号）
- 图片**下方保留文字解读**（引用块格式），逐一说明各面板内容和数据
- 不得对图片做任何修改、裁剪、拼接或标注覆盖

- [ ] 每个 Figure 小节都嵌入了裁切后的图片
- [ ] 图片下方有对应的文字解读
- [ ] 图片路径正确（`figures/figN_cropped.png`）

---

## 三、降级方案

当图表提取失败时（PDF 无法获取、加密、workbuddy-pdf 不可用、裁切脚本失败等），使用文字描述：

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

- [ ] 注明提取失败的具体原因
- [ ] 详尽描述图表内容（坐标轴、数据点、统计标记、图注翻译）

---

## 四、完整流程速查

```
PDF 文件
  │
  ├─ workbuddy-pdf -f png --dpi 200     → /tmp/pdf_pages/page-XXXX.png（全页图）
  ├─ workbuddy-pdf -f structure --json  → /tmp/pdf_structure/structure.json（文本块坐标）
  │
  └─ python crop_figures.py <json> <png_dir> <output_dir> --dpi 200
        │
        ├─ 自动裁切有图注页面 → fig1~figN_cropped.png
        ├─ 提示无文本块页面 → ViewImage 确认 → --pure-figure-pages 指定
        │
        └─ ViewImage 验证 → 嵌入报告
```

**关键原则：**
1. 图表内容严格忠实于文献原文——图表本身不做任何修改、裁剪或裁切
2. 仅裁切页面边距区域（页眉上方、正文段落、页脚）
3. 每张图只保留"图 + 图注"
4. 图片下方保留文字解读
5. 图表图片不计入 2000 字限制
