"""Builds everything the Android app needs. Run after stats.json changed:
  python3 scripts/app_update.py [--comments TIKTOK_ID FILE] [--analytics FILE] [--map TIKTOK_ID=videos/x.mp4 ...]
--analytics: raw JSON of vidiq_tiktok_my_post_analytics (limit 50): refreshes numbers, shares and new videos in stats.json.
--comments: text output of vidiq_tiktok_comment_list, replaces the comments of that video (names of other people are dropped).
--map: which repo file a posted video is (needed once per new video, gives it a playable preview in the feed).
Then commit app/ and stats.json."""
import json,re,subprocess,sys,os,datetime as D
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A=sys.argv[1:];S=json.load(open('stats.json'));M=json.load(open('app/map.json')) if os.path.exists('app/map.json') else {}
MON='янв фев мар апр мая июн июл авг сен окт ноя дек'.split()
vid=lambda u:re.search(r'/video/(\d+)',u).group(1)
if '--analytics' in A:
    r=json.load(open(A[A.index('--analytics')+1]))
    if isinstance(r,list): r=json.loads(r[0]['text'])
    old={vid(v['url']):v for v in S['videos']};n=[]
    S['previous']={'followers':S['account'].get('followers'),'likes':S['account'].get('likes'),'views':sum(v['views'] for v in S['videos'])}
    for p in sorted(r['posts'],key=lambda p:p['create_time']):
        t=D.datetime.fromtimestamp(p['create_time'],D.timezone.utc);k=t+D.timedelta(hours=2);v=old.get(p['id'],{})
        ti=v.get('title') or re.sub(r'\s*#\S+','',p['title']).strip()[:60] or 'Без описания'
        n.append({'title':ti,'url':'https://www.tiktok.com/@claude.edits2/video/'+p['id'],'posted':f'{k.day} {MON[k.month-1]}','views':p['view_count'],'likes':p['like_count'],'comments':p['comment_count'],'shares':p['share_count'],'dur':p['duration'],'caption':p['title'],'created':t.strftime('%Y-%m-%dT%H:%M:%S')})
    if len(r['posts'])>=len(S['videos'])-3 or not r.get('nextCursor'): S['videos']=n
    S['account']['videos']=len(S['videos']);now=D.datetime.now(D.timezone.utc);S['updated']=now.strftime('%Y-%m-%dT%H:%M:%SZ')
    S['to_delete']=[{k:v[k] for k in('title','url','posted','views','likes')} for v in S['videos'] if (now-D.datetime.fromisoformat(v['created']).replace(tzinfo=D.timezone.utc)).total_seconds()>172800 and (v['likes']<10 or v['views']<200)]
    json.dump(S,open('stats.json','w'),ensure_ascii=False)
    snap={p['id']:[[h['snapshotDate'],h['views'],h['likes']] for h in sorted(p.get('history',[]),key=lambda h:h['snapshotDate'])] for p in r['posts']}
else: snap={}
for a in A:
    if '=' in a and a.split('=')[0].isdigit(): i,f=a.split('=');M[i]=f
json.dump(M,open('app/map.json','w'),indent=0)
COM=json.load(open('app/comments.json')) if os.path.exists('app/comments.json') else {}
for k,a in enumerate(A):
    if a=='--comments':
        L=[]
        for m in re.finditer(r'^- "(.*?)" \((\d+) likes, (\d+) replies, (\d{4}-\d\d-\d\d)(.*?)\)$',open(A[k+2]).read(),re.M|re.S):
            t=re.sub(r'@\S+','',m[1]).strip()
            if t: L.append([t[:300],int(m[2]),int(m[3]),m[4],int('liked by creator' in m[5])])
        if L: COM[A[k+1]]=sorted(L,key=lambda c:(-c[1],-c[2]))[:25]
        json.dump(COM,open('app/comments.json','w'),ensure_ascii=False,indent=0)
def enc(f,o):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vf',"scale='min(720,iw)':-2",'-c:v','libx264','-preset','slow','-crf','27','-maxrate','1500k','-bufsize','3000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','112k','-movflags','+faststart',o],check=True)
def cat(t):
    t=t.lower()
    if re.search('гоша|саня|хуйн',t):return 'skit'
    if re.search("minecraft|майн|боря|create|мод |мода|cataclysm|biohazard|иллагер|mowzie|aether|морской бой",t):return 'mc'
    if re.search('ии vs|вайбкод|ты пишешь|gpt|opus',t):return 'ai'
    return 'film'
media={}
for v in S['videos']:
    i=vid(v['url']);media[i]={'cat':cat(v['title'])};
    if media[i]['cat']=='film' and re.search('#minecraft|#майнкрафт',v.get('caption','')): media[i]['cat']='mc'
    f=M.get(i)
    if f and os.path.exists(f):
        o=f'app/v/{i}.mp4';c=f'app/c/{i}.jpg'
        if not os.path.exists(o): enc(f,o)
        if not os.path.exists(c):
            d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(d*.45),'-i',f,'-vf','thumbnail=40,scale=360:-2','-frames:v','1','-q:v','4',c],check=True)
        media[i].update(v=1,file=f)
# growth history = every past version of stats.json (one point per day, the last one)
H={};VH={}
for h in reversed(subprocess.check_output(['git','log','--format=%h','--','stats.json'],text=True).split()):
    try: s=json.loads(subprocess.check_output(['git','show',h+':stats.json'],stderr=subprocess.DEVNULL))
    except Exception: continue
    d=(s.get('updated') or '')[:10]
    if d and (s.get('account') or {}).get('followers') is not None:
        H[d]=[d,s['account']['followers'],s['account'].get('likes'),sum(v.get('views') or 0 for v in s['videos'])]
        for v in s['videos']:
            m=re.search(r'/video/(\d+)',v.get('url') or '')
            if m and v.get('views') is not None: VH.setdefault(m.group(1),{})[d]=[d,v['views'],v.get('likes')]
d=S['updated'][:10];H[d]=[d,S['account']['followers'],S['account']['likes'],sum(v['views'] for v in S['videos'])]
if os.path.exists('app/app.json'):
    o=json.load(open('app/app.json'))
    for x in o.get('hist',[]):H.setdefault(x[0],x)
    for i,l in o.get('vh',{}).items():
        for x in l:VH.setdefault(i,{}).setdefault(x[0],x)
for i,l in snap.items():
    for x in l:VH.setdefault(i,{})[x[0]]=x
# plan: future lines of "Pre-made queue" in PLAYBOOK.md
Q=[];keep=set();pb=open('PLAYBOOK.md').read();TI=json.load(open('app/titles.json')) if os.path.exists('app/titles.json') else {}
for m in re.finditer(r'^- (\d{4}-\d\d-\d\d) \(\w+\) (\d\d:\d\d) Kyiv: (\w+)',pb,re.M):
    at=f'{m[1]}T{m[2]}:00+02:00'
    if D.datetime.fromisoformat(at)>D.datetime.now(D.timezone.utc):
        f=f'videos/{m[3]}.mp4';c=f'app/c/{m[3]}.jpg'
        if os.path.exists(f) and not os.path.exists(c): subprocess.run(['ffmpeg','-v','error','-y','-ss','6','-i',f,'-vf','scale=360:-2','-frames:v','1','-q:v','4',c])
        ti=TI.get(m[3],m[3]);ti=ti if isinstance(ti,dict) else {'title':ti};q={'at':at,'title':ti['title'],'caption':ti.get('caption',''),'c':m[3] if os.path.exists(c) else None}
        if os.path.exists(f):   # upcoming video: numeric preview id 9+date+time, removed after it is out
            q['v']='9'+re.sub(r'\D','',m[1]+m[2]);keep.add(q['v']);q['file']=f;o=f"app/v/{q['v']}.mp4"
            if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(f): enc(f,o)
            q['dur']=round(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f])))
        Q.append(q)
for x in os.listdir('app/v'):
    if re.match(r'9\d{12}\.mp4$',x) and x[:-4] not in keep: os.remove('app/v/'+x)
json.dump({'com':{i:c for i,c in COM.items() if i in media},'media':media,'hist':[H[k] for k in sorted(H)],'vh':{i:[l[k] for k in sorted(l)][-30:] for i,l in VH.items() if i in media},'queue':sorted(Q,key=lambda q:q['at']),'slot':'15:00'},open('app/app.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(S['videos']),'videos,',sum('v' in m for m in media.values()),'with preview,',len(H),'days of history, queue',len(Q),'| no preview:',[v['title'] for v in S['videos'] if 'v' not in media[vid(v['url'])]])
