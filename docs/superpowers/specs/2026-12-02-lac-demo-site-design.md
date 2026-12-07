# LAC demo 网页 · 设计文档

日期：2026-12-02
状态：待确认
方案：A（单页滚动叙事）

## 1. 意图

把 `LAC_demo_slides_1127.pptx` 里的 7 页内容做成一个挂在 GitHub Pages 上的静态网页，用于对外展示 LAC 这个研究项目。访客打开后能在一屏内知道 LAC 是什么、解决哪三个问题，往下滚能看懂 SELECT → EXTRACT → ADAPT 三步机制，再看到真机对比和四个任务的量化结果。

网页不是 PPT 的像素级复刻，而是用更适合网页阅读的排版重新组织同样的内容。视觉语言沿用 deck 的配色和语气：白底、深墨色标题、橙色代表 human reference、蓝色代表当前机器人观测、绿色代表 subgoal/success、红色代表 failure。

## 2. 目标 / 非目标 / 反目标

**目标**

- 30 秒内让访客说出 LAC 的三步：选参考片段、抽 latent action、适配当前场景。
- 用真机视频而不是文字证明方法有效：同一指令、不同参考，LAC 跟随正确物体，Zero-WAM 抓错。
- 四个任务（tray / drawer / tower / tube）的分数、耗时和提升幅度可一眼比较。
- 手机、平板、桌面都能正常阅读；首屏不依赖键盘或全屏。
- 纯静态、无构建步骤、无后端；先在本地预览，解除匿名后可直接由 GitHub Pages 托管。

**非目标**

- 不复制 PPT 的动画时间轴和翻页节奏。
- 不做论文全文页、作者列表、BibTeX（除非之后提供）。
- 不做中英切换；页面文案用英文，与 PPT 和论文一致。
- 不接入分析、评论、搜索或任何第三方脚本。
- 不新增 PPT 里没有的实验结论或数字。

**反目标**

- 需要点 7 次才能看完的“网页版幻灯片”。
- 打开就同时下载全部 65MB 视频。
- 把 PPT 每页截成图片贴上去。
- 用夸张的营销文案（“state-of-the-art”“revolutionary”）替代具体证据。

## 3. 约束

- GitHub Pages 只能托管静态文件；仓库建议控制在 100MB 以内，单文件 < 100MB。
- 现有素材只有 PPT 内的 14 段 mp4 和若干静态帧/热力图；没有导出的完整 demo 视频。
- 视频原始分辨率 1088×720（少数 482×320、640×480），14 段合计约 65MB，直接上线太重。
- 本机没有系统 ffmpeg，但 Python 的 `imageio_ffmpeg` 自带 ffmpeg 可执行文件，可用于转码。
- 页面语言英文；代码注释和文档可中文。
- **当前阶段只做本地站点**：不创建远程仓库、不部署 Pages；本地用 `python -m http.server` 预览。公开发布是后续独立决定。
- 未来发布目标：`cxh-cxh/lac-demo`，地址 `https://cxh-cxh.github.io/lac-demo/`（待发布时确认）。

## 4. 已考虑的方案

**A. 单页滚动叙事（已选）**

一条纵向故事线：hero → 三个问题 → Part 1 Method（SELECT → EXTRACT → ADAPT）→ Part 2 Results（FOLLOW → EXPERIMENTS）。视频进入视口才播放，右侧细进度轨只标两个部分。

- 优点：像学术项目主页，分享链接即可阅读；手机体验自然；维护成本低；SEO 和可访问性好。
- 缺点：没有“翻页讲 demo”的仪式感。

**B. 网页版 PPT**

7 屏一屏一页，方向键/点击翻页。

- 优点：最接近现有 deck 的讲述节奏。
- 缺点：手机上体验差；访客扫一眼抓不到重点；更像视频而不是项目页。

**C. 滚动 + 粘性舞台（scrollytelling）**

左文右图，右侧图示固定在视口内随段落切换。

- 优点：讲三步机制最直观，视觉最强。
- 缺点：实现和移动端降级成本最高；视频同步容易出错。

选择 A 的理由：内容量适中，A 足以讲清机制和结果，同时保持项目主页的可分享性；B/C 的额外表现力不值得相应的移动端和维护成本。

## 5. 页面结构

页面分两个顶层部分：

```
Part 1 · Method     SELECT → EXTRACT → ADAPT
Part 2 · Results    FOLLOW → EXPERIMENTS
```

- 每个 Part 有一个白色标题带：`Part 01` / 大标题 / 一句说明 / 子章节索引链接。
- 子章节保留原来的 section 结构和 `<h3>` 标题；Part 标题用 `<h2>`。
- 顶部导航增加 `Method` / `Results` 两个锚点；右侧进度轨只保留两个点。
- 子章节编号在各自 Part 内重置：Method 为 01–03，Results 为 01–02。

### 5.1 顶部导航（sticky）

左侧 wordmark `LAC`；右侧 `Method` / `Results` 两个页内锚点，再右侧是 `Paper`、`Code` 两个文字链接。外部链接未提供时隐藏而不是留死链。

### 5.2 Hero

- eyebrow：`ROBOT IN-CONTEXT LEARNING`
- H1：`Contextualizing Latent Actions for In-Context Robot Manipulation`
- 副标题：`One human video is enough. LAC selects the matching stage, extracts its latent action, and adapts it to the robot's current scene.`（2026-12-08 删除 `— no action labels, no fine-tuning.`，避免超出论文表述）
- 按钮：`Paper`（次要）、`Code`（次要）
- 主视觉：tube transfer 的 LAC 真机片段（`media10.mp4`），muted、loop、进入视口播放；右下角小标签 `REAL ROBOT · TUBE TRANSFER`
- 下方一行三个问题卡片，对应 deck 第 1 页：

```
01 SELECT    Which reference stage should the robot consult now?
02 EXTRACT   How should that stage change future prediction?
03 ADAPT     How should it be adapted to the current scene?
```

### 5.3 01 · SELECT

- 2026-12-07 重做，见 §14。旧的“单个 observation + 一个动画括号 + DINO 特征面板”已被多 query 时间轴取代。

### 5.4 02 · EXTRACT

- kicker：`02 · EXTRACT`
- H2：`How is the reference used for future prediction?`
- 正文：`A frozen latent action model encodes the selected state change into a latent action z_r. No action labels are used.`
- 视觉：显式五段流程 `start/end 图像 → DINO → DINO features → LAM Encoder → z_r`。
  - 端点栈：`image9.jpg` = ŝ，`image7.jpg` = ê，下方标签 `Start / end`
  - `DINO` 节点（右上角 ❄ 符号表示 frozen）
  - DINO 特征栈：`image13.png` / `image14.png` 两张 DINO 特征图，下方标签 `DINO features`
  - `LAM Encoder` 节点（右上角 ❄ 符号表示 frozen）→ 输出胶囊 `z_r`
  - 桌面横向箭头；≤700px 竖排，箭头向下

### 5.5 03 · ADAPT

- kicker：`03 · ADAPT`
- H2：`How does the reference reach the robot's action?`
- 正文：`The latent action is contextualized with the current observation and instruction, producing a subgoal that guides the action head.`
- 视觉：重画 deck 第 4 页的架构图（HTML + 内联 SVG 箭头）：
  - 顶部：当前观测图（`image11.png`）+ 指令气泡 `"Put the objects into the drawer."` → `VLM Encoder` → `z_b`
  - `z_b` 从上方、`z_r` 从左侧同时汇入 `Contextualize`，融合为 `z_d`
  - `z_d` → subgoal 热力图（`image18.png`）→ `Action Head (conditional flow matching)` → `A_t`
  - 2026-12-07 修正：Contextualize 的输入是 `z_b + z_r`；删除 Subgoal 下方 `DINO nearest-neighbor visualization` 小字和旧的 `z_b + Subgoal` join 标签

### 5.6 01 · FOLLOW

- kicker：`01 · FOLLOW`
- H2：`LAC follows the human reference.`
- 正文：`Same instruction, two different references. LAC follows the demonstrated object; Zero-WAM follows the wrong one.`
- 视觉：2 行 × 3 列对比表。
  - 列：`Human ref` / `LAC` / `Zero-WAM`
  - 行 A：`Move the orange tube into the corresponding slot of the blue tube.` 视频：`media5` / `media3` / `media4`
  - 行 B：`Move the blue tube into the corresponding slot of the orange tube.` 视频：`media6` / `media2` / `media1`
  - LAC 单元覆盖绿色 `Succeeds in following`；Zero-WAM 单元覆盖红色 `Fails to grasp the correct tube`。
- 小字：`Robot videos speed up by 2×.`

### 5.7 02 · EXPERIMENTS

- kicker：`02 · EXPERIMENTS`
- H2：`LAC generally performs better than Zero-WAM.`
- 正文：`Each card shows one rollout per method. The badge is the average score improvement over 40 rollouts per task.`
- 视觉：四张任务卡，每张内为 `LAC | Zero-WAM` 并排视频 + 该 rollout 的分数/耗时 + 平均提升角标：

| 任务 | LAC | Zero-WAM | 角标 | 视频 |
|---|---|---|---|---|
| Tray arrangement | 1.0 · 33.4s | 1.0 · 64.4s | +17.5% | `media8` / `media12` |
| Drawer storage | 1.0 · 44.0s | 0.0 · 59.6s | +43.4% | `media9` / `media7` |
| Tower building | 0.875 · 88.0s | 0.625 · 176.0s | +43.8% | `media11` / `media13` |
| Tube transfer | 1.0 · 25.7s | 1.0 · 50.7s | +27.5% | `media10` / `media14` |

- 小字：`Robot videos speed up by 2×. Shown clips are representative rollouts, not the success rate.`

> 数字以 1127 版为准。按 deck 原文标注：卡片是单条 rollout 的 Score/Time，角标是 40 rollouts 的平均提升；页面不额外推断 Score/Time 的内部定义。

### 5.8 页脚（原结尾段落已移除）

- 2026-12-06 按用户要求移除 `In one sentence` 结尾段落（含大字 `One video. No action labels. No fine-tuning.` 和该处的隐藏 Paper/Code 按钮）。
- 保留页脚：`LAC · Contextualizing Latent Actions for In-Context Robot Manipulation`
- Paper/Code 仍保留在顶部导航和 hero（未提供时隐藏）。

## 6. 视觉系统

- 背景 `#FBFAF8`，卡片/媒体底 `#FFFFFF`，正文墨色 `#0F172A`，次要文字 `#64748B`，分隔线 `#E7E5E4`。
- 强调色：reference 橙 `#B45309`，robot/current 蓝 `#1D4ED8`，subgoal/success 绿 `#047857`，failure 红 `#B91C1C`。
- 字体：`Inter, "Helvetica Neue", Arial, "Noto Sans SC", system-ui, sans-serif`；不加载外部字体，避免国内网络和隐私问题。
- 版式：最大宽度 1180px，12 列网格；section 上下留白 96–140px；H2 使用 `clamp(30px, 4vw, 48px)`；正文 17–19px，行高 1.65。
- 媒体：16:9 或 4:3 圆角 14px，1px 边框，轻阴影；视频上方不加播放器 chrome，只保留 hover 时的播放/暂停按钮。
- 节奏：每个 section 一个编号 + 一条 hairline；右侧进度轨用 2 个点（Method / Results），当前点拉长。

## 7. 交互与性能

- 视频统一 `muted playsinline loop preload="none"` + `poster`，用 IntersectionObserver 在 ≥50% 可见时 `play()`，离开时 `pause()`；`prefers-reduced-motion: reduce` 时不自动播放，显示播放按钮。
- 首屏只加载 hero 的 poster；hero 视频在 `load` 后延迟请求。
- 所有视频转码为 720p H.264（CRF 27–28，`-movflags +faststart`，去掉音轨）。预算：单段 ≤ 3.5MB、全站视频 ≤ 25MB；不裁剪长片段，超预算时先升 CRF 再考虑降分辨率。
- 页面首屏（HTML + CSS + JS + hero poster）控制在 300KB 以内；hero 视频在 `load` 之后才请求。
- 滚动 reveal 用 IO + CSS transform/opacity，时长 300ms，不做视差。
- 进度轨点击可跳转到对应 section；当前 section 用 `aria-current` 标记。
- 键盘可访问：视频有可聚焦的播放/暂停按钮，链接有可见 focus ring；对比度达到 WCAG AA。
- 不引入 JS 框架、构建工具或第三方 CDN；`main.js` 预计 < 150 行。

## 8. 素材管线

`scripts/build_assets.py`（提交进仓库）负责从 PPT 抽取素材，保证可复现：

1. 解压 pptx 到临时目录，读取 `ppt/media/`。
2. 按 slide XML 中的位置把 14 段视频映射到语义文件名（`media13` 在 XML 里缺 `r:link`，按位置和 poster `image32.png` 认定）：
   - `follow_a_human.mp4` ← media5
   - `follow_a_lac.mp4` ← media3
   - `follow_a_zero.mp4` ← media4
   - `follow_b_human.mp4` ← media6
   - `follow_b_lac.mp4` ← media2
   - `follow_b_zero.mp4` ← media1
   - `tray_lac.mp4` ← media8；`tray_zero.mp4` ← media12
   - `drawer_lac.mp4` ← media9；`drawer_zero.mp4` ← media7
   - `tower_lac.mp4` ← media11；`tower_zero.mp4` ← media13
   - `tube_lac.mp4` ← media10；`tube_zero.mp4` ← media14
3. 用 `imageio_ffmpeg` 的 ffmpeg 转码：`-vf scale=-2:720 -c:v libx264 -crf 27 -preset slow -an -movflags +faststart`。
4. poster 优先复用 PPT 自带的首帧（`image20–image33.png`），缺图时再从视频第 1 秒抽帧；统一转成 1280×720 JPEG（质量 82）。
5. 抽取静态素材：`image1–10.jpg` → `assets/img/ref_frame_01..10.jpg`；`image11.png` → `observation.png`；`image12/13/14/18.png` → `heatmap_*.png`；`image9/7.jpg` → `extract_start/end.jpg`。
6. 输出 `assets/manifest.json`，记录源文件、目标文件、尺寸和字节数，便于检查体积预算。
7. 源 pptx 不提交仓库（74MB），脚本接受 `--pptx` 参数指向本地路径。

## 9. 文件结构

```
lac-demo/
├── index.html
├── assets/
│   ├── css/style.css
│   ├── js/main.js
│   ├── img/*.jpg|png|webp
│   ├── video/*.mp4
│   └── manifest.json
├── scripts/build_assets.py
├── docs/superpowers/specs/2026-12-02-lac-demo-site-design.md
├── README.md
└── .nojekyll
```

## 10. 部署

**当前决定：已发布（2026-12-07）。** 用户选择把现有仓库 `cxh-cxh/lac-demo` 改为 public 并开启 GitHub Pages。

- 站点：`https://cxh-cxh.github.io/lac-demo/`
- 分支/目录：`main` 根目录；`.nojekyll` 避免下划线目录被忽略。
- 注意：Pages 站点与仓库都是公开的；Pages 还会暴露 `docs/`、`tests/`、`scripts/`。页面包含真机视频（含手部画面）。
- 如后续需要恢复匿名，必须先关闭 Pages、把仓库改回 private，并视情况清理历史。

## 11. 留给构建者的决定

- 具体断点（建议 1024 / 768 / 560）和 12 列如何折叠。
- reveal 的具体缓动和延迟；进度轨在移动端是否隐藏（建议隐藏）。
- 视频 poster 取第 1 秒还是中间帧，以画面信息量为准。
- 四张结果卡在桌面是 2×2 还是单列横向滚动（建议 2×2）。
- 是否把静态帧转成 WebP（建议是，带 jpg 回退不必要，现代浏览器都支持）。

## 12. 已确认 / 待补

**已确认**

- 已发布到 GitHub Pages（§10），站点和仓库公开。
- 所有数字以 1127 版为准。
- 用户已在 2026-12-07 确认公开发布；后续宣传前仍需确认匿名状态和视频许可。

**待补（不影响本地开发）**

- Paper 链接（arXiv / OpenReview / PDF）。
- Code 链接（GitHub repo）。
- 是否要在 hero 放作者/机构（PPT 里没有）。
- 仓库名已确定为 `lac-demo`。

## 13. 修订（2026-12-06）：结果区改为视频画廊

**决定**：移除 §5.7 的四张任务卡 + 8 段真实结果视频，替换为一个按实验组切换的视频画廊。用户已确认当前阶段全部使用占位视频。

**结构**

```
[ Standard ] [ Unseen objects ] [ Unseen backgrounds ] [ New tasks ]
┌──────────────────────┬──────────────────────┐
│ Human reference      │ Robot · LAC          │
│ 16:9 video           │ 16:9 video           │
└──────────────────────┴──────────────────────┘
Human
LAC  [PLACEHOLDER]
Placeholder slates are not experimental results.

MODEL   [ LAC ] [ Zero-WAM ]
TASK    [ Tray arrangement ] [ Tower building ] [ Drawer storage ] [ Tube transfer ]
```

- 四个实验组：`Standard`、`Unseen objects`、`Unseen backgrounds`、`New tasks`。
- 每组两行标签选项，和实验组切换键同一套 pill 样式：
  - `MODEL`：`LAC` / `Zero-WAM`
  - `TASK`：前三组用论文四个真机任务（Tray arrangement、Tower building、Drawer storage、Tube transfer）；新任务组用 `New task 1–4` 占位，不把仿真任务名标成真机结果。
- 组说明文字位于实验组切换键下方、视频上方；切换实验组时更新。
- 点击任一选项：按 `组 + 任务 + 方法` 组合换片。左侧 human reference 使用任务的 `data-video-human`，右侧 robot 使用 `data-video-<method>`；换 Model 只换右侧，换 Task 两侧一起换并同时播放。
- 切换实验组：换出该组的 Task 行，保留当前 Model 选择；两侧载入该组第一个任务的 poster，暂停不自动播放。
- 选项是原生 `<button>`，视觉与实验组 pill 一致，键盘可聚焦、`aria-pressed` 表达选中；Task 按钮自带 `lac` / `zero` 两套视频与 poster 路径。

**占位素材**

- `scripts/build_placeholders.py` 生成 48 段 2 秒、1280×720、H.264、无音轨的 slate 视频 + 对应 JPEG poster（每组每任务：human / LAC / Zero-WAM），写入 `assets/video/ph_*.mp4`、`assets/img/ph_*.jpg`，并生成 `assets/placeholders.json`。
- slate 文案包含实验组、任务、方法和右上角 `PLACEHOLDER`，避免被误认为实验结果。
- 页面加常驻 `Placeholder` 徽标和一句说明：`Placeholder slates are not experimental results.`

**文案**

- H2：`Real-robot experiments.`
- lede：`Pick a clip to play. All clips in this section are placeholders until the final media is cleared.`
- 组说明：标准组 `Four seen tasks with the original objects and tabletop. 40 trials per task.`；unseen 物体 `Held-out object instances for the same four tasks.`；unseen 背景 `Same tasks and objects, with the tablecloth replaced.`；新任务 `Tasks held out from post-training.`
- 不在选项上保留旧版 Score/Time/百分比；等真实片段到位后再随片段一起加回。

**素材预算**

- 删除 7 段不再引用的旧结果片段（tray/drawer/tower 各 2 + tube_zero）及 7 张 poster；`tube_lac` 仍用于 hero。
- 旧片段保留在 git 历史（`a87d04a`）并可由 `scripts/build_assets.py` 重新生成。
- 48 段占位视频约 0.7MB；全站视频仍受 25MB / 单段 3.5MB 约束。

**2026-12-06 后续修订**

- 结尾 `In one sentence` 段落整体移除，只保留页脚。
- 结果区下方由 32 张缩略图卡改为每组两行 pill 选项（`MODEL` 和 `TASK`），与实验组切换键同款。
- 2026-12-07：单播放器改为左右并排的 human reference / robot 双播放器；占位素材增至 48 段（human + 两种方法）。

**非目标**

- 不把占位片段伪装成实验结果，不在占位阶段新增数字或结论。
- 不引入构建步骤或后端；画廊仍由 `main.js` 渐进增强。

## 14. SELECT 重做（2026-12-07）

**需求**：把 SELECT 从“单个 observation + 一个括号”改成“一串机器人执行 observation，每个在同一 human 视频时间轴上对应自己的 start/end”。

**方案选择**：A（推荐并已确认）是单时间轴 + 多行区间；B（单时间轴叠色条）未采用，因为同时只能看清一个区间。

**数据（真实 locator 输出，不编造）**

`C:\Users\cxh17\Downloads\episode_0005_viz_bundle.zip`：drawer_1 / Episode 5 / 27 traces；页面使用 figure 选出的 10 个 query（step 0,2,…,18）。

| query | step | interval (float) | start frame | end frame |
|---|---|---|---|---|
| t0 | 0 | [5.7, 34.2] | 6 | 34 |
| t2 | 60 | [56.8, 72.2] | 57 | 72 |
| t4 | 120 | [80.9, 90.5] | 81 | 90 |
| t6 | 180 | [81.6, 90.7] | 82 | 91 |
| t8 | 240 | [103.0, 117.7] | 103 | 118 |
| t10 | 300 | [130.1, 139.4] | 130 | 139 |
| t12 | 360 | [149.5, 158.8] | 150 | 159 |
| t14 | 420 | [176.8, 185.8] | 177 | 186 |
| t16 | 480 | [194.3, 202.9] | 194 | 203 |
| t18 | 540 | [218.8, 233.5] | 219 | 233 |

Reference video：`reference_WIN_20261025_15_42_09_Pro.mp4`（bundle 内），640×480，29.97 fps，12.6s；页面使用 frame 0–240。

**布局**

```
01 · SELECT
Which stage should the robot consult?
At every policy query ... re-localized, not advanced on a schedule.

[Current observation] → [DINO] → [Locator] → [Start / end]

HUMAN REFERENCE
[10 sampled frames, no frame labels]

t0  [obs]  ├─[6–34]─────────────────────────┤
t2  [obs]  ────────────├─[57–72]───────────┤
t4  [obs]  ──────────────────├─[81–90]─────┤
t6  [obs]  ───────────────────├─[82–91]─────┤
t8  [obs]  ──────────────────────────├─[103–118]
t10 [obs]  ────────────────────────────────├─[130–139]
t12 [obs]  ...
t14 [obs]  ...
t16 [obs]  ...
t18 [obs]  ───────────────────────────────────────├─[219–233]

SELECTED QUERY t0 · step 0
start f6 [img]         end f34 [img]
```

- 时间轴帧带只出现一次；10 行共用 0–240 的横轴。
- 每行左侧是 1:1 observation 缩略图，右侧是 bar + 两端 tick + 区间文字。
- 10 行都是 `<button>`；默认选 t0。点击/键盘选中后，bar 变深色，下方 detail 换成该 query 的 start/end 大图与 frame 号。
- 桌面 10 帧时间轴；移动端 10 帧铺满一行，行内仍用 38px query + 44px observation 列，不横向滚动。时间轴不显示 frame 范围或单帧标签。
- 标题、kicker 和“re-localized”正文保留。

**移除**

- 旧的 10 帧 `ref_frame_01..10` 时间轴和橙色动画括号。
- 右侧 observation + DINO 特征面板，以及 `Current observation → DINO → Locator → Reference interval` 流程条。
- `setupLocator()` 及其 5 秒定时器；改为 `setupSelect()`。
- `ref_frame_02/04` 仍供 EXTRACT 使用，其余旧帧保留但不再被 SELECT 引用。

**素材**

`scripts/build_select_assets.py --viz <png> --video <mp4> --out .`：

- 从 composite 的固定网格裁出 10 张 observation（320×320 → 240×240 JPEG）和 10 对 start/end。
- 从 reference video 抽 10 帧（0, 27, 53, 80, 107, 133, 160, 187, 213, 240），320×240 JPEG。
- 写入 `assets/img/select_obs_01..10.jpg`、`select_start_01..10.jpg`、`select_end_01..10.jpg`、`select_ref_01..10.jpg` 和 `assets/select.json`。

**非目标**

- 不把不同 episode 的帧混进这一条时间轴；bundle 的 27 条 trace 中只取 figure 的 10 个步。
- 不添加自动播放动画；区间推进由 10 行静态 bar 表达。
- 不改 EXTRACT/ADAPT/FOLLOW/RESULTS 的内容。



## 15. Standard 实验组接入真机视频（2026-12-08）

**需求**：Standard 组不再使用占位 slate，改为真机 LAC / Zero-WAM rollout 与对应的 human reference；其余三组暂时保留占位。

**任务与文件夹映射**

Camera Roll 顶层目录按任务分组：1 = Tray arrangement，2 = Tower building，3 = Drawer storage，4 = Tube transfer。Standard 组每个任务取 X-1 变体的第一段完整演示作为 human reference。

**任务顺序（2026-12-08）**：页面按钮统一为 Tray arrangement → Tower building → Drawer storage → Tube transfer；默认选中 Tray arrangement，初始视频同步换成 standard_tray_*。

| 任务 | human reference | LAC | Zero-WAM |
|---|---|---|---|
| Tray arrangement | Camera Roll/1/1-1/WIN_20261023_18_01_39_Pro.mp4 | lawam_arrange_tray.mp4 | zerowam_arrange_tray.mp4 |
| Tower building | Camera Roll/2/2-1/WIN_20261023_18_45_46_Pro.mp4 | lawam_build_tower.mp4 | zerowam_build_tower.mp4 |
| Drawer storage | Camera Roll/3/3-1/WIN_20261025_15_40_16_Pro.mp4 | lawam_drawer.mp4 | zerowam_drawer.mp4 |
| Tube transfer | Camera Roll/4/4-1/WIN_20261025_19_03_36_Pro.mp4 | lawam_transfer_tube.mp4 | zerowam_transfer_tube.mp4 |

**时长核对**：机器人的四个源片与 1127 deck / 论文表一致 —— Tube 25.7s / 50.7s，Tray 33.4s / 64.4s，Drawer 44.0s / 59.6s，Tower 88.0s / 176.0s。页面沿用 deck 的 2× 播放；human reference 保持实时。

**转码**

scripts/build_standard_assets.py --robot-dir <新建文件夹> --human-dir <Camera Roll> --out .

- 机器人：setpts=PTS/2 + fps=30，960×540，H.264 CRF 28，无音轨，+faststart。
- Human：实时，960×720，H.264 CRF 27。
- 输出 assets/video/standard_{task}_{human,lac,zero}.mp4 和同名 poster（编码后第 1 秒抽帧）。
- 画廊面板宽度不足 500px，960 宽已覆盖 2× 屏；12 段合计约 12.4MB，全站约 17.9MB。

**页面行为**

- Standard 的四个 task button 加 data-real="true"，路径改为 assets/video/standard_* / assets/img/standard_*。
- setupGallery() 根据 data-real 切换 .gallery-badge、.gallery-honesty、#gallery-fine-print 的 hidden；真机组不显示 Placeholder 标签。
- Standard 的 group note 增加 Robot clips play at 2× speed.；其余组仍显示 placeholder 说明。
- build_placeholders.py 现在只生成 Unseen objects / Unseen backgrounds / New tasks 三组（36 段）；assets/placeholders.json 同步移除 Standard。
- check_site.py 校验 real 任务使用 standard_ 前缀、placeholder 任务使用 ph_ 前缀；磁盘仍为 55 段（19 real + 36 placeholder）。
