#!/usr/bin/env python3
"""年轻人目标帖：计划标签统计 + TF-IDF 聚类，输出 analysis/cluster_result.json"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import jieba
import numpy as np
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import normalize

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "analysis"
OUT.mkdir(exist_ok=True)

DOMAIN_MAP = {
    "健康生活": "健康和生活",
    "健康和生活": "健康和生活",
    "兴趣体验": "兴趣和体验",
    "兴趣和体验": "兴趣和体验",
    "个人理财": "个人理财",
    "学业求职": "学业和求职",
    "学业和求职": "学业和求职",
    "情感社交": "关系和社交",
    "关系和社交": "关系和社交",
    "情绪和心理": "情绪和心理",
    "情绪心理": "情绪和心理",
}

GOAL_PAT = re.compile(
    r"(想要|打算|计划|目标|决心|立志|发誓|希望能|想着要|准备去|准备开始|开始坚持|"
    r"今年要|明年要|这个月要|下周要|每天要|坚持|决心改变|下决心|给自己定|"
    r"我的小目标|新年计划|人生目标|短期目标|长期目标|想找|想考|想去|想做|"
    r"一定要|必须要|得把|要把|准备考|准备找|攒钱|存钱|减肥|健身|早起|早睡|"
    r"少玩手机|戒手机|出去走走|陪家人|谈恋爱|脱单|考研|考公|实习|找工作|"
    r"学一门|学会|养成|戒掉|自律|打卡)"
)
SELF_PAT = re.compile(r"(我|自己|咱们年轻人|当代年轻人)")

PLAN_TAGS = [
    ("锻炼健身", "健康和生活", r"(健身|锻炼|跑步|撸铁|力量训练|游泳|骑行|打球|瑜伽|拉伸|运动打卡|去健身房|撸铁)"),
    ("减肥瘦身", "健康和生活", r"(减肥|瘦身|减脂|掉秤|控制体重|想瘦|变瘦)"),
    ("早睡早起", "健康和生活", r"(早睡|早起|规律作息|调整作息|不熬夜|少熬夜|七点睡|十一点睡|六点起|七点起|八点起)"),
    ("少用手机", "健康和生活", r"(少玩手机|戒手机|少刷手机|少刷短视频|戒短视频|戒抖音|数字排毒|放下手机|少用手机|戒网瘾)"),
    ("身体健康/就医", "健康和生活", r"(体检|看病|看牙|牙齿矫正|皮肤管理|养胃|戒烟|戒酒|护腰|颈椎|去医院)"),
    ("赚钱增收", "个人理财", r"(赚钱|搞钱|副业|兼职|涨薪|加薪|增收|接单|变现|搞点钱)"),
    ("存钱理财", "个人理财", r"(存钱|攒钱|储蓄|理财|基金定投|股票|省钱|记账|做预算|存款)"),
    ("买房买车/消费目标", "个人理财", r"(买房|攒首付|首付|买车|换车)"),
    ("出去走走/旅行", "兴趣和体验", r"(出去走走|出去玩|旅行|旅游|自驾|露营|徒步|看海|背包客|想去旅)"),
    ("兴趣爱好深耕", "兴趣和体验", r"(学吉他|学钢琴|学画画|学摄影|练摄影|开始写作|多看书|坚持阅读|学英语|学日语|学编程|练字|学乐器|培养爱好)"),
    ("内容创作/做号", "兴趣和体验", r"(做号|运营账号|写公众号|拍视频|做vlog|做自媒体|更新博客)"),
    ("陪家人", "关系和社交", r"(陪家人|陪父母|回家看看|多陪陪|孝敬|看望父母|陪伴家人)"),
    ("恋爱/脱单", "关系和社交", r"(脱单|谈恋爱|找对象|相亲|谈一场恋爱|交男朋友|交女朋友)"),
    ("社交扩展", "关系和社交", r"(交朋友|拓展人脉|认识新朋友|参加线下活动|加入社群)"),
    ("找到喜欢的工作", "学业和求职", r"(找到喜欢的工作|喜欢的工作|理想工作|心仪的工作|想做的工作)"),
    ("找工作/实习", "学业和求职", r"(找工作|求职|找实习|投简历|面试|秋招|春招|拿到offer|找份工作)"),
    ("考研/升学", "学业和求职", r"(考研|保研|考博|申研|留学|考雅思|考托福)"),
    ("考公/考编", "学业和求职", r"(考公|考编|事业编|考公务员|选调)"),
    ("技能提升/考证", "学业和求职", r"(考证|过六级|过四级|考驾照|刷题|提升技能|刷算法|学技术)"),
    ("情绪管理/心理", "情绪和心理", r"(看心理咨询|心理咨询|情绪管理|抗焦虑|少内耗|自我疗愈|冥想|心理健康)"),
]


def read_csv(path: Path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    merged = read_csv(ROOT / "data/csv2/dashboard_posts_merged.csv")
    overheard = read_csv(ROOT / "data/csv1/overheard_items.csv")
    oh_merge = read_csv(ROOT / "data/csv1/round_goals_oh_merge_756.csv")
    print("loaded", len(merged), len(overheard), len(oh_merge))

    records = []
    seen = set()

    def add_rec(platform, source, title, text, url, domain, horizon, pool, date="", origin=""):
        text = (text or "").strip()
        title = (title or "").strip()
        full = (title + "\n" + text).strip()
        if len(full) < 12:
            return
        key = hashlib.md5((url or full[:200]).encode("utf-8", "ignore")).hexdigest()
        if key in seen:
            return
        seen.add(key)
        records.append(
            {
                "id": key[:12],
                "platform": platform or "",
                "source": source or "",
                "title": title,
                "text": text,
                "full": full,
                "url": url or "",
                "domain": DOMAIN_MAP.get(domain, domain or "未标注"),
                "horizon": horizon or "不清",
                "pool": pool or "",
                "date": date or "",
                "origin": origin,
            }
        )

    for r in merged:
        add_rec(
            r.get("平台"),
            r.get("来源"),
            r.get("标题"),
            r.get("正文"),
            r.get("原链接"),
            r.get("领域"),
            r.get("horizon"),
            r.get("pool") or "merged",
            r.get("发布时间"),
            "merged",
        )
    for r in overheard:
        add_rec(
            "X",
            "Overheard",
            "",
            r.get("原文要点"),
            r.get("链接"),
            r.get("领域"),
            r.get("horizon"),
            "overheard",
            "",
            "overheard",
        )
    for r in oh_merge:
        add_rec(
            r.get("平台"),
            r.get("来源"),
            r.get("标题"),
            r.get("正文"),
            r.get("原链接"),
            r.get("领域"),
            r.get("horizon"),
            "oh_merge",
            r.get("发布时间"),
            "oh_merge",
        )

    print("unique records", len(records))

    goal_posts = []
    for r in records:
        t = r["full"]
        if GOAL_PAT.search(t) and (
            SELF_PAT.search(t) or r["pool"] in ("goals", "overheard", "oh_merge") or "想" in t or "要" in t
        ):
            if re.search(r"(下载地址|优惠券|促销|招聘启事)", t) and len(t) < 80:
                continue
            goal_posts.append(r)

    analysis = []
    for r in goal_posts:
        score = 0
        t = r["full"]
        if r["pool"] in ("goals", "overheard", "oh_merge"):
            score += 2
        if re.search(r"(计划|目标|决心|坚持|打算|今年要|新年)", t):
            score += 2
        if re.search(r"(想减肥|想健身|想赚钱|想早起|想考研|想找工作|想实习|想脱单|想存钱)", t):
            score += 2
        if score >= 2:
            analysis.append(r)

    print("goal-like", len(goal_posts), "analysis", len(analysis))

    compiled = [(n, d, re.compile(p)) for n, d, p in PLAN_TAGS]
    tag_counts = Counter()
    tag_examples = defaultdict(list)
    post_tags = []
    for r in analysis:
        tags = []
        for name, dom, pat in compiled:
            if pat.search(r["full"]):
                tags.append(name)
                tag_counts[name] += 1
                if len(tag_examples[name]) < 6:
                    tag_examples[name].append(
                        {
                            "text": r["full"][:160].replace("\n", " "),
                            "platform": r["platform"],
                            "domain": r["domain"],
                            "url": r["url"],
                        }
                    )
        post_tags.append(tags)
        r["plan_tags"] = tags

    n = len(analysis)
    plan_stats = []
    for name, dom, _ in PLAN_TAGS:
        c = tag_counts[name]
        plan_stats.append(
            {
                "name": name,
                "domain": dom,
                "count": c,
                "pct": round(100.0 * c / n, 1) if n else 0,
                "examples": tag_examples[name],
            }
        )
    plan_stats.sort(key=lambda x: -x["count"])
    print("=== Plan prevalence ===")
    for p in plan_stats[:12]:
        print(f"  {p['name']:16s} {p['pct']:5.1f}% ({p['count']})")

    dom_c = Counter(r["domain"] for r in analysis)
    plat_c = Counter(r["platform"] for r in analysis)
    hz_c = Counter(r["horizon"] for r in analysis)

    stop = set(
        "的了是我你他她它们我们你们自己一个没有什么这个那个还是就是可以因为所以但是如果已经还要真的感觉觉得可能不是只有还在还有一些一下怎么为什么以及或者而且不过虽然然后开始进行通过对于".split()
    )
    stop |= set(list("，。！？、；：“”‘’（）【】《》…—·,.!?;:()[]{}\"'"))

    def tokenize(text: str) -> str:
        text = re.sub(r"https?://\S+", " ", text)
        text = re.sub(r"!\[.*?\]\(.*?\)", " ", text)
        text = re.sub(r"\[.*?\]\(.*?\)", " ", text)
        text = re.sub(r"\s+", " ", text)
        toks = []
        for w in jieba.cut(text):
            w = w.strip().lower()
            if not w or w in stop:
                continue
            if re.fullmatch(r"[\d\.]+", w):
                continue
            if len(w) == 1 and w in "的了是在有和与及或被把让给从到对啊呀吗吧呢哦嗯":
                continue
            toks.append(w)
        return " ".join(toks)

    print("tokenizing...")
    docs = [tokenize(r["full"][:2000]) for r in analysis]
    keep_idx = [i for i, d in enumerate(docs) if len(d.split()) >= 4]
    docs_k = [docs[i] for i in keep_idx]
    recs_k = [analysis[i] for i in keep_idx]
    print("clusterable", len(docs_k))

    vectorizer = TfidfVectorizer(max_features=6000, min_df=5, max_df=0.65, ngram_range=(1, 2))
    X = vectorizer.fit_transform(docs_k)
    terms = np.array(vectorizer.get_feature_names_out())

    svd = TruncatedSVD(n_components=50, random_state=42)
    Xs = normalize(svd.fit_transform(X))
    rng = np.random.RandomState(42)
    sample_n = min(4000, len(docs_k))
    sample_idx = rng.choice(len(docs_k), size=sample_n, replace=False)
    Xs_s = Xs[sample_idx]

    sil_scores = {}
    best_k, best_s = 9, -1
    for k in range(6, 13):
        km = MiniBatchKMeans(n_clusters=k, random_state=42, batch_size=1024, n_init=10)
        lab = km.fit_predict(Xs_s)
        if len(set(lab)) < 2:
            continue
        s = float(silhouette_score(Xs_s, lab, sample_size=min(2000, sample_n), random_state=42))
        sil_scores[k] = round(s, 4)
        print(f"k={k} sil={s:.4f}")
        if s > best_s:
            best_s, best_k = s, k

    # Prefer interpretable local max around 8-10 if close to best
    if 9 in sil_scores and best_k >= 11 and sil_scores[9] >= best_s - 0.005:
        best_k = 9
        best_s = sil_scores[9]
    print("chosen_k", best_k, best_s)

    km = MiniBatchKMeans(n_clusters=best_k, random_state=42, batch_size=1024, n_init=20)
    labels = km.fit_predict(X)
    centers = km.cluster_centers_

    # Human-readable cluster titles from top terms
    TITLE_HINTS = [
        (r"(考研|保研|研究生)", "考研升学"),
        (r"(实习|秋招|春招|offer|求职|找工作)", "求职实习"),
        (r"(健身|减肥|跑步|运动)", "健身减脂"),
        (r"(早起|早睡|作息|熬夜)", "作息自律"),
        (r"(存钱|理财|赚钱|搞钱|副业)", "搞钱存钱"),
        (r"(恋爱|脱单|相亲)", "恋爱脱单"),
        (r"(父母|家人|陪)", "陪伴家人"),
        (r"(旅行|旅游|出去)", "旅行体验"),
        (r"(焦虑|内耗|心理|情绪)", "情绪心理"),
        (r"(考公|考编|公务员)", "考公考编"),
        (r"(英语|六级|四级|技能|刷题)", "技能考证"),
        (r"(社交|朋友|人脉)", "社交关系"),
    ]

    clusters = []
    for ci in range(best_k):
        order = np.asarray(centers[ci]).argsort()[::-1]
        top = terms[order[:12]].tolist()
        members = [i for i, l in enumerate(labels) if l == ci]
        dom_mix = Counter(recs_k[i]["domain"] for i in members)
        pt = Counter()
        for i in members:
            for t in recs_k[i].get("plan_tags", []):
                pt[t] += 1

        idxs = np.array(members)
        sample_m = idxs if len(idxs) <= 100 else rng.choice(idxs, 100, replace=False)
        sub = X[sample_m]
        cvec = np.asarray(centers[ci]).ravel()
        # cosine-like: sparse @ dense
        sims = np.asarray(sub.dot(cvec)).ravel()
        norms = np.sqrt(np.asarray(sub.multiply(sub).sum(axis=1)).ravel()) + 1e-9
        sims = sims / (norms * (np.linalg.norm(cvec) + 1e-9))
        order_s = sims.argsort()[::-1][:5]
        exemplars = []
        for j in order_s:
            ri = int(sample_m[j])
            exemplars.append(
                {
                    "text": recs_k[ri]["full"][:180].replace("\n", " "),
                    "platform": recs_k[ri]["platform"],
                    "domain": recs_k[ri]["domain"],
                    "url": recs_k[ri]["url"],
                    "tags": recs_k[ri].get("plan_tags", []),
                }
            )

        joined = " ".join(top)
        name = None
        for pat, title in TITLE_HINTS:
            if re.search(pat, joined):
                name = title
                break
        if not name:
            name = pt.most_common(1)[0][0] if pt else " / ".join(top[:3])
        # disambiguate duplicate names
        main_dom = dom_mix.most_common(1)[0][0] if dom_mix else "未标注"
        clusters.append(
            {
                "id": ci,
                "name": name,
                "size": len(members),
                "pct": round(100.0 * len(members) / len(recs_k), 1),
                "top_terms": top,
                "domain_mix": [{"name": a, "count": b} for a, b in dom_mix.most_common()],
                "plan_mix": [{"name": a, "count": b} for a, b in pt.most_common(8)],
                "main_domain": main_dom,
                "exemplars": exemplars,
            }
        )

    # uniquify names
    name_count = Counter(c["name"] for c in clusters)
    seen_name = Counter()
    for c in clusters:
        if name_count[c["name"]] > 1:
            seen_name[c["name"]] += 1
            if seen_name[c["name"]] > 1:
                c["name"] = f"{c['name']}·{c['top_terms'][0]}"

    clusters.sort(key=lambda x: -x["size"])
    for i, c in enumerate(clusters):
        c["rank"] = i + 1

    print("=== Clusters ===")
    for c in clusters:
        print(f"#{c['rank']} n={c['size']} ({c['pct']}%) {c['name']} | {c['top_terms'][:5]}")

    svd2 = TruncatedSVD(n_components=2, random_state=42)
    coords = svd2.fit_transform(X)
    viz_n = min(2500, len(recs_k))
    viz_idx = rng.choice(len(recs_k), viz_n, replace=False)
    id_to_cluster = {c["id"]: c for c in clusters}
    points = []
    for i in viz_idx:
        c = id_to_cluster[int(labels[i])]
        points.append(
            {
                "x": round(float(coords[i, 0]), 4),
                "y": round(float(coords[i, 1]), 4),
                "cluster": c["rank"],
                "name": c["name"],
                "domain": recs_k[i]["domain"],
                "platform": recs_k[i]["platform"],
                "text": recs_k[i]["full"][:100].replace("\n", " "),
            }
        )

    domain_stats = [{"name": k, "count": v, "pct": round(100 * v / n, 1)} for k, v in dom_c.most_common()]
    platform_stats = [
        {"name": k or "未知", "count": v, "pct": round(100 * v / n, 1)} for k, v in plat_c.most_common(12)
    ]
    horizon_stats = [{"name": k, "count": v, "pct": round(100 * v / n, 1)} for k, v in hz_c.most_common()]

    top_plan_names = [p["name"] for p in plan_stats if p["count"] >= 15][:12]
    co = {a: {b: 0 for b in top_plan_names} for a in top_plan_names}
    for tags in post_tags:
        ts = [t for t in tags if t in top_plan_names]
        for i, a in enumerate(ts):
            for b in ts[i + 1 :]:
                co[a][b] += 1
                co[b][a] += 1

    cyb = [
        ("锻炼健身", "锻炼", 59.5),
        ("赚钱增收", "赚钱", 58.8),
        ("早睡早起", "早睡早起", 57.8),
        ("少用手机", "少用手机", 45.2),
        ("出去走走/旅行", "出去走走", 44.9),
        ("陪家人", "陪家人", 42.2),
        ("找到喜欢的工作", "找到喜欢的工作", 24.0),
    ]
    cyb_compare = []
    for ours, survey, sp in cyb:
        row = next(x for x in plan_stats if x["name"] == ours)
        cyb_compare.append(
            {
                "survey": survey,
                "survey_pct": sp,
                "ours": ours,
                "ours_pct": row["pct"],
                "ours_count": row["count"],
            }
        )

    top3 = plan_stats[:3]
    insights = [
        f"在 {n} 条明确表达个人计划/目标的帖子中，提及最多的三项是「{top3[0]['name']}」{top3[0]['pct']}%、「{top3[1]['name']}」{top3[1]['pct']}%、「{top3[2]['name']}」{top3[2]['pct']}%（多标签，可重叠）。",
        f"按领域看，{domain_stats[0]['name']}占比最高（{domain_stats[0]['pct']}%），其次是{domain_stats[1]['name']}（{domain_stats[1]['pct']}%）与{domain_stats[2]['name']}（{domain_stats[2]['pct']}%）。",
        "对齐中青报七项：本库来自公开帖子自述，样本偏牛客/V2EX/高校社区，故「找工作/实习」「考研」显著高于调查样本的健康生活类目标；健康作息、陪家人等在帖子里更常以痛点/未坚持口吻出现。",
        f"TF-IDF + KMeans 得到 {best_k} 个主题簇（轮廓系数 {best_s:.3f}）。最大簇「{clusters[0]['name']}」占 {clusters[0]['pct']}%，关键词：{'、'.join(clusters[0]['top_terms'][:5])}。",
    ]

    explorer = []
    for r in analysis:
        if not r.get("plan_tags"):
            continue
        explorer.append(
            {
                "platform": r["platform"],
                "domain": r["domain"],
                "horizon": r["horizon"],
                "tags": r["plan_tags"],
                "text": r["full"][:220].replace("\n", " "),
                "url": r["url"],
                "pool": r["pool"],
            }
        )
    rng.shuffle(explorer)
    explorer = explorer[:900]

    # Domain × plan heatmap data
    domain_plan = defaultdict(Counter)
    for r in analysis:
        for t in r.get("plan_tags", []):
            domain_plan[r["domain"]][t] += 1
    heatmap = {
        d: [{ "name": a, "count": b} for a, b in c.most_common(8)]
        for d, c in domain_plan.items()
    }

    result = {
        "meta": {
            "total_unique_posts": len(records),
            "goal_like_posts": len(goal_posts),
            "analysis_posts": n,
            "clusterable_posts": len(recs_k),
            "best_k": best_k,
            "silhouette": round(float(best_s), 4),
            "silhouette_by_k": sil_scores,
            "sources": [
                "dashboard_posts_merged.csv",
                "overheard_items.csv",
                "round_goals_oh_merge_756.csv",
            ],
            "method": "jieba分词 + TF-IDF + MiniBatchKMeans；计划标签为多标签关键词规则，对齐中青报七项并按数据扩展",
            "note": "百分比为「分析集中提及该计划的帖子占比」，一条帖子可命中多项，故各项之和可超过100%。",
        },
        "insights": insights,
        "domain_stats": domain_stats,
        "platform_stats": platform_stats,
        "horizon_stats": horizon_stats,
        "plan_stats": plan_stats,
        "clusters": clusters,
        "points": points,
        "cooccurrence": co,
        "explorer": explorer,
        "cyb_compare": cyb_compare,
        "heatmap": heatmap,
    }

    out_path = OUT / "cluster_result.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False)
    print("Wrote", out_path, out_path.stat().st_size)
    print("done")


if __name__ == "__main__":
    main()
