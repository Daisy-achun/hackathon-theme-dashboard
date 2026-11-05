"""Explicit semantic review assignments; indexes refer to frozen hm_label_input.json.
No track/sponsor fields are consulted in classification.
Topics use the zero-based order of app/data/topics_legacy15.json at ingestion time.
"""
import json,pathlib
D=pathlib.Path(__file__).parent
rows=json.loads((D/'hm_label_input.json').read_text())
topics=json.loads((D.parent.parent/'app/data/topics_legacy15.json').read_text())
assignments='''
3 12 3 7 3 3 11 14 14 14 8 10 3 3 0 3 0 7 8 0
3 2 0 2 7 14 14 14 2 2 7 7 3 4 3 7 7 14 14 12
3 0 14 3 3 7 3 7 8 2 12 7 3 3 3 5 3 4 3 4
13 3 3 11 4 3 14 1 14 0 7 14 14 4 3 3 7 8 4 3
8 14 7 8 1 3 14 3 8 11 3 2 11 3 12 4 8 3 12 4
0 12 3 3 12 12 0 3 11 3 7 8 0 0 13 1 11 4 11 3
1 2 3 4 7 2 0 1 12 3 14 3 0 2 8 14 3 7 7 7
6 2 2 7 4 3 1 7 14 0 4 3 8 8 7 8 11 8 3 8
4 3 14 7 12 3 7 13 7 3 4 1 7 7 11 8 14 8 3 3
0 14 12 8 12 14 12 3 3 3 12 14 4 7 11 3 3 3 14 4
8 3 8 7 7 7 14 12 2 14 14 2 3 7 4 14 13 7 3 6
7 3 3 4 2 12 8 3 14 8 8 7 12 12 3 7 4 14 5 0
'''
nums=[int(x) for x in assignments.split()]
assert len(nums)==len(rows),(len(nums),len(rows))
out=[]
for i,(p,n) in enumerate(zip(rows,nums)):
 m=json.loads(p['project_metadata'] or '{}')
 evidence={k:m.get(k,'') for k in ['description','what_it_does','inspiration']}
 substantive=any(str(v).strip() for v in evidence.values())
 out.append({'id':p['id'],'title':p['name'],'topic':topics[n],'topic_conf':'high' if substantive else 'low','review_method':'LLM semantic review of project description and functionality; no track or sponsor fallback','evidence':evidence,'limitation':None if substantive else 'No substantive project write-up. Provisional taxonomy placement only; not semantically established.'})
(D/'hm_classification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print('Reviewed',len(out),'missing text',[(x['title'],x['id']) for x in out if x['topic_conf']=='low'])
# Cross-domain choices and sparse evidence explicitly reviewed as ambiguous.
mid={8:'ADHD access support overlaps study coaching; primary audience is neurodivergent learners.',12:'Crisis forecasting is analytical research with a security application.',13:'Accounting automation includes fraud controls; primary workflow is reconciliation.',16:'Music-making interaction overlaps content creation.',20:'News investigation overlaps media work and research.',21:'Friend-group predictions overlap games and social connection.',23:'Interactive apps serve relationship building; social purpose selected.',28:'Relationship memory overlaps knowledge management.',29:'Family game serves intergenerational connection.',38:'Senior care and clinical wellness overlap; older-adult access selected.',48:'Patient community is built specifically for clinical trial representation.',49:'Translation enables connection across language communities.',59:'Lending marketplace overlaps community connection.',61:'Robot learning infrastructure uses dance as its training domain.',64:'Diving audio accessory serves leisure rather than clinical care.',67:'Desk companion also performs study and shopping assistance.',73:'Physical assembly assistant overlaps education and maker tools.',74:'Fundraising work planning fits institutional productivity; charitable outcomes are indirect.',75:'Donor workflow automation fits institutional productivity.',76:'Learning feed overlaps general content discovery.',85:'DNA codec optimization is research infrastructure, despite sustainability motivation.',98:'Food inventory is classified by waste reduction goal.',100:'Combined game and quantitative platform; game is selected primary artifact.',102:'Fundraiser staff productivity rather than direct charity access.',107:'Hackathon analytics overlaps campus context.',113:'Shared music playback overlaps content and social interaction.',114:'AR assembly is industrial design tooling rather than entertainment.',115:'Hospital-room environment targets emotional connection and comfort.',118:'Flood warning overlaps environmental monitoring and personal safety.',122:'Agent transaction reliability is developer infrastructure with safety properties.',124:'Music practice teaching overlaps creative work.',126:'Collaborative drawing is delivered as a game.',128:'Marine wildlife tracking overlaps animals and conservation; conservation selected.',130:'Memory-loss care overlaps family connection.',132:'Virtual pet is entertainment rather than real animal care.',134:'Meal/skin sensing is wellness-oriented with experimental health interpretation.',138:'Vehicle simulation teaches aerodynamics; learning purpose selected.',141:'Campus graph primarily introduces people rather than managing coursework.',143:'Submission authorship tools overlap integrity/security and education.',148:'Memory archive targets dementia support as well as general personal knowledge.',150:'Voice-based drink customization overlaps emotional sensing.',153:'Pathology title only; medical scope apparent but no implementation evidence.',156:'Police live response combines clinical sensing and public safety.',159:'Table-tennis simulator overlaps sport and gaming; skill practice selected.',162:'Haptic navigation can serve accessibility or general navigation.',166:'Slide feedback is oriented to teaching but also general presentation.',168:'AI literacy overlaps sustainability; training is the core experience.',173:'Coding education uses game mechanics.',178:'Finance-specific benchmark evaluates a general agent harness.',188:'News propagation analytics overlaps media and research.',190:'Asbestos mapping overlaps public health and environmental remediation.',194:'Orbital safety tooling overlaps industrial operations and security.',196:'Radio homing robot has no confirmed end-user use case.',197:'Spatial database has multiple potential domains; general tool selected.',198:'Directional hearing overlaps assistive access and general audio hardware.',201:'Fundraising relationship planning is staff productivity.',206:'Public-record access supports civic accountability rather than generic productivity.',210:'Flood-zone power delivery overlaps industrial logistics and disaster relief.',212:'Environmental disclosure used for quantitative finance analytics.',215:'Writing support targets neurodevelopmental communication needs.',216:'Data-center noise reduction is industrial hardware rather than emissions work.',219:'Campus tour is cultural navigation rather than course administration.',224:'Generated videos serve interpersonal connection.',233:'Wardrobe assistant emphasizes reuse and waste reduction.',238:'Art inspiration and art teaching overlap; creation selected.'}
for i,reason in mid.items():
 out[i]['topic_conf']='mid' if out[i]['topic_conf']!='low' else 'low'
 out[i]['decision_rationale']=reason
for i in [2,5,53,105,136,145,153,161,222,239]:
 out[i]['topic_conf']='low'
 out[i]['limitation']='No substantive project write-up. Title-only/provisional taxonomy placement; not a verified semantic label.'
# Empty or opaque titles do not imply a domain: keep a documented provisional slot.
(D/'hm_classification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
extras=json.loads((D/'hm_label_extra_input.json').read_text())
extra_nums=[12,8,2,3,8,7,8,4,8,13,3,14,7,13,14,13,6,5,8,3,6,3,0,7,14,3,7,3,2,7,14,3,3,4,3]
assert len(extras)==len(extra_nums)
for i,(p,n) in enumerate(zip(extras,extra_nums)):
 m=json.loads(p['project_metadata'] or '{}');ev={k:m.get(k,'') for k in ['description','what_it_does','inspiration']};has=any(str(v).strip() for v in ev.values())
 ambiguous=i in {0,2,5,7,13,15,16,17,18,20,22,23,27,33,34}
 out.append({'id':p['id'],'title':p['name'],'topic':topics[n],'topic_conf':'low' if not has else ('mid' if ambiguous else 'high'),'review_method':'LLM semantic review of description and what_it_does; no sponsor/track fallback','evidence':ev,'decision_rationale':'Primary user outcome selected across overlapping domains.' if ambiguous else None,'limitation':None if has else 'No substantive write-up; provisional taxonomy placement only.'})
(D/'hm_classification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print('Total labels',len(out))
last=json.loads((D/'hm_label_last_input.json').read_text())
last_nums=[13,8,14,3,7,3,8,3,7,0,7,5,7,7,8,8,14,13,3,14,11,8,8,2]
assert len(last)==len(last_nums)
for i,(p,n) in enumerate(zip(last,last_nums)):
 m=json.loads(p['project_metadata'] or '{}');ev={k:m.get(k,'') for k in ['description','what_it_does','inspiration']}
 rationale={0:'Vehicle repair assistant targets mechanics; overlaps consumer maintenance.',2:'Memory and safety assistance overlaps general life logging.',7:'Game development and automated QA are developer tooling rather than the game itself.',8:'Interactive game mechanics teach physics.',11:'Camera creates artifacts and also supports shopping; creation selected.',15:'Parkinson gait intervention is clinical support with access benefits.',17:'Onboard satellite image scheduling is industrial infrastructure.',18:'Desk habit coaching overlaps wellness and productivity.',20:'Agent permissions and access monitoring is security rather than generic coding.'}.get(i)
 out.append({'id':p['id'],'title':p['name'],'topic':topics[n],'topic_conf':'mid' if rationale else 'high','review_method':'LLM semantic review of project description and what_it_does; no sponsor/track fallback','evidence':ev,'decision_rationale':rationale,'limitation':None})
assert len(out)==299 and len({p['id'] for p in out})==299
(D/'hm_classification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print('Final labels',len(out))
