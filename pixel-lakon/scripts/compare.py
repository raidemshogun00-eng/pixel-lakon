"""Pixel Lakon V4. Offline registered review of a still and hand-authored PNG cels.
Usage: python compare.py review.json new.html   (Pillow + NumPy)
All outputs are diagnostics. This script writes no production artwork.
"""
import argparse, base64, io, json, math
from bisect import bisect_right
from pathlib import Path
from itertools import accumulate
from PIL import Image, ImageColor, features
import numpy as np

def require(ok,msg):
    if not ok:raise ValueError(msg)

def data_url(img):
    stream=io.BytesIO()
    fmt='webp' if features.check('webp') else 'png'
    if fmt=='webp':img.save(stream,'WEBP',lossless=True,method=2)
    else:img.save(stream,'PNG',compress_level=3)
    return 'data:image/'+fmt+';base64,'+base64.b64encode(stream.getvalue()).decode('ascii')

def load_image(p,matte):
    with Image.open(p) as src:
        require(getattr(src,'n_frames',1)==1,'Export multi-frame input as individual PNGs first.')
        a=src.convert('RGBA')
        return Image.alpha_composite(Image.new('RGBA',a.size,matte),a).convert('RGB')

def frameset(base,c,matte,expected=None):
    pattern=c['frames']
    if isinstance(pattern,list):paths=[base/p for p in pattern]
    else:paths=sorted(base.glob(pattern))
    require(paths and all(p.suffix.lower()=='.png' for p in paths),'Expected ordered PNG frame(s)')
    frames=[]
    for p in paths:
        img=load_image(p,matte)
        if expected is None:expected=img.size
        require(img.size==expected,'Frame size mismatch at '+p.name)
        frames.append(img)
    if 'durationsMs' in c:dur=c['durationsMs']
    else:
        fps=c['fps']
        require(isinstance(fps,(float,int)) and math.isfinite(fps) and fps>0,'fps must be positive')
        dur=[1000/fps]*len(paths)
    require(len(dur)==len(paths) and all(type(d) in (float,int) and math.isfinite(d) and d>0 for d in dur),'Invalid frame durations')
    return frames,[p.name for p in paths],dur

def mosaic(frames,dur):
    w,h=frames[0].size
    require(max(w,h)<=4096,'Use the native pixel grid, up to 4096 on either axis')
    cols=max(1,min(7,4096//w,len(frames)))
    rows=max(1,min(4,4096//h))
    batch=cols*rows
    pages=[]
    for start in range(0,len(frames),batch):
        chunk=frames[start:start+batch]
        atlas=Image.new('RGB',(cols*w,math.ceil(len(chunk)/cols)*h))
        for i,frame in enumerate(chunk):atlas.paste(frame,(w*(i%cols),h*(i//cols)))
        pages.append(data_url(atlas))
    return dict(cols=cols,batch=batch,pages=pages,durations=dur)

def nums(a,n):
    return len(a)==n and all(type(x) in (int,float) and math.isfinite(x) for x in a)

def align(c,ref,size,matte):
    w,h=size
    a,b=c['anchorRef'],c['anchorScene']
    require(nums(a,3) and nums(b,3) and min(a[2],b[2])>0,'Anchor format [x,y,length>0]')
    scale=b[2]/a[2]
    dx=b[0]-a[0]*scale;dy=b[1]-a[1]*scale
    def mapped(x,y):return [x*scale+dx,y*scale+dy]
    marks=[]
    for p in c.get('landmarks',[]):
        u,v=p['ref'],p['scene']
        require(nums(u,2) and nums(v,2) and u!=a[:2] and v!=b[:2],'Use an independent landmark')
        require(0<=u[0]<ref.width and 0<=u[1]<ref.height and 0<=v[0]<w and 0<=v[1]<h,'Landmark outside image')
        pos=mapped(*u)
        marks.append(dict(name=p['name'],ref=u,scene=v,projected=pos,errorPx=round(math.dist(pos,v),3)))
    right,bottom=mapped(*ref.size)
    cover=max(0,min(w,right)-max(0,dx))*max(0,min(h,bottom)-max(0,dy))
    require(cover>0,'Registration has no overlap')
    info=dict(anchorRef=a,anchorScene=b,scale=scale,translate=[dx,dy],
              overlapPct=round(100*cover/(w*h),4),landmarks=marks,
              maxLandmarkErrorPx=max((p['errorPx'] for p in marks),default=None))
    # Pre-register ONLY the viewer copy. Keep extra detail for close-ups.
    z=max(1,min(4,math.ceil(1/scale),4096//max(w,h)))
    inv=(1/(scale*z),0,-dx/scale,0,1/(scale*z),-dy/scale)
    preview=ref.transform((w*z,h*z),Image.Transform.AFFINE,inv,Image.Resampling.NEAREST if z==1 else Image.Resampling.BICUBIC,fillcolor=matte)
    return info,preview,z

def change(a,b):
    return round(float((np.abs(a-b).max(axis=-1)>8).mean())*100,5)

def metrics(images,names,dur,previous=None,old_dur=None,loop=True):
    raw=[]
    if previous:old_ends=list(accumulate(old_dur))
    prev=np.asarray(images[-1],dtype=np.int16) if loop else None
    t=0.
    for i,(img,ms) in enumerate(zip(images,dur)):
        x=np.asarray(img,dtype=np.int16)
        y=x[:,:,0]*0.2126+x[:,:,1]*0.7152+x[:,:,2]*0.0722
        mx=x.max(axis=2);mn=x.min(axis=2)
        p=dict(frame=i,file=names[i],elapsedMs=round(t,4),durationMs=round(ms,4),
               meanY=round(float(y.mean()),2),p95Y=round(float(np.percentile(y,95)),2),
               brightPct=round(float((y>=210).mean())*100,4),
               vividPct=round(float(((mx>=128)&((mx-mn)*2>=mx)).mean())*100,4),
               changedPct=change(x,prev) if prev is not None else None,
               repeat=bool(np.array_equal(x,prev)) if prev is not None else None)
        if previous:
            j=bisect_right(old_ends,t+1e-7)
            p['previousFrame']=j if j<len(previous) else None
            p['revisionPct']=change(x,np.asarray(previous[j],dtype=np.int16)) if j<len(previous) else None
        raw.append(p);prev=x;t+=ms
    return raw

def review(spec,out):
    require(out.suffix.lower()=='.html','Choose a .html output')
    report=out.with_suffix('.json')
    require(not out.exists() and not report.exists(),'Use new HTML and JSON names')
    base=spec.parent
    c=json.loads(spec.read_text(encoding='utf-8-sig'))
    matte=ImageColor.getrgb(c.get('matte','#253643'))
    frames,names,durations=frameset(base,c,matte)
    size=frames[0].size;w,h=size;n=len(frames)
    prev=old_dur=None
    if 'previous' in c:prev,_,old_dur=frameset(base,c['previous'],matte,size)
    ref=load_image(base/c['reference'],matte)
    reg,aligned,z=align(c,ref,size,matte)
    key=c.get('key',0);loop=c.get('loop',True)
    require(type(key)==int and 0<=key<n and type(loop)==bool,'Invalid key or loop')
    rois=c.get('regions',[])
    for r in rois:
        x,y,rw,rh=r['rect']
        require(all(type(v)==int for v in r['rect']) and min(rw,rh)>0 and x>=0 and y>=0 and x+rw<=w and y+rh<=h,'Region outside frame')
        require(type(r.get('frame',key))==int and 0<=r.get('frame',key)<n,'Invalid region key')
    stats=metrics(frames,names,durations,prev,old_dur,loop)
    warnings=[]
    if not reg['landmarks']:warnings.append('Belum ada titik uji independen.')
    if reg['overlapPct']<100:warnings.append('Sebagian bidang tidak tertutup acuan.')
    if prev and sum(old_dur)+1e-6<sum(durations):warnings.append('Durasi versi lama lebih pendek. Perbandingan berhenti saat datanya habis.')
    repeats=[p['frame'] for p in stats if p['repeat']]
    if repeats:warnings.append('Periksa pose berulang atau jeda yang disengaja.')
    changes=[p['changedPct'] for p in stats if p['changedPct'] is not None]
    result=dict(title=c.get('title','Pemeriksaan visual'),version=4,
        size=list(size),referenceSize=list(ref.size),frameCount=n,totalMs=round(sum(durations),4),
        avgFps=round(1000*n/sum(durations),5),key=key,loop=loop,matte=list(matte),
        regions=rois,registration=reg,repeatFrames=repeats,peakChangePct=max(changes,default=None),
        seamChangedPct=stats[0]['changedPct'] if loop else None,
        previousMs=round(sum(old_dur),4) if prev else None,
        thresholds=dict(bright='Y >= 210',vivid='max >= 128 and saturation >= 0.5',
             changed='max(abs(deltaRGB)) > 8',Y='0.2126 R + 0.7152 G + 0.0722 B'),
        warnings=warnings,frames=stats)
    data=dict(report=result,current=mosaic(frames,durations),previous=mosaic(prev,old_dur) if prev else None,
        ref=data_url(aligned),refZoom=z,refLabel=c.get('refLabel','Acuan visual'),memo=c.get('memo',''))
    tpl=(Path(__file__).resolve().parents[1]/'assets'/'compare.html').read_text(encoding='utf-8-sig')
    require(tpl.count('@@DATA@@')==1,'Template is missing its data slot')
    payload=json.dumps(data,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    out.parent.mkdir(parents=True,exist_ok=True)
    with report.open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
    with out.open('x',encoding='utf-8') as f:f.write(tpl.replace('@@DATA@@',payload))
    print(f'{n} frames, {sum(durations):.0f} ms, {len(repeats)} repeats, {len(warnings)} notes')
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('spec',type=Path);p.add_argument('out',type=Path)
    args=p.parse_args();review(args.spec,args.out)
