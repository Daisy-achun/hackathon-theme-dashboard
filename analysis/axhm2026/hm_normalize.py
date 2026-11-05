import json,pathlib,collections,hashlib,datetime,re
D=pathlib.Path(__file__).parent;root=D.parent.parent
labels={p['id']:p for p in json.loads((D/'hm_classification.json').read_text())}
topics=json.loads((root/'app/data/topics_legacy15.json').read_text())
raw=[];pages=[];sources={}
for page in range(1,15):
 f=D/f'hm_gallery_page_{page:02}.json';x=json.loads(f.read_text())
 assert x['total_projects']==299
 assert len(x['projects'])==(24 if page<=12 else 11 if page==13 else 0)
 pages.append({'page':page,'url':f'https://plume.hackmit.org/api/v3/projects/gallery?hackathon_id=hack-2026&page={page}','file':f.name,'count':len(x['projects']),'total_projects':x['total_projects'],'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
 for p in x['projects']:sources[p['id']]=f.name
 raw+=x['projects']
assert len(raw)==299 and len({p['id'] for p in raw})==299
assert all(p['hackathon_id']=='hack-2026' for p in raw)
assert set(labels)=={p['id'] for p in raw}
result=[];provenance=[];missing=[]
for p in sorted(raw,key=lambda x:x['name'].lower()):
 m=json.loads(p['project_metadata'] or '{}');label=labels[p['id']]
 desc='\n\n'.join(str(m[k]).strip() for k in ['description','what_it_does'] if str(m.get(k,'')).strip())
 if not desc: desc=str(m.get('inspiration','')).strip()
 if not desc:missing.append(p['id'])
 # Full original metadata stays in page caches; descriptions are not length-truncated.
 row={'id':p['id'],'src':'hm26','title':p['name'].strip(),'desc':desc,'topic':label['topic'],'topic_conf':label['topic_conf'],'tracks':p.get('preferences',[]),'cover':f"https://plume.hackmit.org/api/v3/projects/{p['id']}/image" if m.get('project_image_key') else '', 'url':f"https://plume.hackmit.org/project/{p['magic_link']}",'year':2026}
 assert row['topic'] in topics and row['topic_conf'] in ['high','mid','low']
 assert all(k in row for k in ['id','src','title','desc','topic','topic_conf','tracks','cover','url','year'])
 result.append(row)
 provenance.append({'id':p['id'],'hackathon_id':p['hackathon_id'],'source_file':sources[p['id']],'metadata_fields':list(m),'description_fields':['description','what_it_does'],'classification_file':'hm_classification.json','has_image':bool(m.get('project_image_key'))})
path=root/'app/data/works/hm26.json';path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
(D/'hm2026_pages.json').write_text(json.dumps(raw,ensure_ascii=False,indent=2)+'\n')
(D/'hm_provenance.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2)+'\n')
audit={'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'event':'HackMIT 2026','hackathon_id':'hack-2026','coverage':'complete current public gallery API snapshot; not a claim about private, deleted, or all submitted projects','official_total':299,'raw_count':len(raw),'unique_count':len(result),'cross_event_count':0,'duplicate_count':0,'page_counts':[p['count'] for p in pages],'pages':pages,'normalized_file':'app/data/works/hm26.json','normalized_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'topic_counts':dict(collections.Counter(p['topic'] for p in result)),'confidence_counts':dict(collections.Counter(p['topic_conf'] for p in result)),'empty_description_ids':missing,'empty_cover_count':sum(not p['cover'] for p in result),'low_confidence':[{'id':p['id'],'title':p['title'],'topic':p['topic']} for p in result if p['topic_conf']=='low'],'limitations':['Cached third-party ranking site reports 301; current official gallery API returns 299. No unsupported extra records were added.','Topic labels are semantic review judgments based on description/functionality, not official labels. Cross-domain projects use mid confidence.','Empty write-ups retain low-confidence provisional taxonomy placements; exclude these labels from high-confidence topic analysis.','tracks preserves all official preferences, including judging tracks and sponsor challenges.','Cover URLs are derived from official image keys; individual image responses were not fetched.','Current public gallery completeness does not establish historical or private submission completeness.']}
(D/'hm_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:audit[k] for k in ['unique_count','cross_event_count','duplicate_count','page_counts','confidence_counts','empty_description_ids','empty_cover_count','topic_counts']},ensure_ascii=False,indent=2))
