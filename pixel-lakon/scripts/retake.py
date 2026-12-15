"""Detect excessive endpoint jumps at transitions and try authored replacement keys.
python retake.py SOURCE timeline.json bridges.json NEW_FOLDER
"""
import argparse, copy, json, math, tempfile
from pathlib import Path
from check_contacts import inspect

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def dump(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def require(ok,msg):
    if not ok:raise ValueError(msg)

def evaluate(source,timeline,rules):
    data=read(timeline)
    frames=data['frames']
    design=read(source/'design.json')
    pivot=design['pivot']
    poses=read(source/'poses.json')
    keys={(c['name'],i) for c in design['clips'] for i,_ in enumerate(c['frames'])}
    for i,f in enumerate(frames):
        require(f['n']==i and (f['clip'],f['pose']) in keys,'Unknown pose at '+str(i))
        require(len(f['pivot'])==2 and all(type(x)==int for x in f['pivot']),'Integer stage pivot required')
        require(i==0 or f['ms']>frames[i-1]['ms'],'Expected increasing timestamps')
    def position(i,limb):
        f=frames[i]
        pt=poses[f"{f['clip']}_{f['pose']:02d}"][limb][2]
        return tuple(f['pivot'][j]+f.get('camera',[0,0])[j]+pt[j]-pivot[j] for j in range(2))
    rows=[]
    require(rules['checks'],'Mark at least one transition')
    for r in rules['checks']:
        start,end=r['from'],r['to']
        require(0<=start<end<len(frames),'Transition outside clip')
        require(all(not frames[i].get('cut',False) for i in range(start+1,end+1)),'Separate checks across cuts')
        dt=r['sampleMs']
        require(dt>0 and r['ankleY']>=0 and r['wristDistance']>=0,'Invalid limits')
        result={}
        for group in ('leg','arm'):
            for side in ('near','far'):
                limb=group+'_'+side
                def delta(i):
                    a,b=position(i-1,limb),position(i,limb)
                    raw=abs(a[1]-b[1]) if group=='leg' else math.dist(a,b)
                    elapsed=frames[i]['ms']-frames[i-1]['ms']
                    return (raw*dt/elapsed,i,raw)
                value,index,raw=max(delta(i) for i in range(start+1,end+1))
                limit=r['ankleY' if group=='leg' else 'wristDistance']
                result[limb]=dict(peak=round(value,4),rawPx=round(raw,4),at=index,limit=limit,flagged=value>limit)
        rows.append(dict(name=r['name'],start=start,end=end,sampleMs=dt,limbs=result,
                         flagged=any(v['flagged'] for v in result.values())))
    contacts=inspect(source,timeline,rules.get('contactTolerance',0))
    return dict(checks=rows,contacts=contacts,flagged=sum(r['flagged'] for r in rows)+contacts['flagged'])

def revise(source,timeline,plan,dest):
    rules=read(plan); original=read(timeline)
    before=evaluate(source,timeline,rules)
    trial=copy.deepcopy(original); used=set()
    for spec,test in zip(rules['checks'],before['checks']):
        if not test['flagged']:continue
        for n,clip,pose,dx,dy in spec.get('patch',[]):
            require(spec['from']<n<spec['to'] and n not in used,'Overlapping or unbounded edit')
            require(all(type(t)==int for t in (n,pose,dx,dy)),'Use integer keys')
            f=trial['frames'][n]
            f.update(clip=clip,pose=pose,pivot=[f['pivot'][0]+dx,f['pivot'][1]+dy])
            used.add(n)
    require(not dest.exists(),'Use a fresh directory')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        tmp=Path(tmp)
        dump(tmp/'candidate.json',trial)
        after=evaluate(source,tmp/'candidate.json',rules)
        # A new broken contact, a missing support interval, or a failed window vetoes the patch.
        keep=bool(used) and after['flagged']==0 and after['contacts']['comparedSpans']>0
        for span in before['contacts']['spans']:
            if span['flagged']:continue
            anchors=[n for n in range(span['start'],span['end']+1) if n not in used]
            if not anchors:
                keep=False
                continue
            if not any(q['limb']==span['limb'] and q['start']<=min(anchors) and q['end']>=max(anchors)
                       for q in after['contacts']['spans']):
                keep=False
        final=trial if keep else original
        dump(tmp/'timeline.json',final)
        saved=evaluate(source,tmp/'timeline.json',rules)
        report=dict(status='accepted' if keep else ('unchanged' if not before['flagged'] else 'needs_review'),
            attempted=sorted(used),applied=sorted(used) if keep else [],before=before,candidate=after,final=saved,
            note='Leg delta Y and wrist travel in pixels per sample interval. Flat contact uses joint data. Inspect the painted soles too.')
        dump(tmp/'report.json',report)
        tmp.rename(dest)
    return report

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for arg in ('source','timeline','plan','dest'):ap.add_argument(arg,type=Path)
    a=ap.parse_args()
    rep=revise(a.source,a.timeline,a.plan,a.dest)
    print(rep['status'],len(rep['applied']),'replaced samples,',rep['final']['flagged'],'flagged')
    if rep['status']=='needs_review':raise SystemExit(2)
