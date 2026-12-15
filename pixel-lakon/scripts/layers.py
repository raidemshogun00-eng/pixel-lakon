"""Flatten registered RGBA layers, optionally pack tile frames and a 3x3 seam proof.
Usage: python layers.py scene.json NEW_FOLDER [--tile 16 16]
"""
from pathlib import Path
import argparse,json,math
from PIL import Image
def need(test,message):
    if not test:raise ValueError(message)
def render(cfg,out,tile):
    d=json.loads(cfg.read_text(encoding='utf-8-sig'));root=cfg.resolve().parent
    w,h=d['size']
    need(all(type(n)==int and 0<n<=8192 for n in [w,h]) and w*h<=32000000,'Invalid dimensions')
    need(not out.exists(),'Output must be a new folder')
    layers=d['layers']
    need(isinstance(layers,list) and len(layers)>0,'Supply one or more layers')
    if tile:
        tw,th=tile
        need(tw>0 and th>0 and w%tw==0 and h%th==0,'Each tile must fit exactly')
        need(w*h<=6000000 and (w//tw)*(h//th)<=4096,'Split into smaller tile groups')
    if 'groundY' in d:need(0<=d['groundY']<=h,'Invalid floor')
    frame=Image.new('RGBA',(w,h))
    meta={'size':[w,h],'layers':[]}
    for L in layers:
        name=L['image']
        source=(root/name).resolve()
        need(source.is_relative_to(root),name+': source must be within the project folder')
        with Image.open(source) as q:
            need(q.format=='PNG' and getattr(q,'n_frames',1)==1,name+': static PNG required')
            need(q.size==(w,h),name+': keep a common canvas and pivot')
            art=q.convert('RGBA')
        A=art.getchannel('A')
        need(A.getbbox(),name+': empty layer')
        shades=sum(1 for i,n in enumerate(A.histogram()) if n and i not in (0,255))
        if shades and not L.get('fx',False):
            raise ValueError(name+': semitransparent pixels. Reserve fx=true for intentional lighting or VFX.')
        p=L.get('parallax',1.0)
        need(isinstance(p,(int,float)) and math.isfinite(p) and p>=0,'Invalid parallax')
        frame.alpha_composite(art)
        meta['layers'].append({'image':name,'parallax':p,'bounds':A.getbbox(),'partialAlphaLevels':shades})
    for key in ('groundY','spawn','zones'):
        if key in d:meta[key]=d[key]
    out.mkdir(parents=True)
    frame.save(out/'composite.png')
    if tile:
        proof=Image.new('RGBA',(w*3,h*3));index=[]
        for j,y in enumerate(range(0,h,th)):
            for i,x in enumerate(range(0,w,tw)):
                piece=frame.crop((x,y,x+tw,y+th))
                for u in range(3):
                    for v in range(3):proof.paste(piece,(3*x+u*tw,3*y+v*th))
                index.append({'id':len(index),'column':i,'row':j,'x':x,'y':y,'w':tw,'h':th,
                              'empty':piece.getbbox() is None})
        meta.update({'tile':[tw,th],'tiles':index,'sheet':'composite.png'})
        proof.save(out/'repeat_3x3.png')
    (out/'layout.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(len(layers),'layers,',len(meta.get('tiles',[])),'tiles')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('config',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--tile',type=int,nargs=2,metavar=('WIDTH','HEIGHT'))
    args=p.parse_args();render(args.config,args.out,args.tile)
