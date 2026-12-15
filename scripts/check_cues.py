# Usage: python3 scripts/check_cues.py <project_dir>  (every at-cue word must occur in its shot's own SRT units)
import json,re,sys
def norm(w):
    w=re.sub('[ً-ٰٟـ]','',w); w=w.translate(str.maketrans('أإآىة','ااايه')); return re.sub('[^ء-ي0-9A-Za-z]','',w)
P=sys.argv[1] if len(sys.argv)>1 else '.'
srt=open(P+'/subs.srt',encoding='utf-8-sig').read().replace('\r','').strip().split('\n\n')
txt={int(b.split('\n')[0])-1:' '.join(b.split('\n')[2:]) for b in srt}
st=json.load(open(P+'/story.json',encoding='utf-8'))
def ats(o,out):
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='at' and isinstance(v,str) and not v.startswith('+'): out.append(v)
            else: ats(v,out)
    elif isinstance(o,list):
        for v in o: ats(v,out)
bad=0
for i,s in enumerate(st['shots']):
    if 's' not in s: continue
    words=[norm(w) for u in range(s['s'][0],s['s'][-1]+1) for w in txt[u].split()]
    out=[]; ats(s,out)
    for a in out:
        na=[norm(x) for x in a.split()]
        ok=all(any(w==x or w.endswith(x) or x.endswith(w) and len(w)>2 or w.startswith(x) or (len(x)>3 and x[1:]==w) or (len(w)>3 and w[1:]==x) or (len(w)>2 and w[2:]==x) for w in words) for x in na)
        if not ok: print('shot',i,s['kind'],s['s'],'cue not in units:',a); bad+=1
print('bad',bad)
