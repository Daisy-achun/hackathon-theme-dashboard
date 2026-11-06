# 高校黑客松 · 作品主题看板

**Hackathon Theme Dashboard** — 按大学生、年轻人痛点与校园场景复筛，使用七个目标领域加“不符合”的八类体系，对照不同黑客松与年份的作品方向，并从统计结果直接查看原始项目。

目前收录 **1,530 个项目、6 组赛事来源**。提供主题分布、跨赛事热力图、占比 / 数量切换、作品搜索和主题筛选，适合用于青年创新方向调研、跨赛事题材对照与案例检索。

## 当前版本：青年需求复筛

2026-11-05 按大学生、年轻人痛点与校园场景重新判断全部 1,530 项，不从旧15类直接映射。七个目标领域 + 不符合，共8类，均保留在看板中。

当前判定：相关 918 项，不符合 612 项；学业和求职 308、关系和社交 133、健康和生活 115、兴趣和体验 129、个人理财 27、情绪和心理 102、其他 104。

“其他”仅指相关但不属于六个具体领域；“不符合”指受众/功能场景不符或文本证据不足。功能场景可被年轻人复用，并不等于项目原作者明确将年轻人作为目标用户。结论是基于本地采集快照的语义判定，非实地用户验证，边界项目可结合卡片中的理由、原文和旧分类复核。

- `analysis/youth_review/criteria.md`：纳入、排除和分类规则。
- `analysis/youth_review/input/`：冻结的逐项输入，2026年利用已有更完整描述。
- `analysis/youth_review/decisions/*.codes`：人工/LLM逐项语义判定索引（0至7）；不是关键词规则。
- `analysis/youth_review/review_results.json`：逐项结果、置信度、理由、原文片段、来源与旧分类。
- `analysis/youth_review/summary.json`：总数与分赛事复算。
- `app/data/works_youth/`：本版前端数据；`works/` 与 `topics_legacy15.json` 保留旧分类。

```bash
python3 scripts/review_youth_projects.py
python3 scripts/build_miaoda.py
```

原始15类导入工具仅更新旧 `works/`，若更新原始项目需重新冻结输入并逐项复筛；不能直接复用索引判定到变更后的作品列表。

## 功能

- **跨赛事对照**：AdventureX、HackMIT 按 2025 / 2026 分开统计，与知乎校园黑客松、腾讯 PCG 获奖作品对照。
- **双口径热力图**：切换赛事内主题占比与作品数量，色阶、标题和图例同步更新。
- **统计到案例**：点击主题条形或热力图格子，进入对应主题的作品列表。
- **作品检索**：按赛事、主题和关键词筛选，查看简介、官方赛道、置信度、封面与原帖链接。
- **离线浏览**：支持模块化前端、单文件 HTML 和适配妙搭的自包含发布文件。
- **可追溯分析**：保留主题标注批次、原始公开画廊快照及导入审计记录。

## 数据范围

| 来源 | 项目数 | 口径 |
| --- | ---: | --- |
| AdventureX 2025 | 222 | 已采集公开画廊快照 |
| AdventureX 2026 | 244 | 按 `advx-2026` 赛事字段筛选 |
| HackMIT 2025 | 319 | 已采集公开画廊快照 |
| HackMIT 2026 | 299 | 官方接口公开画廊，去重数与接口总数一致 |
| 知乎校园黑客松 2026 第二期 | 434 | 已采集公开画廊快照 |
| 腾讯 PCG 校园 AI 产品创意大赛 | 12 | 公开获奖短名单，非全量投稿 |
| **合计** | **1,530** | **六组来源，不代表六个独立赛事品牌** |

旧版15类主主题来自作品标题、简介和功能描述的 LLM 语义标注；本版 `topic` 改为七个目标领域 + 不符合，每个项目仅归入一类；`topic_conf` 记录 high / mid / low 置信度。官方 `event_theme` / `tracks` 作为独立旁证，不直接当作主主题。

标注是研究辅助判断，不是赛事官方分类。低置信项目需要结合原帖复核。不同赛事的征集规则、公开范围和样本规模不同，数量与占比都应结合来源口径解释，尤其不要将 PCG 获奖短名单与其他赛事公开作品池视为同类总体。

## 本地运行

前端使用原生 HTML、CSS、JavaScript ES Modules，无需 npm 安装或构建工具。Python 3 用于启动预览服务与打包。

```bash
git clone https://github.com/Daisy-achun/hackathon-theme-dashboard.git
cd hackathon-theme-dashboard
python3 -m http.server 8765
```

浏览器打开 **http://127.0.0.1:8765/app/**。模块版通过 `fetch` 读取 JSON，需要 HTTP 服务，不能直接用 `file://` 打开 `app/index.html`。

### 离线单文件

```bash
python3 scripts/build_bundle.py
```

生成根目录 `theme_dashboard.html`，可直接在浏览器打开；PCG 本地封面仍引用仓库内图片。需要连同图片一起内嵌的发布文件时运行：

```bash
python3 scripts/build_miaoda.py
```

生成 `dist/miaoda/index.html`，脚本、样式、数据与本地封面均内嵌，不依赖本地 JSON 或模块脚本请求。外部项目封面和原帖链接仍需要联网。

## 项目结构

```text
app/                          日常维护入口：模块化前端
  css/                        样式、色彩与组件
  js/                         数据加载、统计、交互和视图
  data/
    topics.json               七个目标领域 + 不符合，8类顺序
    sources.json              赛事来源注册表
    events.json               赛事说明与口径
    meta.json                 看板元信息
    works/                    ax / ax26 / hm / hm26 / zh / pcgai
  assets/pcgai_covers/         PCG 本地封面
scripts/
  build_bundle.py             生成单文件 HTML
  build_miaoda.py              生成自包含妙搭发布文件
  import_axhm2026.py           AdventureX 2026 标注合并与赛事筛选
  analyze_goals.py             附带的年轻人目标分析脚本
analysis/                     标注批次、原始快照、分类依据与审计
  axhm2026/                   2026 年 AX / HM 增补流水线
data/                         年轻人目标分析原始 CSV（另一条研究线）
legacy/                       重构前页面备份
.spark/deployment.json        当前妙搭应用绑定记录，不含凭据
theme_dashboard.html          单文件构建产物
dist/                         自包含发布产物，生成后不提交 Git
```

本仓库也保留既有的“年轻人目标聚类分析看板”及相关研究数据；它是独立分析入口，不计入上方黑客松作品总数。其分析脚本额外依赖 `jieba`、`numpy`、`scikit-learn`，运行主看板不需要安装这些包。

## 扩展与维护

1. 在 `app/data/works/` 新增项目 JSON，字段遵循已有记录的 `id / src / title / desc / topic / topic_conf / event_theme / tracks / cover / url`。
2. 在 `sources.json` 注册来源，`topic` 使用 `topics.json` 中的规范名称。
3. 更新 `events.json` 中的样本范围、年份和采集说明。
4. 启动 HTTP 服务检查年份切换、主题筛选、搜索及热力图，再重新打包。

公开画廊内容、项目简介和封面归原作者及来源平台所有。仓库用于研究与可追溯展示，不主张对第三方内容的所有权；再分发时应遵循原来源的使用条件。

## 2026 年增补与复算

AdventureX / HackMIT 的 2025、2026 年分别注册为独立来源，避免混年计数。

AdventureX 的原始快照和六批标注位于 `analysis/axhm2026/`。快照共 354 条，包含多个活动；以原始 `eventSlug` / `submissionEventSlugs` 筛选 `advx-2026` 后为 244 条，排除其他活动 110 条。保留全部原始批次，只将本届项目导入看板。现有主题的空格差异会归一到 `topics.json`，不改变分类语义。

```bash
python3 scripts/import_axhm2026.py
python3 scripts/build_bundle.py
```

导入审计：`analysis/axhm2026/ax2026_import_audit.json`。这些数量均指公开采集快照，并非对全部报名或投稿数量的推断。

HackMIT 2026 使用 Plume 官方公开接口 `/api/v3/projects/gallery?hackathon_id=hack-2026&page=…`，13 页共 299 个唯一项目，与接口 `total_projects` 一致。分页响应与内容分类依据保留在 `analysis/axhm2026/hm_*`，按项目描述和功能判定主主题，官方赛道不充当主主题。

HackMIT 的内容语义分类为 high 199 / mid 88 / low 12；12 个低置信项目缺少实质说明，主题为暂定。32 项缺少封面，界面使用空封面提示。当前官方画廊总数 299 与早先第三方页面所述 301 存在差异，本看板采用可复算的官方接口快照。

离线复算 HackMIT（不重新联网）：

```bash
python3 analysis/axhm2026/hm_label_review.py
python3 analysis/axhm2026/hm_normalize.py
python3 scripts/build_bundle.py
```

## 妙搭线上部署

- 访问：https://bytedance.feishuapp.com/app/app_17hetdjhb3t
- 管理：https://miaoda.feishu.cn/app/app_17hetdjhb3t
- 权限：`Tenant` + `require_login=true`（2026-11-05 服务端回读确认）。按飞书租户身份限制，不是公司内网 IP 白名单。
- 当前发布内容为 `dist/miaoda/index.html` 自包含版本，脚本、样式、JSON 数据及本地封面均内嵌，避免托管路径导致初始化停在“加载中”。包含主题占比/数量切换。
- 应用绑定记录：`.spark/deployment.json`。更新时复用相同 app ID：

```bash
python3 scripts/build_miaoda.py
lark-cli apps +html-publish --app-id app_17hetdjhb3t --path ./dist/miaoda --as user
lark-cli apps +access-scope-get --app-id app_17hetdjhb3t --as user
```

发布成功与访问范围已通过 CLI 验证；未登录浏览器确认会转到飞书登录页，尚未在已登录会话中复核线上交互。

总览图表仅统计相关的 918 项、七个目标领域，占比分母为各赛事符合条件作品数；原帖浏览保留全部 1530 项，包含 612 项“不符合”。

2026-11-06：腾讯 PCG 因相关样本仅5项，不再进入总览统计、热力图及其分母。总览为其余5组赛事的913项相关作品；原帖浏览仍保留PCG获奖作品与原始总数。
