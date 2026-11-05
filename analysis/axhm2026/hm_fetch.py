import concurrent.futures,json,subprocess,pathlib,datetime,uuid,sys
D=pathlib.Path(__file__).parent

def fetch(page):
 url=f'https://plume.hackmit.org/api/v3/projects/gallery?hackathon_id=hack-2026&page={page}'
 p=D/f'hm_gallery_page_{page:02}.json'
 tmp=p.with_suffix('.json.'+uuid.uuid4().hex+'.part')
 r=subprocess.run(['curl','--compressed','-L','--connect-timeout','12','--max-time','120','--retry','1','-sS',url,'-o',str(tmp)],capture_output=True,text=True)
 try:
  x=json.loads(tmp.read_text());assert isinstance(x['projects'],list);assert isinstance(x['total_projects'],int);tmp.replace(p);return {'page':page,'url':url,'count':len(x['projects']),'total':x['total_projects'],'error':None}
 except Exception as e:return {'page':page,'url':url,'error':str(e)+' '+r.stderr}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 results=list(ex.map(fetch,[int(p) for p in sys.argv[1:]] or range(1,15)))
with (D/'hm_fetch_history.jsonl').open('a') as log:
 log.write(json.dumps({'fetched_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pages':results})+'\n')
print(json.dumps(results,indent=2))
