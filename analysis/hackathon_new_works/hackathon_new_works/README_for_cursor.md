# 新作品池打包 · 给 Cursor 整合进数据看板

生成时间：2026-11-05（Asia/Shanghai）
目标看板：`theme_dashboard.html`（大学生黑客松主题看板）

## 包含文件

| 文件 | 条数 | 说明 |
| --- | --- | --- |
| `works_zhihu_hackathon_2026_p2_enriched.json` | 434 | **主用**：知乎黑客松 2026 第二期，含官方赛道主题 |
| `works_zhihu_hackathon_2026_p2.json` | 见文件 | 未富集的原始列表（可选） |
| `tencent_pcgai_winners.json` | 12 | 腾讯PCG校园AI产品创意大赛·获奖短名单（主用） |
| `works_tencent_pcgai_winners.json` | 12 | Overheard 精简版（可选） |
| `tencent_pcgai_notes.md` | — | 腾讯源说明 |

## 知乎字段（enriched）

- `activity_code`: `zhihu_hackathon_2026_p2`
- `theme_map`: {"1": "灵感引擎", "2": "引力场", "3": "刘看山", "4": "灵魂匹配局", "5": "知识炼金场", "6": "跨次元游乐场"}
- 作品建议映射到看板：`src="zhihu"`，`theme`/`tracks` 用官方赛道（可多选），`url` 用**项目详情页**，`cover` 若有则保留
- 详情页格式：`https://www.zhihu.com/hackathon/project/{project_id}?activity_code=zhihu_hackathon_2026_p2`（勿用列表页 `?project_id=`，会停留在作品列表）
- 来源页：https://www.zhihu.com/hackathon?activity_code=zhihu_hackathon_2026_p2

## 腾讯PCG字段

- 仅**最终获奖**约 12 条，非全量投稿
- `theme` = 结果页赛题（①–⑤/开放）；部分优秀奖结果页未标赛题
- `url` 统一 https://join.qq.com/pcgai/results （无独立作品页/封面）
- 赛题包文档不是作品库：https://docs.qq.com/sheet/DRmhOd1FHUWd6UnZ6?tab=pnz3qd

## 整合要求（给 Cursor）

1. 原帖浏览增加赛事切换：知乎黑客松、腾讯PCG（保留 AdventureX / HackMIT）
2. **不要**用技术栈当标签；主题用赛事官方 theme/赛道
3. 条形图可点 → 筛到对应作品
4. 标明知乎 N=434、腾讯PCG=获奖短名单 N=12，勿与全量投稿混淆
5. 看板路径习惯：`/workspace/college_hackathons/theme_dashboard.html`
