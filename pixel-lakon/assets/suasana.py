"""Warung Melati. Colour keys, practical lights, vendor cels and authored weather.
The foreground and background share one integer grid. No bitmap reference inputs.
"""
from PIL import Image, ImageDraw
from functools import lru_cache
import math

MODES=('pagi','senja','malam','hujan')
def rgb(hexstr):return tuple(bytes.fromhex(hexstr))
def ink(s):return rgb(s)+(255,)
def dot(d,x,y,col):d.point((x,y),ink(col))
def rect(d,x,y,u,v,col):d.rectangle((x,y,u,v),ink(col))
def line(d,p,col,width=1):d.line(p,ink(col),width)
def bitmap(d,x,y,rows,c):
    for j,row in enumerate(rows):
        for i,v in enumerate(row):
            if v!='.':dot(d,x+i,y+j,c[v])

# Bu Sari is an independent character. Local origin is (207,106).
# The rim of the mug and the elbow stay in the counter plane.
def sari(i):
    a=Image.new('RGBA',(32,42)); d=ImageDraw.Draw(a)
    palette=dict(b='2b1d33',d='432137',v='60334a',p='86515c',n='914238',
        r='c4673e',s='eb9453',t='ffd084',w='ffefb4',j='e95845',
        h='218077',m='54b193',l='ace2a7',a='a6293b',x='ee753e',q='f6b748')
    # A low bun, swept fringe, amber earring and teal headband.
    dx=[0,0,0,0,1,1,1,1,0,0][i];dy=[0,0,0,1,1,1,0,0,0,0][i]
    x=7+dx;y=5+dy
    d.polygon([(5,39),(7,27),(10,23),(13,21),(19,21),(23,26),(26,39)],ink('692536'))
    d.polygon([(7,36),(8,26),(14,22),(19,23),(22,28),(25,39)],ink('b53040'))
    line(d,[(10,25),(12,34),(12,39)],'ed683d',3)
    d.polygon([(13,39),(12,29),(14,25),(20,25),(24,39)],ink('286566'))
    line(d,[(13,24),(15,29),(20,28),(20,25)],'77c392',2)
    line(d,[(14,32),(15,36),(20,36)],'46917d')
    rect(d,14,18,18,24,'a44b3a');rect(d,15,22,18,24,'ee985f')
    line(d,[(21,26),(24,32),(28,34)],'7e2c3a',4)
    bitmap(d,x-4,y+2,[
      '..bbbbb..','.bdvvvdb.','bvvppvvdb','bvvvdvvdb','bddvdddb.','.bdddbb..','..bbb....'],palette)
    bitmap(d,x,y,[
      '.....bbbbbb.....','...bdvvvvvddb...','..bvvpvpvvvvdb..','.bvvdddddddvvdb.',
      '.bvddhhmmhmhddb.','bdddmmllmhhhmbb.','bdddhbbbbbrrrnb.','bddhbbbbbrssstt.',
      'bbdbbbbrssrrrsr.','bbbbbrrsrssssss.','bbbbrtrssssdbrs.','bbdbrssrrssdbstt',
      '.bbbrnnrrsssssst','..bbqrnrsrrsssn.','...bwrnrsssrssr.','....bnrrssssst..',
      '......nnrrrrr...'],palette)
    if i in (3,4,5):
        line(d,[(x+11,y+10),(x+13,y+10)],'eb9453')
        line(d,[(x+11,y+11),(x+13,y+11)],'532537')
    dot(d,x+8,y+14,'ffbe65')
    # Stirring spoon, two different sleeves, held mug. The wrist makes an ellipse.
    u,v=[(24,30),(23,29),(21,29),(20,30),(20,31),(22,32),(24,32),(25,31),(25,30),(24,29)][i]
    line(d,[(10,27),(10,35),(u-4,v+2)],'612235',6)
    line(d,[(9,26),(9,33),(u-4,v+1)],'c23638',5)
    line(d,[(8,26),(8,31),(10,33),(u-6,v+1)],'f5743e',2)
    line(d,[(u-5,v),(u-4,v+3)],'f8ae59',2)
    line(d,[(22,36),(u,v-3)],'ffdda4')
    rect(d,u-3,v,u,v+2,'b95839');rect(d,u-2,v-1,u+1,v,'ffb968');dot(d,u,v+1,'ec894a')
    rect(d,16,39,30,40,'763438');rect(d,17,38,29,38,'ffd38b')
    rect(d,24,34,27,36,'f2b771');rect(d,24,35,26,35,'96573d')
    rect(d,19,33,24,37,'f6bd74');rect(d,20,33,21,37,'ffebaf')
    line(d,[(19,33),(24,33)],'ffefab');rect(d,20,34,23,34,'9a5331')
    rect(d,22,36,23,36,'dd5b3e')
    return a

def cue_sari(n):
    # Repeated short stirs, a pause while the cat wakes, then resume.
    t=n%84
    return t//3%10 if t<30 else (9 if t<56 else (t-56)//3)

# Palette translations for the sun, cloud edges and bands of the visible sky.
SKY='9279af aa84b1 cb8db2 e697a9 ffac93 ffbd87 ffd08d ffe39c f99992 ffd39a fcb493 ffde99 ffc589 fff2ac ffd997 815065'.split()
RAMPS={
'pagi':'3f9bd1 57afd9 74c9df 92d9df b0e4df c5ecdc d7f4d3 f5f5bf fff6da fffbe5 ffdfa8 fffceb ffeabd fffdda fff1bd 58627a',
'malam':'151638 1d2049 222b5c 31386e 3d477c 56578b 686798 84719c 37396a 6363a0 495187 8474a7 564f8c 686798 686798 46406f',
'hujan':'475974 566f88 65859a 79a2b1 8cb3bc a8c6c7 bdd4c8 d0ded1 647d94 a3bcca 92aab9 c5d3cf 7893a4 bdd4c8 bdd4c8 42576e'}
MOUNTAIN='c68a9c a57592 dc8e91 8b6888 906889 ffb18a fdb78b ce8394 fdac92 ec9792 786184 5d5975 635371 55516b 685568 a07583'.split()
RANGES={'pagi':'93c5c0 73afbb a0cec6 669bb1 608faa e2efd3 c5e6cb 82bbc0 a5d8cb 86bcc4 658d9b 466e86 476580 405172 455c6f 5f8d88',
 'malam':'4e4e84 3b4076 56578a 302f60 33366a 8c89b5 7074aa 474580 69679b 514e8c 292f5c 222648 24264a 1a1c3b 242549 37365f',
 'hujan':'89a0b4 697f9e 8094ae 566e91 5c7395 acbfc9 a3bbc9 748fb1 a4b4c1 7996af 536a8a 3e526f 465772 313d55 3b4d63 465c70'}
def ramp(keys,values):
    vs=values.split();assert len(keys)==len(vs)
    return {ink(k):ink(v) for k,v in zip(keys,vs)}

def lerp(a,b,f):return tuple(max(0,min(255,round(a[i]+(b[i]-a[i])*f))) for i in range(3))+(255,)

@lru_cache(None)
def light(c,mode,subject):
    if not c[3] or mode=='senja':return c
    r,g,b,_=c
    if mode=='pagi':
        target=(r*.97+5,g*1.07+11,b*1.03+16)
        if g>r*.96 and g>b*.85:target=(r+7,g*1.15+7,b*.93+10)
        # Cool daylight replaces amber reflection on wet stones.
    elif mode=='malam':target=(r*.35+5,g*.44+7,b*.65+21)
    else:target=(r*.62+7,g*.80+14,b*.94+21)
    if subject:
        strength={'pagi':.40,'malam':.42,'hujan':.50}[mode]
        return lerp(c,target,strength)
    return lerp(c,target,1)

def costume(im,mode):
    if mode=='senja':return im
    a=im.copy()
    a.putdata([light(c,mode,True) for c in im.get_flattened_data()] if hasattr(im,'get_flattened_data') else [light(c,mode,True) for c in im.getdata()])
    return a

def layer(im,name,mode):
    if mode=='senja':return im.copy()
    lut=ramp(SKY,RAMPS[mode]) if name=='sky' else ramp(MOUNTAIN,RANGES[mode]) if name=='village' else {}
    out=im.copy();p=out.load()
    if name=='sky':
        # Remove the sunset disk on the overcast and moonlit plates.
        if mode!='pagi':
            for y in range(47,68):
                for x in range(65,90):
                    if im.getpixel((x,y)) in {ink('fff2ac'),ink('ffd997'),ink('ffde99')}:
                        p[x,y]=ink('ffbd87' if y<50 else 'ffd08d' if y<59 else 'ffe39c')
    bounds=out.getbbox()
    if not bounds:return out
    l,t,r,b=bounds
    for y in range(t,b):
        for x in range(l,r):
            c=p[x,y]
            if not c[3]:continue
            if c in lut:p[x,y]=lut[c];continue
            col=light(c,mode,False)
            if name=='village' and c in (ink('ffdf84'),ink('ffb657')):
                col=ink('a6d8ce') if mode=='pagi' else c
            if name=='warung':
                if 192<=x<=293 and 109<=y<=148:
                    # Warm pools are stepped, computed once in world space.
                    d=abs(x-240)+abs(y-117)*1.3
                    k=(1 if d<23 else .83 if d<40 else .55 if d<62 else .39)
                    if mode=='pagi':k=.32
                    col=lerp(col,c,k)
                if 170<=x<=322 and 70<=y<=90 and mode=='malam':
                    col=lerp(col,c,.55 if 208<x<277 else .27)
                if 194<=x<=268 and 149<=y<=183 and mode!='pagi':
                    s=abs(x-237)+max(0,y-154)//2
                    k=.70 if s<19 else .44 if s<33 else .19
                    col=lerp(col,c,k)
                if 298<=x<=323 and y<37:col=lerp(col,c,.37)
            if name=='pavement':
                if mode!='pagi' and (abs(x-239)<28 or abs(x-98)<12) and y>=182:
                    col=lerp(col,c,.73 if abs(x-239)<16 else .48)
                if mode=='pagi' and y>195 and c[0]>205:col=ink('f6dfa4' if c[1]>176 else '98bdc6')
            if name in ('blossoms','shop_props'):col=lerp(col,c,.36 if mode!='pagi' else .11)
            p[x,y]=col
    d=ImageDraw.Draw(out)
    if name=='sky' and mode=='malam':
        for x,y in [(62,38),(72,28),(87,41),(118,16),(139,39),(155,13),(165,4),(177,10),(189,29),(214,12),(234,4),(241,15),(261,17),(270,3),(299,14),(324,11),(101,38),(91,28),(112,47)]:
            dot(d,x,y,'ffdda8')
        for x,y in [(104,39),(178,18),(273,12)]:
            line(d,[(x-1,y),(x+1,y)],'a09ed1');line(d,[(x,y-2),(x,y+2)],'9f92ca');dot(d,x,y,'fff1bb')
        d.ellipse((118,22,135,39),ink('fdd796'))
        d.ellipse((120,22,134,36),ink('fff5c5'))
        line(d,[(121,34),(124,34),(124,35),(127,35)],'ffe1a4')
        for x,y,u in [(111,38,126),(115,40,137),(132,26,142)]:line(d,[(x,y),(u,y)],'8d78ad')
    return out

def extras(n,mode):
    a=Image.new('RGBA',(336,224));d=ImageDraw.Draw(a)
    if mode=='malam':
        for x,y,phase in [(91,141,2),(107,144,16),(153,156,24),(308,143,19),(76,139,3),(161,132,31),(38,130,8)]:
            t=(n+phase)%42
            if t>=27:continue
            xx=x+round(5*math.sin(t/5)); yy=y+round(3*math.cos(t/6))
            if 5<t<17:rect(d,xx-1,yy,xx+1,yy,'d68152')
            dot(d,xx,yy,'ffed8c' if 6<t<21 else 'b7955f')
    if mode=='hujan':
        # Two slopes, discrete heads, roof drips and small impact rings.
        for i in range(89):
            t=(n+13*i)%28
            x=(53*i+37*(i//9)-t*2)%352-8
            y=(t*8+17*i)%224
            if (157<=x<=328 and 83<=y<=178) or (112<=y<=192 and abs(x-263)<26):continue
            c='9eb3c3' if i%3 else 'd6e3d9'
            line(d,[(x,y),(x-1,y+3+(i%4))],c)
        for i,x in enumerate((163,182,208,247,287,310,327)):
            t=(n+i*4)%21
            if t<7:line(d,[(x,108),(x,109+t//3)],'abcac8')
            elif t<13:rect(d,x,108+(t-6)**2*2,x,110+(t-6)**2*2,'b1d8d0')
        for i in range(15):
            x=(i*83+10)%332;y=199+i*7%24;t=(n+i*5)%14
            if t>6:continue
            line(d,[(x-t,y),(x-t+1,y)],'94afc9')
            line(d,[(x+t,y),(x+t+1,y)],'bcdfdb')
            if t==2:dot(d,x,y-2,'e2eca5')
    if mode=='pagi':
        for x,y in [(70,34),(149,23),(175,20)]:
            k=n//2%6
            if k<4:line(d,[(x,y),(x+3+k,y)],'ffffdd')
    return a
