# ScreenMarket ASO Screenshots

面向 App Store 的 ASO 截图生成 Skill：从 PRD / 产品文档 / App 界面截图出发，自动提炼用户价值、撰写营销文案、检查截图质量，并渲染带手机机框的 `1284×2778` PNG 商店图。

适用于 **Cursor**、**Codex** 等支持 Agent Skills 的环境，也可单独使用 Python 脚本做批量渲染。

---

## 功能

| 能力 | 说明 |
| --- | --- |
| 产品分析 | 从 PRD、产品说明或代码中提取目标用户、核心功能、差异化 |
| ASO 文案 | 生成主标题、副标题、搜索关键词、推荐页面与截图要求 |
| 截图质检 | 自动检查竖屏比例、分辨率、内容饱满度，输出 `Great` / `Usable` / `Retake` |
| 卖点配对 | 将每条用户价值与最能证明它的 App 截图对应 |
| PNG 渲染 | 浅色渐变背景 + 粗体标题 + 手机机框，输出 App Store 可用尺寸 |
| 批量导出 | 一次生成 1–10 张，输出 `manifest.json` 记录元数据 |

---

## 环境要求

- **Python** 3.9+
- **Pillow**（图像处理）

```bash
python3 -m pip install Pillow
```

macOS 自带中文字体，可直接渲染中文标题。Linux 建议安装 Noto CJK；Windows 可使用 WSL 或确保系统有中文字体。

---

## 安装

### 方式一：克隆到 Cursor Skills（推荐）

**全局可用**（所有项目）：

```bash
git clone https://github.com/Lextellsyou/ScreenMarket-ASO-Screenshots.git
cp -R ScreenMarket-ASO-Screenshots ~/.cursor/skills/screenmarket-aso-screenshots
```

**仅当前项目**：

```bash
git clone https://github.com/Lextellsyou/ScreenMarket-ASO-Screenshots.git
mkdir -p .cursor/skills
cp -R ScreenMarket-ASO-Screenshots .cursor/skills/screenmarket-aso-screenshots
```

安装后在 Cursor 对话中引用：

```text
Use $screenmarket-aso-screenshots ...
```

### 方式二：仅使用脚本（不用 Agent）

克隆仓库后，手动编写 `config.json`，直接调用 `scripts/` 下的 Python 脚本（见下文「脚本说明」）。

### 方式三：Codex / OpenAI Agents

将本仓库放入 Codex skills 目录，或通过 `$screenmarket-aso-screenshots` 调用。`agents/openai.yaml` 中已配置默认提示词。

---

## 快速开始

### 1. 准备材料

```text
your-project/
├── docs/prd.md          # PRD、产品说明或 App 描述
└── screens/             # 1–10 张竖屏 App 截图（PNG/JPG/WebP）
    ├── 01-home.png
    ├── 02-feature.png
    └── ...
```

**截图要求**：

- 竖屏（高度 > 宽度）
- 分辨率建议 ≥ 720×1280
- 页面内容真实、饱满，避免空状态、调试 UI、弹窗遮挡
- 每张最终商店图对应一张 App 截图

### 2. 让 Agent 生成（推荐）

在 Cursor 或 Codex 中发送：

```text
Use $screenmarket-aso-screenshots.
PRD: docs/prd.md
Screenshots: screens/
生成 5 张 App Store 截图。先让我确认卖点文案，再检查截图质量、配对、渲染并做 QA。
```

Agent 会依次：分析产品 → 起草文案 → 请你确认 → 检查截图 → 生成配置 → 渲染 PNG → 汇报结果。

### 3. 查看输出

```text
output/appstore-screenshots/
├── 01-live-altitude.png
├── 02-route-tracking.png
├── ...
└── manifest.json        # 每张图的尺寸与路径
```

将 PNG 直接上传到 [App Store Connect](https://appstoreconnect.apple.com/) 对应设备的截图位。

---

## 完整工作流

```mermaid
flowchart LR
    A[PRD / 产品文档] --> B[产品分析与卖点提炼]
    B --> C[截图方案 + ASO 文案]
    C --> D{用户确认文案?}
    D -->|修改| C
    D -->|确认| E[收集 App 截图]
    E --> F[截图质量检查]
    F --> G[卖点与截图配对]
    G --> H[生成 config.json]
    H --> I[render_screenshots.py]
    I --> J[QA 与交付 PNG]
```

各阶段说明见 `references/workflow.md`。

---

## 目录结构

```text
screenmarket-aso-screenshots/
├── SKILL.md                        # Agent 主指令（安装后由 AI 读取）
├── README.md                       # 本文件
├── agents/
│   └── openai.yaml                 # Codex 界面与默认提示词
├── assets/templates/
│   └── default-config.json         # 渲染配置模板
├── references/
│   ├── workflow.md                 # 完整 ASO 工作流
│   ├── layout-spec.md              # 排版与机框规范
│   ├── prompt-templates.md         # 可复用提示词模板
│   └── app-store-size-spec.md      # App Store 尺寸说明
└── scripts/
    ├── inspect_screenshots.py      # 截图质量检查
    └── render_screenshots.py       # PNG 渲染
```

---

## 提示词示例

### 完整流程

```text
Use $screenmarket-aso-screenshots.
PRD: docs/prd.md
Screenshots: screens/
生成 5 张 App Store 截图，推断主题色，导出 PNG。
```

### 只有 PRD，先要方案

```text
Use $screenmarket-aso-screenshots 分析 docs/prd.md，
输出 5 条截图方案（标题、副标题、推荐页面、截图要求），并给出 themeColor。
```

### 只检查截图质量

```text
Use $screenmarket-aso-screenshots 检查 screens/ 目录，
对每张图给出 Great / Usable / Retake 和重截建议。
```

### 从代码分析（无 PRD）

```text
Use $screenmarket-aso-screenshots 阅读当前项目代码，
提炼 5 个用户价值点并写截图文案，等我提供截图后再渲染。
```

### 已有配置，只渲染

```text
Use $screenmarket-aso-screenshots
用 output/config.json 渲染到 output/final/，并做 QA。
```

### 调整已有结果

```text
把第 2 张副标题改成「路线距离海拔同步保存」，
主题色改成 #2D8C7B，然后重新渲染。
```

更多模板见 `references/prompt-templates.md`。

---

## 脚本说明

在 skill 根目录下执行。

### 检查截图：`inspect_screenshots.py`

```bash
# 检查整个目录，Markdown 表格输出
python3 scripts/inspect_screenshots.py ./screens

# 指定期望页面名，重截建议更具体
python3 scripts/inspect_screenshots.py ./screens --recommended-screen "首页"

# JSON 输出，便于程序处理
python3 scripts/inspect_screenshots.py ./screens --json

# 支持单文件、目录、通配符
python3 scripts/inspect_screenshots.py screens/01.png screens/02.png
```

**评级含义**：

| 评级 | 含义 |
| --- | --- |
| `Great` | 竖屏、清晰、内容饱满，可直接用于渲染 |
| `Usable` | 可用，但比例/分辨率/内容有瑕疵，建议优化 |
| `Retake` | 横屏、空状态、损坏文件或无法支撑卖点，需重截 |

### 渲染 PNG：`render_screenshots.py`

```bash
# 使用配置渲染
python3 scripts/render_screenshots.py output/config.json --out output/appstore-screenshots

# 使用内置模板试跑（无真实截图时为占位屏）
python3 scripts/render_screenshots.py assets/templates/default-config.json --out output/demo
```

成功后在输出目录生成 PNG 和 `manifest.json`。

---

## 渲染配置 JSON

`config.json` 示例（路径均相对于配置文件所在目录）：

```json
{
  "appName": "实时海拔计",
  "width": 1284,
  "height": 2778,
  "themeColor": "#2D8C7B",
  "frameColor": "black",
  "outputDir": "output/appstore-screenshots",
  "items": [
    {
      "headline": "实时海拔计",
      "subheadline": "海拔地点一眼看清",
      "asoKeywords": ["实时海拔", "海拔计", "GPS 海拔"],
      "benefit": "查看当前位置海拔、地点与环境指标",
      "recommendedScreen": "海拔 Tab 首页",
      "screenshotPath": "../screens/01.png",
      "outputName": "01-live-altitude.png"
    }
  ]
}
```

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `appName` | 否 | App 名称，无截图时用于占位文案 |
| `width` | 否 | 画布宽度，默认 `1284` |
| `height` | 否 | 画布高度，默认 `2778` |
| `themeColor` | 否 | 品牌主色 `#RRGGBB`，影响背景渐变 |
| `frameColor` | 否 | 机框颜色，默认 `black` |
| `outputDir` | 否 | 输出目录，可被 `--out` 覆盖 |
| `items` | 是 | 截图数组，1–10 项 |
| `items[].headline` | 是 | 顶部主标题 |
| `items[].subheadline` | 是 | 副标题 |
| `items[].screenshotPath` | 建议 | App 截图相对路径；留空则显示占位 |
| `items[].outputName` | 否 | 输出文件名；省略则按序号+标题自动生成 |
| `items[].asoKeywords` | 否 | ASO 关键词，供 Agent 参考，不参与渲染 |
| `items[].benefit` | 否 | 用户价值说明，供 Agent 参考 |
| `items[].recommendedScreen` | 否 | 推荐页面名，供检查脚本参考 |

---

## 视觉规范

默认输出风格（详见 `references/layout-spec.md`）：

- 浅色背景 + 基于 `themeColor` 的柔和渐变
- 顶部居中粗体主标题 + 中等字重副标题
- 下方居中手机 mockup（宽约画布 82%）
- 用户截图以 cover 方式填充屏幕区域，不拉伸
- 不绘制灵动岛、刘海、摄像头遮挡
- 截图与机框内缘贴合，无白边缝隙

**主题色推断顺序**：PRD 明示色 → 截图/UI 主色 → 按品类推断（金融蓝绿、健康绿青、效率蓝等）。避免所有 App 都用橙色。

---

## App Store 尺寸

默认导出 **1284×2778**（iPhone 6.5 寸竖屏常用尺寸）。

其他预设见 `references/app-store-size-spec.md`。上架前请对照 [Apple 当前截图规范](https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications) 确认设备类别。

---

## 常见问题

### Agent 没有自动调用 skill？

确认已安装到 `~/.cursor/skills/screenmarket-aso-screenshots` 或 `.cursor/skills/screenmarket-aso-screenshots`，并在提示词中写明 `Use $screenmarket-aso-screenshots`。

### 渲染报 `Pillow is required`？

```bash
python3 -m pip install Pillow
```

### 中文标题显示为默认方块字？

在 macOS 上通常正常。Linux 请安装 Noto Sans CJK；或在本机用有字体的环境渲染。

### `screenshotPath` 找不到文件？

路径相对于 `config.json` 所在目录，不是相对于运行命令的 cwd。例如 config 在 `output/config.json`，截图在 `screens/01.png`，应写 `"../screens/01.png"`。

### 截图被裁切太多？

提供更高分辨率的竖屏截图；比例接近 9:19.5 的 iPhone 截图效果最佳。检查脚本会提示比例异常。

### 只有 PRD 没有截图能出图吗？

可以生成方案和占位渲染，但上架前必须替换为真实 App 截图。

### 能否生成 Google Play 尺寸？

在 config 中修改 `width` / `height`（如 `1080×1920`），并查阅 Play 商店当前规范。

---

## 相关项目

本 Skill 源自 [ScreenMarket](https://github.com/Lextellsyou/ScreenMarket-ASO-Screenshots) 截图生成能力，与 ScreenMarket Web MVP（浏览器端 PRD 分析 + Canvas 出图）共享同一套 ASO 思路与默认尺寸。

---

## License

MIT
