#!/usr/bin/env python3
"""Materialize explicit per-record semantic decisions, never map old topic to new goal.
Frozen inputs + index decisions are versioned; assert ID/order hashes to prevent drift.
"""
import json, hashlib, re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'analysis/youth_review'
DATA=ROOT/'app/data'
GOALS=['学业和求职','关系和社交','健康和生活','兴趣和体验','个人理财','情绪和心理','其他','不符合']
PAINS=['学习理解、复习或求职成长','人际连接、相识与沟通','日常饮食、运动、睡眠或生活便利','兴趣创作、技能练习或探索体验','个人资金、消费预算或理财认知','情绪安放、心理调节或陪伴','个人行动、信息管理、安全等未被前六类覆盖的需求']
def read(p):return json.loads(p.read_text())
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')

def evidence(text):
    # Selection for display only. Semantic labels are the frozen explicit decisions.
    sentences=re.split(r'[\n。！？]',text)
    hits=[s.strip() for s in sentences if re.search(r'面向|是一款|是一个|帮助|旨在|college|student|campus|university|young|learn|study|friend|sleep|anxiety|budget',s,re.I) and len(s.strip())>12]
    return (hits[0] if hits else text.strip())[:240]

def main():
    audit=[];sources=read(DATA/'sources.json');summary={};manifest={}
    for src in sources:
        name=src['id'];f=BASE/'input'/f'{name}.json';rows=read(f)
        codes=[int(t) for t in (BASE/'decisions'/f'{name}.codes').read_text().split()]
        assert len(codes)==len(rows) and all(0<=x<8 for x in codes)
        manifest[name]={'count':len(rows),'input_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'ids_sha256':hashlib.sha256('\n'.join(r['id'] for r in rows).encode()).hexdigest()}
        originals=read(DATA/'works'/f'{name}.json');assert [r['id'] for r in rows]==[r['id'] for r in originals]
        output=[]
        for i,(r,c,w) in enumerate(zip(rows,codes,originals)):
            text=r['review_text'];ev=evidence(text);goal=GOALS[c]
            explicit_text=re.sub(r'校园新锐季|校园黑客松|college hackathon', '', text, flags=re.I)
            explicit=bool(re.search(r'大学生|大学新生|研究生|留学生|年轻人|职场新人|应届|实习生|校园|college students?|university students?|on campus|new grads|freshm[ae]n',explicit_text,re.I))
            sparse=len(text.strip())<35 or bool(re.fullmatch(r'.{0,70}\.(?:md|docx|pdf)',text.strip(),re.I))
            scope='明确人群/校园线索' if explicit else '功能场景相关（未声明专为年轻人设计）'
            if c==7:
                reason='现有说明过少或只有文档/链接，无法建立目标人群与痛点关联；暂列不符合，补充说明后可复核。' if sparse else '当前介绍不足以支持大学生/年轻人痛点或校园使用场景：主要受众/用途不符，或仅有通用技术、生产/机构用途、纯玩法展示。'
                scope='未纳入 / 待更多证据';conf='mid' if sparse else 'mid'
            else:
                reason=f'产品功能对应{PAINS[c]}；'+('文本有目标人群或校园线索。' if explicit else '按可复用的年轻人实际使用场景纳入，不推断其原定年龄受众。')
                conf='high' if explicit and not sparse else 'low' if sparse else 'mid'
            audit.append({'id':r['id'],'src':name,'review_index':i,'title':r['title'],'goal':goal,'matches_target':c!=7,'basis':scope,'confidence':conf,'reason':reason,'evidence':ev,'evidence_available':bool(text.strip()),'source_url':r.get('url'),'previous_topic':w['topic']})
            new=dict(w);new.update(previous_topic=w['topic'],previous_topic_conf=w['topic_conf'],topic=goal,topic_conf=conf,youth_match=c!=7,youth_basis=scope,youth_reason=reason,youth_evidence=ev)
            if name=='ax26':new['desc']=text.strip()
            output.append(new)
        write(DATA/'works_youth'/f'{name}.json',output)
        summary[name]={'total':len(rows),'matched':sum(c!=7 for c in codes),'not_matched':codes.count(7),'goals':dict(Counter(GOALS[c] for c in codes))}
        src['file']=f'works_youth/{name}.json'
    write(BASE/'review_results.json',audit)
    write(BASE/'input_manifest.json',manifest)
    write(BASE/'summary.json',{'criteria_version':'2026-11-05-v1','scope':'local snapshot, semantic review of 1530 records; no new crawling','classification_method':'Explicit per-record human/LLM semantic judgments; extraction regex only selects display evidence, never assigns goal.','total':len(audit),'matched':sum(x['matches_target'] for x in audit),'not_matched':sum(not x['matches_target'] for x in audit),'goals':dict(Counter(x['goal'] for x in audit)),'sources':summary})
    write(DATA/'sources.json',sources)
    if not (DATA/'topics_legacy15.json').exists():write(DATA/'topics_legacy15.json',read(DATA/'topics.json'))
    write(DATA/'topics.json',GOALS)
    print(json.dumps(read(BASE/'summary.json'),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
