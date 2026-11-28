# 安装指南

本指南详细说明如何安装 `paper-reading` skill。按顺序操作即可完成，预计耗时 5~10 分钟。

---

## 一、环境要求

安装前请确认以下环境已就绪。

| 依赖 | 必需性 | 版本要求 | 获取方式 | 验证命令 |
|------|--------|---------|---------|---------|
| WorkBuddy 桌面端 | **必需** | 5.x 及以上 | [官网下载](https://www.workbuddy.cn) | 打开 WorkBuddy 即可 |
| workbuddy-pdf skill | **必需** | 内置 | WorkBuddy 自带，无需单独安装 | 见下方验证 |
| Python | **必需** | 3.8 ~ 3.12（不支持 3.13） | [python.org](https://www.python.org/downloads/) | `python --version` |
| Windows 操作系统 | **必需** | Win10 及以上 | — | 系统自带 |
| GDI+ | **必需** | 系统自带 | Windows 内置（gdiplus.dll） | 系统自带，无需操作 |
| Zotero（可选） | 可选 | 6.x 及以上 | [zotero.org](https://www.zotero.org) | 见 [Zotero 联动配置](#五zotero-联动配置可选) |
| Zotero MCP 连接器 | 可选 | — | WorkBuddy 连接器市场 | 见 [Zotero 联动配置](#五zotero-联动配置可选) |

> **关于 Python 版本**：裁切脚本 `crop_figures.py` 仅使用 Python 标准库，不依赖任何第三方包。但需要 Python 3.8 ~ 3.12 版本（3.13 部分标准库行为变化，暂未验证）。如果你已有更高版本，可安装 3.12 并行使用。

### 验证 workbuddy-pdf skill 是否可用

workbuddy-pdf 是 WorkBuddy 内置 skill，用于 PDF 渲染和结构提取。正常情况下无需额外配置：

1. 在 WorkBuddy 中新建一个对话
2. 上传任意一个 PDF 文件
3. 问"提取这个 PDF 的文本"
4. 如果能正常返回 PDF 文本内容，说明 workbuddy-pdf 可用

### 验证 Python 是否可用

打开命令行（PowerShell 或 CMD），执行：

```bash
python --version
```

预期输出类似 `Python 3.12.x`。如果提示"不是内部或外部命令"，请从 [python.org](https://www.python.org/downloads/) 下载安装，安装时勾选 **"Add Python to PATH"**。

---

## 二、安装方式

提供三种安装方式，任选其一即可。

### 方式一：下载 ZIP 安装（推荐新手）

适合不熟悉 Git 的用户。

**步骤 1：下载仓库压缩包**

1. 用浏览器打开仓库地址：https://github.com/Laurence2024/paper-reading-skill
2. 点击绿色的 **`Code`** 按钮
3. 选择 **`Download ZIP`**
4. 将下载的 `paper-reading-skill-main.zip` 保存到本地

**步骤 2：解压压缩包**

将 ZIP 文件解压到任意临时位置，例如桌面。解压后会得到一个 `paper-reading-skill-main` 文件夹，结构如下：

```
paper-reading-skill-main/
├── SKILL.md
├── README.md
├── LICENSE
├── INSTALL.md          ← 本文件
├── references/
│   ├── report_structure_guide.md
│   ├── figure_extraction_guide.md
│   ├── figure_extraction_manual.md
│   └── zotero_integration.md
└── scripts/
    └── crop_figures.py
```

**步骤 3：定位 WorkBuddy skills 目录**

WorkBuddy 用户级 skills 目录位于：

```
C:\Users\<你的用户名>\.workbuddy\skills\
```

> 提示：`<你的用户名>` 是你 Windows 登录的用户名。例如用户名为 `zhangsan`，则路径为 `C:\Users\zhangsan\.workbuddy\skills\`。
>
> 如果该目录不存在，说明你还没有安装过任何用户级 skill，手动创建即可。

**步骤 4：复制 skill 文件**

将解压得到的 `paper-reading-skill-main` 文件夹中的**所有内容**（不是文件夹本身）复制到 skills 目录下，重命名为 `paper-reading`：

最终目标路径和结构：

```
C:\Users\<你的用户名>\.workbuddy\skills\paper-reading\
├── SKILL.md
├── README.md
├── LICENSE
├── INSTALL.md
├── references\
│   ├── report_structure_guide.md
│   ├── figure_extraction_guide.md
│   ├── figure_extraction_manual.md
│   └── zotero_integration.md
└── scripts\
    └── crop_figures.py
```

**步骤 5：重启 WorkBuddy**

关闭 WorkBuddy 并重新打开，skill 会被自动加载。

---

### 方式二：Git Clone 安装（推荐开发者）

适合熟悉 Git 的用户，便于后续更新和迭代。

**步骤 1：定位 skills 目录**

打开命令行，进入 WorkBuddy skills 目录：

```bash
cd C:\Users\<你的用户名>\.workbuddy\skills\
```

> 如果 `.workbuddy\skills\` 目录不存在，先创建：
> ```bash
> mkdir C:\Users\<你的用户名>\.workbuddy\skills\
> ```

**步骤 2：克隆仓库**

```bash
git clone https://github.com/Laurence2024/paper-reading-skill.git paper-reading
```

克隆完成后，目录结构为：

```
C:\Users\<你的用户名>\.workbuddy\skills\paper-reading\
├── SKILL.md
├── README.md
├── LICENSE
├── INSTALL.md
├── references\
└── scripts\
```

**步骤 3：重启 WorkBuddy**

关闭并重新打开 WorkBuddy，skill 会被自动加载。

**后续更新**

以后需要获取最新版本时，进入 skill 目录执行：

```bash
cd C:\Users\<你的用户名>\.workbuddy\skills\paper-reading
git pull
```

然后重启 WorkBuddy 即可。

---

### 方式三：通过 WorkBuddy skill 安装功能

如果你使用的是较新版本的 WorkBuddy，可以直接在对话中安装。

1. 在 WorkBuddy 对话中输入：
   ```
   安装 skill，从 https://github.com/Laurence2024/paper-reading-skill
   ```
2. 按照提示完成安装
3. 安装完成后重启 WorkBuddy

> 如果此方式不可用（WorkBuddy 版本较旧或不支持该功能），请使用方式一或方式二。

---

## 三、验证安装是否成功

安装完成后，按以下步骤验证。

### 验证 1：skill 文件完整性

检查 skill 目录是否存在主文件：

```bash
# PowerShell 或 CMD
dir C:\Users\<你的用户名>\.workbuddy\skills\paper-reading\
```

预期看到 `SKILL.md` 文件和 `references`、`scripts` 两个子目录。

### 验证 2：skill 是否被 WorkBuddy 加载

1. 打开 WorkBuddy
2. 新建一个对话
3. 输入测试指令（不需要真的精读，只验证触发）：
   ```
   精读这篇文献，10.1002/jcsm.12867
   ```
4. 如果 WorkBuddy 开始尝试检索文献并生成精读报告，说明 skill 已成功加载

### 验证 3：裁切脚本是否可用（可选）

如果你想在命令行手动测试裁切脚本：

```bash
python C:\Users\<你的用户名>\.workbuddy\skills\paper-reading\scripts\crop_figures.py --help
```

预期输出脚本的帮助信息（参数说明）。如果提示 `python 不是内部或外部命令`，请检查 Python 是否安装并加入 PATH。

> 注意：日常使用时无需手动运行裁切脚本，WorkBuddy 在精读文献时会自动调用。

---

## 四、精读报告输出位置

精读报告默认保存在 WorkBuddy 当前工作目录下。你可以在精读完成后告诉 WorkBuddy 另存到指定文件夹：

```
精读这篇文献，10.1002/jcsm.12867

（精读完成后 WorkBuddy 会询问是否另存，你回复）
另存到 D:\我的文献笔记\，文件名用 精读_IL6肌肉萎缩_2022.md
```

---

## 五、Zotero 联动配置（可选）

如果你想使用精读卡片自动写回 Zotero 的功能，需完成以下配置。**如果你不需要 Zotero 联动，可跳过本节。**

### 步骤 1：安装 Zotero 桌面端

1. 访问 [https://www.zotero.org](https://www.zotero.org) 下载并安装 Zotero
2. 安装完成后打开 Zotero，创建或登录你的账号
3. 建议在 Zotero 中创建一个专门存放精读文献的 Collection（集合），方便管理

### 步骤 2：在 WorkBuddy 中添加 Zotero 连接器

1. 打开 WorkBuddy
2. 点击左下角 **`+`**（添加连接器）
3. 在连接器市场搜索 **"Zotero"**
4. 找到 `Zotero MCP` 连接器，点击 **`添加`** / **`连接`**
5. 按提示完成授权（通常需要输入 Zotero API Key 或登录授权）

> **如何获取 Zotero API Key**：
> 1. 登录 [zotero.org/settings/keys](https://www.zotero.org/settings/keys)
> 2. 点击 **`Create new private key`**
> 3. 填写描述（如 "WorkBuddy"），勾选 **Allow library access** 和 **Allow notes access**
> 4. 保存生成的 Key（只显示一次，请妥善保管）

### 步骤 3：验证 Zotero 联动

1. 在 Zotero 中导入一篇文献（通过 DOI 或 PDF）
2. 在 WorkBuddy 中精读同一篇文献：
   ```
   精读这篇文献，10.1002/jcsm.12867
   ```
3. 精读完成后，WorkBuddy 会自动检索 Zotero 库中是否有该文献
   - 如果找到 → 精读卡片作为子笔记写回该条目
   - 如果未找到 → 提示你，可选择仅保存本地 `.md` 文件
4. 打开 Zotero，查看该文献条目下是否新增了一个子笔记

---

## 六、常见问题（FAQ）

### Q1：安装后 WorkBuddy 没有识别到 skill

**排查步骤：**

1. 确认文件路径正确：skill 必须放在 `.workbuddy\skills\paper-reading\` 目录下（不是 `skills\paper-reading-skill-main\`）
2. 确认 `SKILL.md` 文件直接位于 `paper-reading\` 目录下，而不是多嵌套了一层文件夹
3. 完全关闭 WorkBuddy（包括系统托盘图标）后重新打开
4. 检查 `SKILL.md` 文件开头的 YAML frontmatter 是否完整：
   ```
   ---
   name: paper-reading
   description: "..."
   ---
   ```

**正确的目录结构示例：**

```
✅ 正确：
.workbuddy\skills\paper-reading\SKILL.md

❌ 错误（多嵌套一层）：
.workbuddy\skills\paper-reading\paper-reading-skill-main\SKILL.md

❌ 错误（文件夹名不对）：
.workbuddy\skills\paper-reading-skill-main\SKILL.md
```

---

### Q2：精读时图表无法提取

**可能原因及解决方案：**

| 原因 | 解决方案 |
|------|---------|
| PDF 无法获取全文 | 改为直接上传 PDF 文件给 WorkBuddy |
| PDF 加密或受保护 | 用 Adobe Acrobat 或浏览器解除保护后重新上传 |
| 扫描版 PDF（图片型） | 本 skill 暂不支持，图表会降级为文字描述 |
| Python 未安装或未加入 PATH | 安装 Python 3.8~3.12 并勾选 "Add to PATH" |
| 裁切脚本报错 | 查看 WorkBuddy 的执行日志，确认 Python 版本和 GDI+ 可用 |

---

### Q3：Python 3.13 裁切脚本报错

Python 3.13 对 ctypes 模块有部分行为变化，可能导致 GDI+ 调用失败。建议安装 Python 3.12：

1. 从 [python.org](https://www.python.org/downloads/release/python-3120/) 下载 Python 3.12
2. 安装时勾选 **"Add Python to PATH"**
3. 安装时选择 **"Install for all users"**（避免权限问题）
4. 验证：`python --version` 应显示 `Python 3.12.x`

---

### Q4：Zotero 联动失败（精读卡片未写回）

**排查步骤：**

1. 确认 Zotero 连接器已在 WorkBuddy 中授权（连接器状态显示"已连接"）
2. 确认 Zotero 库中有该文献条目（按 DOI 或标题匹配）
3. 确认 Zotero API Key 有 library 和 notes 访问权限
4. 如果 WorkBuddy 提示"未找到匹配条目"，检查 Zotero 中文献的 DOI 字段是否填写正确
5. 如仍失败，可重新授权 Zotero 连接器：WorkBuddy 左下角 `+` → 找到 Zotero → 重新连接

---

### Q5：精读报告字数超限

分析正文限制在 2000 字以内（摘要翻译、图表图片、术语表、文献推荐不计入）。如果报告过长：

- 这通常说明文献内容较多，skill 会自动精炼
- 如果你手动编辑了 skill 配置导致字数控制失效，可重新安装 skill 恢复默认设置

---

### Q6：如何更新到最新版本

**方式二（Git Clone）安装的用户：**

```bash
cd C:\Users\<你的用户名>\.workbuddy\skills\paper-reading
git pull
```

然后重启 WorkBuddy。

**方式一（下载 ZIP）安装的用户：**

重新下载最新 ZIP，覆盖安装目录即可（建议先备份你自定义的修改）。

---

### Q7：如何卸载

直接删除 skill 目录即可：

```bash
# PowerShell
Remove-Item -Recurse -Force "C:\Users\<你的用户名>\.workbuddy\skills\paper-reading"
```

然后重启 WorkBuddy。

> 如需同时移除 Zotero 连接器，在 WorkBuddy 左下角 `+` 中找到 Zotero，选择移除。

---

## 七、获取帮助

- **提交问题**：[GitHub Issues](https://github.com/Laurence2024/paper-reading-skill/issues)
- **查看文档**：仓库内的 `README.md` 和 `references/` 目录
- **贡献代码**：欢迎提交 Pull Request，详见 `README.md` 中的"贡献指南"

---

## 安装流程速查

```
1. 确认环境：WorkBuddy + Python 3.8~3.12 + Windows
        ↓
2. 下载 skill（ZIP / git clone / WorkBuddy 安装）
        ↓
3. 放到 C:\Users\<用户名>\.workbuddy\skills\paper-reading\
        ↓
4. 重启 WorkBuddy
        ↓
5. 验证：对话中输入"精读这篇文献，<DOI>"
        ↓
6.（可选）配置 Zotero 联动
```
