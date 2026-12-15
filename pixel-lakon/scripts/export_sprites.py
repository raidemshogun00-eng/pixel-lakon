
"""Pack indexed or RGBA PNG cels into a fixed-cell atlas. Requires Pillow >= 9.1.
Usage: python export_sprites.py design.json dist [--zoom 4]
Names, pivot and timing are authored inputs, not inferred from file order.
"""
import argparse, hashlib, json, math, re, shutil, tempfile
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw

def check(cond,msg):
    if not cond:
        raise ValueError(msg)

def slug(value):
    check(isinstance(value,str) and re.fullmatch('[a-z][a-z0-9_]{0,49}',value), f'Invalid id {value!r}')
    return value

def pair(value,name):
    check(isinstance(value,list) and len(value)==2 and all(type(v) is int for v in value),name+' needs two integers')
    return tuple(value)

def rgb_palette(values):
    check(isinstance(values,list) and 1<=len(values)<=255,'Use 1..255 opaque colours')
    check(all(re.fullmatch(r'#[0-9a-fA-F]{6}',x) for x in values),'Use #RRGGBB colours')
    rgb=[ImageColor.getrgb(code) for code in values]
    check(len(set(rgb))==len(rgb),'Duplicate palette entry')
    return rgb

def fingerprint(im):
    return hashlib.sha256(im.tobytes()).hexdigest()

def normalised(im):
    # Remove only empty space. Equal results here expose whole-sprite translations.
    return im.crop(im.getbbox())

def gif_frame(im,pal,z):
    lookup={rgb+(255,):i+1 for i,rgb in enumerate(pal)}
    lookup[(0,0,0,0)]=0
    indexed=Image.new('P',im.size)
    indexed.putpalette(bytes([0,0,0]+[s for col in pal for s in col]).ljust(768,b'\0'))
    indexed.putdata([lookup[rgba] for rgba in im.get_flattened_data()] if hasattr(im,'get_flattened_data') else [lookup[rgba] for rgba in im.getdata()])
    return indexed.resize((im.width*z,im.height*z),Image.Resampling.NEAREST)

def make_gif(ims,durations,pal,z,loop,path):
    cels=[gif_frame(im,pal,z) for im in ims]
    opts={'loop':0} if loop else {}
    cels[0].save(path,format='GIF',save_all=True,append_images=cels[1:],duration=durations if len(cels)>1 else durations[0],
                 transparency=0,background=0,disposal=2,optimize=False,**opts)
    with Image.open(path) as movie:
        check(movie.n_frames==len(ims),path.name+' frame count changed. Combine adjacent duplicates as one hold.')
        for i,(ms,src) in enumerate(zip(durations,ims)):
            movie.seek(i)
            check(movie.info['duration']==ms,path.name+' timing changed')
            decoded=movie.convert('RGBA')
            expected=src.resize(movie.size,Image.Resampling.NEAREST)
            check(decoded.tobytes()==expected.tobytes(),f'{path.name} frame {i} does not match source')

def write_json(p,data):
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def save_pack(manifest,dest,z):
    root=manifest.resolve().parent
    d=json.loads(manifest.read_text(encoding='utf-8-sig'))
    ident=slug(d['id'])
    w,h=pair(d['size'],'size')
    px,py=pair(d['pivot'],'pivot')
    check(1<=w<=2048 and 1<=h<=2048 and 0<=px<=w and 0<=py<=h,'Invalid size or pivot')
    colors=rgb_palette(d['palette'])
    allowed=set(colors)
    clips=d['clips']
    check(clips and all(c['frames'] for c in clips),'No frames')
    names=[slug(c['name']) for c in clips]
    check(len(set(names))==len(names),'Clip names must be unique')
    cols=max(len(c['frames']) for c in clips)
    check(w*cols<=16384 and h*len(clips)<=16384 and w*h*cols*len(clips)<=64000000,'Split the sheet into smaller sets')
    sheet=Image.new('RGBA',(w*cols,h*len(clips)))
    meta={'app':'Pixel Lakon','version':'1.0','image':ident+'.png','format':'RGBA8888',
          'size':{'w':sheet.width,'h':sheet.height},'scale':'1','frameTags':[],
          'pivot':{'x':px,'y':py},'origin':'top-left','facing':d.get('facing','right'),
          'cell':{'w':w,'h':h},'palette':d['palette']}
    atlas={'frames':[],'meta':meta}
    qa={'id':ident,'clips':{},'warnings':[],'checks':[]}
    used=set()
    src_hashes=[]
    (dest/'gif').mkdir()
    for row,c in enumerate(clips):
        name=names[row]
        folder=dest/'frames'/name
        folder.mkdir(parents=True)
        start=len(atlas['frames'])
        ims=[];dur=[];unique=set();shapes=set();ground=[]
        loop=c.get('loop',True)
        check(type(loop) is bool,'loop must be true or false')
        speed=c.get('speed',0)
        check(type(speed) in (int,float) and math.isfinite(speed) and speed>=0,'speed must be nonnegative')
        for col,frm in enumerate(c['frames']):
            file=frm['file'];ms=frm['ms']
            check(type(ms) is int and 20<=ms<=655350 and ms%10==0,file+': use integer durations of 20 ms or more, multiple of 10')
            src=(root/file).resolve()
            check(src.is_relative_to(root) and src.suffix.lower()=='.png',file+': use PNG inside the source directory')
            with Image.open(src) as f:
                check(f.format=='PNG' and f.size==(w,h) and getattr(f,'n_frames',1)==1,file+': wrong file type, cell size or animated input')
                im=f.convert('RGBA')
            alpha=im.getchannel('A')
            check(set(alpha.getcolors() or []) and all(v in (0,255) for _,v in alpha.getcolors()),file+': partial alpha')
            box=alpha.getbbox()
            check(box and alpha.getextrema()==(0,255),file+': empty or opaque background')
            if box[0]==0 or box[1]==0 or box[2]==w or box[3]==h:
                qa['warnings'].append(file+': check crop at canvas edge')
            if name in ('idle','walk','run') and box[3]>py:
                raise ValueError(file+': crosses the ground pivot')
            ground.append(py-box[3])
            im.paste((0,0,0,0),mask=alpha.point(lambda a:255-a))
            pixels=im.getcolors(maxcolors=257)
            check(pixels is not None,file+': too many colours')
            actual={rgba[:3] for count,rgba in pixels if rgba[3]}
            check(actual<=allowed,file+': outside palette '+str(actual-allowed))
            used.update(actual)
            sig=fingerprint(im)
            if sig in unique:qa['warnings'].append(file+': repeated cel. Check the hold.')
            unique.add(sig);crop=normalised(im);shapes.add((crop.size,fingerprint(crop)))
            src_hashes.append(sig);dur.append(ms);ims.append(im)
            filename=f'{ident}_{name}_{col:02d}.png'
            im.save(folder/filename)
            x=col*w;y=row*h;sheet.paste(im,(x,y))
            atlas['frames'].append({'filename':filename,'frame':{'x':x,'y':y,'w':w,'h':h},
                'rotated':False,'trimmed':False,'spriteSourceSize':{'x':0,'y':0,'w':w,'h':h},
                'sourceSize':{'w':w,'h':h},'duration':ms})
        check(len(ims)==1 or len(shapes)>1,name+': only translation detected. Redraw the poses.')
        if name in ('idle','walk') and any(ground):
            qa['warnings'].append(name+': unexpected gap under feet. Review contact.')
        if name=='run' and (0 not in ground or max(ground)==0):
            qa['warnings'].append('run: review both contact and suspension')
        if loop and len(ims)>1 and fingerprint(ims[0])==fingerprint(ims[-1]):
            qa['warnings'].append(name+': first pose duplicated at the loop seam')
        meta['frameTags'].append({'name':name,'from':start,'to':len(atlas['frames'])-1,
            'direction':'forward','loop':loop,'speedPxPerSec':speed})
        qa['clips'][name]={'frames':len(ims),'unique':len(unique),'uniqueIgnoringTranslation':len(shapes),
            'totalMs':sum(dur),'groundGapPx':ground,'durationsMs':dur}
        make_gif(ims,dur,colors,z,loop,dest/'gif'/(ident+'_'+name+'.gif'))
    sheet.save(dest/meta['image'])
    write_json(dest/(ident+'.json'),atlas)
    # Re-open both serialized files and compare every atlas region and loose PNG.
    recovered=json.loads((dest/(ident+'.json')).read_text(encoding='utf-8'))
    with Image.open(dest/recovered['meta']['image']) as final_sheet:
        for tag in recovered['meta']['frameTags']:
            for idx in range(tag['from'],tag['to']+1):
                fr=recovered['frames'][idx];rect=fr['frame'];x,y=rect['x'],rect['y']
                im=final_sheet.crop((x,y,x+rect['w'],y+rect['h']))
                with Image.open(dest/'frames'/tag['name']/fr['filename']) as loose:
                    check(fingerprint(im)==fingerprint(loose)==src_hashes[idx],'Atlas mismatch at '+fr['filename'])
    qa.update({'frames':len(src_hashes),'sheetPx':list(sheet.size),'paletteUsed':len(used),
               'paletteSize':len(allowed),'gifZoom':z,
               'checks':['binary_alpha','palette_subset','cell_size','atlas_pixel_roundtrip','gif_rgba_and_timing_roundtrip'],
               'manualReview':'Review anatomy, weight, foot travel, facial identity and loop seam at 1x and in motion.'})
    write_json(dest/'qa.json',qa)
    (dest/'palette.hex').write_text('\n'.join(x[1:].upper() for x in d['palette'])+'\n',encoding='ascii')
    assets=Path(__file__).resolve().parents[1]/'assets'
    for name in ('PixelLakonPlayer.cs','pixel_lakon.gd'):
        if (assets/name).is_file():
            (dest/'engine').mkdir(exist_ok=True)
            shutil.copyfile(assets/name,dest/'engine'/name)
    return qa

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--zoom',type=int,choices=range(1,9),default=4)
    args=p.parse_args()
    target=args.out.resolve()
    check(not target.exists(),'Choose a new output folder. No files overwritten.')
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as stage:
        data=save_pack(args.manifest,Path(stage),args.zoom)
        Path(stage).rename(target)
    print(f"{data['frames']} frames, {data['paletteUsed']} colors, {len(data['warnings'])} warnings")
    for warning in data['warnings']:print(warning)
if __name__=='__main__':main()
