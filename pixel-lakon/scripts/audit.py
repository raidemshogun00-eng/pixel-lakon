"""Check cel hygiene and pixel landmarks against an artist-approved model.
python audit.py SOURCE BOOK.json NEW_DIR [--repair]
"""
import argparse,collections,json,shutil,math
from pathlib import Path
from PIL import Image,ImageColor

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def require(ok,msg):
    if not ok:raise ValueError(msg)

def scan(root,book,staged=None):
    data=read(root/'design.json');side=data.get('facing','right')
    poses=read(root/'poses.json') if (root/'poses.json').is_file() else {}
    palette=set(map(ImageColor.getrgb,book['palette']))
    require(palette,'Empty palette')
    fixes=[];issues=[];count=0;checked=0;strays=0
    size=tuple(book['size']);w,h=size
    minx,miny,maxx,maxy=book.get('contentBox',[0,0,w,h])
    require(0<=minx<maxx<=w and 0<=miny<maxy<=h,'contentBox [l,t,r,b] must fit the cell')
    reqs=book.get('marks',[])
    if (data['size']!=list(size) or data['pivot']!=book['pivot'] or
            set(map(ImageColor.getrgb,data['palette']))!=palette):
        issues.append(dict(issue='model_header'))
    limits=book.get('cleanup',{})
    maxdiff=limits.get('maxRGB',0)
    require(type(maxdiff)==int and 0<=maxdiff<=4,'Use maxRGB in 0..4')
    seen=set()
    for clip in data['clips']:
        for idx,meta in enumerate(clip['frames']):
            name=f"{clip['name']}_{idx:02d}"
            file=(root/meta['file']).resolve()
            require(file.is_relative_to(root) and file.suffix.lower()=='.png','PNG must be inside source')
            rel=file.relative_to(root)
            if file in seen and staged is not None:raise ValueError('Use one source file per cel when repairing')
            seen.add(file)
            with Image.open(file) as src:
                require(src.size==size and src.format=='PNG' and getattr(src,'n_frames',1)==1,'Cell mismatch '+name)
                im=src.convert('RGBA')
            count+=1
            def mark(kind,**args):issues.append(dict(cel=name,issue=kind,**args))
            px=im.load()
            opaque={(x,y) for y in range(h) for x in range(w) if px[x,y][3]}
            if not opaque:mark('empty')
            def replace(x,y,c,reason):
                fixes.append(dict(cel=name,xy=[x,y],reason=reason,old=px[x,y],new=c))
                px[x,y]=c
            # Geometry is measured on the original cel. Never erode neighbouring pixels iteratively.
            marks=set()
            for rule in reqs:
                if rule.get('side',side)!=side or ('clips' in rule and clip['name'] not in rule['clips']):continue
                anchor=rule.get('anchor')
                base=poses.get(name,{}).get(anchor) if anchor else [0,0]
                if base is None:
                    mark('missing_anchor',anchor=anchor);continue
                dx,dy=rule['offset'];x=base[0]+dx*(-1 if rule.get('mirrorX') and side=='left' else 1);y=base[1]+dy
                marks.add((x,y));checked+=1
                if not (0<=x<w and 0<=y<h) or px[x,y][3]!=255 or px[x,y][:3] not in {ImageColor.getrgb(c) for c in rule['colors']}:
                    mark('identity',label=rule['name'],xy=[x,y])
            edge=0;black=0;thick=0
            for x,y in sorted(opaque):
                color=px[x,y];rgb=color[:3];alpha=color[3]
                outside=not (minx<=x<maxx and miny<=y<maxy)
                lonely=not any((xx,yy) in opaque for yy in range(y-1,y+2) for xx in range(x-1,x+2) if (xx,yy)!=(x,y))
                if lonely:
                    strays+=1
                    if [x,y] not in book.get('keepSingle',[]) and (x,y) not in marks:
                        mark('single_pixel',xy=[x,y])
                        if staged and outside and limits.get('eraseSinglesOutside') is True:
                            replace(x,y,(0,0,0,0),'isolated_outside_model');continue
                if outside:mark('outside',xy=[x,y])
                if alpha!=255:mark('partial_alpha',xy=[x,y])
                if rgb not in palette:
                    mark('off_palette',xy=[x,y])
                    if staged and maxdiff>0 and alpha==255 and (x,y) not in marks:
                        choices=[c for c in palette if max(abs(a-b) for a,b in zip(c,rgb))<=maxdiff]
                        if len(choices)==1:replace(x,y,choices[0]+(255,),'unique_near_color')
                if any(t not in opaque for t in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]):
                    edge+=1
                    if max(rgb)<book.get('blackLimit',25):
                        black+=1
                        if any(all((x+i,y+j) in opaque and max(px[x+i,y+j][:3])<book.get('blackLimit',25)
                                   for i,j in [(dx,0),(0,dy),(dx,dy)]) for dx in (-1,1) for dy in (-1,1)):thick+=1
            if edge and thick>=4 and black/edge>book.get('outlineFraction',0.45):
                mark('dark_rim_review',edgeDark=black,edge=edge,thick=thick)
            if clip['name'] in book.get('planted',[]) and im.getbbox() and im.getbbox()[3]!=book['pivot'][1]:
                mark('ground',bottom=im.getbbox()[3])
            if staged:
                path=staged/rel;path.parent.mkdir(parents=True,exist_ok=True)
                im.save(path)
    require(count>0,'No cels')
    if reqs and not checked:issues.append(dict(issue='no_applicable_landmarks'))
    return dict(id=data['id'],side=side,cels=count,landmarkChecks=checked,singlePixels=strays,
        totals=dict(collections.Counter(a['issue'] for a in issues)),issueCount=len(issues),issues=issues,changes=fixes)

def check(root,bookfile,dest,repair=False):
    root=root.resolve();dest=dest.resolve();book=read(bookfile)
    require(not dest.exists() and not dest.is_relative_to(root),'Choose a new output folder outside the input tree')
    dest.mkdir(parents=True)
    staged=None
    if repair:
        staged=dest/'candidate';staged.mkdir()
        for f in ['design.json','poses.json']:
            if (root/f).is_file():shutil.copyfile(root/f,staged/f)
    before=scan(root,book,staged)
    after=scan(staged,book) if repair else before
    status='clean' if not before['issueCount'] else ('repaired' if not after['issueCount'] else 'needs_review')
    result=dict(status=status,before=before,after=after if repair else None)
    write(dest/'audit.json',result)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('source','book','out'):p.add_argument(arg,type=Path)
    p.add_argument('--repair',action='store_true')
    args=p.parse_args();r=check(args.source,args.book,args.out,args.repair)
    print(r['status'],r['before']['totals'],r['before']['landmarkChecks'],'landmarks')
    if r['status']=='needs_review':raise SystemExit(2)
