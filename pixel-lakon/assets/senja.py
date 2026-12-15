"""Manual, fixed-camera pixel scene. Only authored cels and geometry are used.
python assets/senja.py NEW_FOLDER [--movie]     Pillow, optional FFmpeg
"""
import argparse, json, math, os, subprocess, sys
from pathlib import Path
from itertools import accumulate
from bisect import bisect_right
from PIL import Image, ImageDraw
import melati as m
import raras

W,H=336,224
COUNT=168
STEP=80
ROOT=Path(__file__).resolve().parent

def cat(k):
    # Local stage x=282..313, y=150..167. Front paws remain against the seat.
    m.start()
    if k==0:
        m.sleepcat()
        return m.im.crop((282,150,314,168))
    lift=[0,1,3,5,5,5,5,3,1][k]
    tail=[0,1,3,6,8,5,7,4,2][k]
    c={'d':'733736','a':'b95b2e','b':'f08b39','w':'ffedc6','c':'ffbe6c',
       'n':'402838','p':'fc8970','l':'ffe2a1'}
    # Back, legs and arcing tail.
    m.sprite(286,157,c,[
        '...........ddddddd....',
        '........dddbbcabcbadd.',
        '.......dbbbcabbbacabd.',
        '......dbacbbacccbcabb.',
        '......baaccccccwcacabd',
        '......ccbccwwwwwwcabbd',
        '.....cwwcwwwwwwwwwbcd.',
        '....cwwwwwwwwwbaabadd.',
        '..wwcwwwwwwwwccbabadd.',
        '.wwwwwwccwwwdaaabbdd..',
        'dddddddddddddddddddd..'])
    m.pol('ffb259',(288,165),(291,159-lift),(296,158-lift//2),(300,159),(296,165))
    m.line('fff0c8',(291,165),(292,160-lift//2),(292,165),(294,165))
    m.rect('fff0c8',286,165,293,166)
    m.pt('c76b3b',290,166)
    m.line('9c4329',(301,166),(307,166),(309,165),(310,164),(310,164-tail//2),(309,164-tail))
    m.line('f18536',(301,165),(307,165),(309,164),(309,164-tail//2),(308,164-tail))
    m.line('ffbe6c',(304,164),(307,164),(308,163),(308,164-tail))
    m.rect('c96630',305,164,305,165)
    m.rect('ffedc6',308,163-tail,309,164-tail)
    m.rect('af4e2c',308,165-tail,309,165-tail)
    # Different ear angles, blink and muzzle.
    x=285-int(lift>=3); y=157-lift
    face=['.d.....d.','.bd...db.','.bcdcacb.','dbbccbcbd','dcllcllcd',
          'dwnwwwnwd' if k in (2,3,4,6,7) else 'dnnwwnnwd',
          '.wwpwwwwa','.wwwwwwa.','..awwwa..']
    if k in (2,4,5,7):face[0]='.......d.';face[1]='dd....db.'
    if k in (1,8):face[0]='.........'
    m.sprite(x,y,c,face)
    if k in (2,3,4,6,7):
        m.pt('402838',x+2,y+4);m.pt('402838',x+6,y+4)
    if k==4 or k==6:
        m.line('ffdfad',(x-2,y+6),(x+1,y+6))
    return m.im.crop((282,150,314,168))

def flag(i):
    # Draw the red and white cloth on a fixed pole, with a travelling fold.
    a=Image.new('RGBA',(24,28)); d=ImageDraw.Draw(a)
    arch=[0,0,0,0,1,1,1,2,2,3,4,5,5,6,6,6,7,7,7,7]
    crest=[0,1,1,2,2,2,1,1,0,-1,-1,-2,-2,-2,-1,-1]
    for u in range(20):
        x=23-u
        p=(u-i*2)%16
        top=5+arch[u]+round(crest[p]*u/18)
        red,white=[('#b72f34','#d8a581'),('#d83d33','#ffe0b2'),('#f04d34','#fff1d1')][0 if p<4 else 1 if p<10 else 2]
        skew=int(u>12)
        d.line((x,top,x+skew,top+7),red)
        d.line((x+skew,top+7,x+skew,top+14),white)
    return a

def ambience(n):
    # All animation phases divide the loop. No frame-wise random noise.
    a=Image.new('RGBA',(W,H));d=ImageDraw.Draw(a)
    for x,y,w,offset in [(46,207,5,6),(53,214,4,14),(98,211,9,0),(102,219,7,10),
        (206,215,4,0),(234,207,7,8),(243,212,10,16),(248,217,5,21),(263,211,4,20),(306,214,5,9)]:
        u=(n+offset)%24
        shift=[-2,-1,1,2,1,0,-1,-2][u//3]; w=max(0,w-abs(12-u))
        if w:
            d.line((x-w+shift,y,x+shift,y),'#ffbf67')
            d.line((x+shift,y,x+shift+w//2,y),'#ffe699')
            d.line((x+2-shift,y+2,x+w+3-shift,y+2),'#e38251')
    for x,y,p in [(18,215,21),(268,218,46),(100,210,1),(214,211,67)]:
        t=(n+p)%84
        if t<10:
            w=1+t
            d.line((x-w,y,x-w+2,y),'#bd8890')
            d.line((x+w-2,y,x+w,y),'#bd8890')
            if 1<t<7:d.line((x-2,y+1,x+1,y+1),'#ffba86')
    # Swallows disappear behind the distant roof and re-enter under the bough.
    for off,y in [(0,47),(11,42),(19,46)]:
        u=(n+off)%168
        if u<112:
            x=66+u
            yy=y-round(15*math.sin(math.pi*u/147))
            if 78<x<168:
                l=[-2,-1,0,1,0,-1,-2,-2][u//2%8]
                d.line((x-3,yy+l,x-1,yy,x,yy+1,x+1,yy,x+3,yy+l),'#674050')
    for x,y,p,ts in [(26,39,6,168),(69,18,33,168),(98,16,122,168),
                     (8,115,36,84),(23,120,63,84),(48,8,91,168),(121,12,80,168)]:
        u=(n+p)%ts
        if u>ts-12:continue
        frac=u/(ts-12)
        xx=x+round(51*frac+8*math.sin(u/9)+3*math.sin(u/4.8))
        yy=y+round((189-y)*frac+1.4*math.sin(u/5))
        t=u//3%6
        pink=['#fe7293','#ffb2a4','#ee527d','#cd305f','#ff8b93','#fb547a'][t]
        d.point((xx,yy),pink)
        if t!=3:d.point((xx+1,yy+[-1,0,1,0,0,-1][t]),'#ff9c90')
        if t in (1,2,5):d.point((xx,yy+1),'#bc3156')
    # A moth visits the hanging light. Short drawn wing and rest phases.
    t=(n+91)%168
    if 4<=t<=112:
        x=239+round(13*math.sin(t/8)*math.sin(t/38))
        y=114+round(6*math.cos(t/6)+3*math.sin(t/14))
        d.point((x,y),'#a85829')
        d.point((x+1,y),'#ffedb7')
        if t%3:d.point((x-1,y-1),'#ffe285')
    return a

def sheet(out,name,frames,cols):
    w,h=frames[0].size
    a=Image.new('RGBA',(w*cols,h*math.ceil(len(frames)/cols)))
    for i,frame in enumerate(frames):a.paste(frame,(i%cols*w,i//cols*h))
    a.save(out/(name+'.png'))
    return dict(file=name+'.png',cell=[w,h],columns=cols,frames=len(frames))

sys.path.insert(0,str(ROOT.parent/'scripts'))
from retake import revise,dump,read

def baseline(n):
    # Initial cut, no transition keys. Preserve its timing and camera for review.
    if 45<=n<80:
        elapsed=max(0,min(n-46,31))*STEP
        return 265,'wave',bisect_right(list(accumulate(raras.DUR['wave'])),elapsed)
    j=n if n<45 else n-36
    x=134+j*3
    return x if x<365 else x-396,'walk',j%12

def plan(source,work):
    work.mkdir(parents=True)
    raw=[]
    for n in range(COUNT):
        x,clip,i=baseline(n)
        raw.append(dict(n=n,ms=n*STEP,pivot=[x,191],clip=clip,pose=i))
    cfg=dict(sampleMs=80,ankleY=3,wristDistance=6)
    windows=[dict(cfg,**{'name':'brake','from':42,'to':46,
        'patch':[[43,'brake',0,0,0],[44,'brake',1,-1,0],[45,'brake',2,0,0]]}),
        dict(cfg,**{'name':'depart','from':77,'to':81,
        'patch':[[78,'depart',0,0,0],[79,'depart',1,0,0],[80,'depart',2,0,0]]})]
    dump(work/'rough.json',dict(stepMs=STEP,loopMs=COUNT*STEP,frames=raw))
    dump(work/'bridges.json',dict(checks=windows,contactTolerance=0))
    report=revise(source,work/'rough.json',work/'bridges.json',work/'retake')
    print('Transitions:',report['status'],report['applied'])
    if report['final']['flagged']:raise ValueError('Review retake/report.json before rendering')
    return read(work/'retake/timeline.json')['frames']


import suasana as mood
from audit import check as audit
from export_sprites import save_pack
from engine_check import verify

def look(n):
    # Two stationary holds at the contact and departure; only the light keys change.
    for a,b,at,length in [('pagi','senja',15,20),('senja','malam',86,16),
                          ('malam','hujan',119,12),('hujan','pagi',149,16)]:
        if n<at:return a,a,0
        if n<at+length:return a,b,round((n-at+1)/length*12)/12
    return 'pagi','pagi',0

def weather_plates(game):
    info=read(game/'melati/scene.json')
    layers=[(obj['image'],Image.open(game/'melati'/obj['image']).convert('RGBA')) for obj in info['layers']]
    stages={}
    for mode in mood.MODES:
        target=game/'suasana'/mode
        target.mkdir(parents=True)
        canvas=Image.new('RGBA',(W,H))
        for name,layer in layers:
            painted=mood.layer(layer,Path(name).stem,mode)
            canvas.alpha_composite(painted)
            painted.save(target/name)
        canvas.save(target/'melati.png')
        dump(target/'scene.json',info)
        stages[mode]=canvas
    return stages

def shade(d,x,y,pad):
    d.polygon([(x-pad-5,y),(x-pad,y-1),(x+pad-1,y-1),(x+pad+3,y),(x+pad-4,y+1),(x-pad+1,y+1)],'#553445')
    d.line((x-pad+2,y,x+pad-3,y),'#422938')

def build(dest,video=False):
    dest.mkdir(parents=True,exist_ok=False)
    game=dest/'game';fx=game/'panggung'
    fx.mkdir(parents=True); (dest/'frames').mkdir()
    m.make(game/'melati',mobile=True)
    for left in (False,True):
        src=dest/('gambar_kiri' if left else 'gambar')
        name='raras_kiri' if left else 'raras'
        raras.build(src,left)
        result=audit(src,ROOT/'raras.json',dest/'qa'/name)
        if result['status']!='clean':raise ValueError('Inspect qa/'+name)
        target=game/name;target.mkdir()
        qa=save_pack(src/'design.json',target,4)
        if qa['warnings']:raise ValueError(str(qa['warnings']))
        _,status=verify(target/(name+'.json'))
        dump(dest/'qa'/name/'atlas-test.json',status)
    schedule=plan(dest/'gambar',dest/'qa'/'transisi')
    stages=weather_plates(game)
    print('Built',len(stages),'lighting keys')
    body={(clip,i):Image.open(dest/'gambar'/clip/f'raras_{clip}_{i:02}.png').convert('RGBA')
          for clip in ('wave','walk','brake','depart') for i in range(len(raras.DUR[clip]))}
    cats=[cat(i) for i in range(9)]; flags=[flag(i) for i in range(8)]; vendor=[mood.sari(i) for i in range(10)]
    tracks={'cat':sheet(fx,'kucing',cats,3),'flag':sheet(fx,'bendera',flags,4),'vendor':sheet(fx,'bu_sari',vendor,5)}
    for name,pos in [('cat',[282,150]),('flag',[296,0]),('vendor',[207,106])]:tracks[name]['position']=pos
    for mode in mood.MODES:
        for name in ('raras','raras_kiri'):
            atlas=Image.open(game/name/(name+'.png')).convert('RGBA')
            mood.costume(atlas,mode).save(game/'suasana'/mode/(name+'.png'))
    sprites={(mode,k):mood.costume(a,mode) for mode in mood.MODES for k,a in body.items()}
    effects={k:[] for k in ('udara','pagi','malam','hujan')}
    pages={k:[] for k in effects}
    if video:
        exe=os.environ.get('FFMPEG','ffmpeg')
        enc=subprocess.Popen([exe,'-hide_banner','-loglevel','error','-nostdin','-n','-f','rawvideo',
            '-pix_fmt','rgb24','-s','336x224','-framerate','25/2','-i','pipe:0','-vf',
            'scale=1344:896:flags=neighbor,fps=25,format=yuv420p','-c:v','libx264','-threads','3',
            '-crf','13','-movflags','+faststart',str(dest/'Satu_Hari.mp4')],stdin=subprocess.PIPE)
    for n,frame in enumerate(schedule):
        x,y=frame['pivot'];clip=frame['clip'];i=frame['pose']
        c=next(v for t,v in [(49,0),(51,1),(53,2),(56,3),(60,4),(62,5),(66,6),(70,3),(73,4),(75,7),(77,8),(168,0)] if n<t)
        f=n//3%8;v=mood.cue_sari(n)
        pad=8 if clip!='walk' else [11,10,8,7,8,10][i%6]
        mode1,mode2,ratio=look(n)
        frame.update(cat=c,flag=f,vendor=v,shadow=pad,light=[mode1,mode2,ratio])
        air=ambience(n)
        extra={key:mood.extras(n,key) for key in ('pagi','malam','hujan')}
        for k in effects:effects[k].append(air if k=='udara' else extra[k])
        if (n+1)%21==0:
            for k,batch in effects.items():
                pages[k].append(sheet(fx,k+'_'+str(n//21),batch,6))
                batch.clear()
        def render(mode):
            a=stages[mode].copy()
            a.alpha_composite(flags[f],(296,0));a.alpha_composite(cats[c],(282,150))
            a.alpha_composite(vendor[v],(207,106))
            shade(ImageDraw.Draw(a),x,y,pad)
            a.alpha_composite(sprites[mode,(clip,i)],(x-40,y-74))
            a.alpha_composite(air)
            if mode in extra:a.alpha_composite(extra[mode])
            return a
        fixed=render('senja')
        fixed.convert('RGB').save(dest/'frames'/f'{n:04}.png')
        if n in (0,58):
            for key in stages:
                render(key).convert('RGB').save(game/'suasana'/key/f'preview_{n:02}.png')
        if video:
            shot=render(mode1) if mode1!='senja' else fixed
            if ratio:shot=Image.blend(shot,render(mode2),ratio)
            enc.stdin.write(shot.convert('RGB').tobytes())
    meta=dict(size=[W,H],stepMs=STEP,loopMs=COUNT*STEP,tracks=tracks,effects=pages,frames=schedule)
    dump(fx/'adegan.json',meta)
    if video:
        enc.stdin.close()
        if enc.wait()!=0:raise RuntimeError('Movie encoding failed')
    print('Finished',len(schedule),'frames')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dest',type=Path); ap.add_argument('--movie',action='store_true')
    args=ap.parse_args(); build(args.dest,args.movie)
