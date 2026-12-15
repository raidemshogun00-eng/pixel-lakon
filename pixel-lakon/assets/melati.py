
"""Warung Melati. Original pixel scene, authored in native 336x224 cells.
No source bitmap, reference wash, texture sampling or scaling is used for the art.
Python 3.10+, Pillow. Usage: python melati.py NEW_FOLDER
"""
import json,random,math,sys
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw
W,H=336,224
GROUND=191
MOBILE=False
@lru_cache(maxsize=None)
def rgb(hexcode):return tuple(bytes.fromhex(hexcode))+(255,)
def start():
    global im,d
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
def rect(c,x,y,r,b):d.rectangle([min(x,r),min(y,b),max(x,r),max(y,b)],fill=rgb(c))
def pt(c,x,y): d.point((x,y),rgb(c))
def line(c,*pairs):d.line(pairs,rgb(c))
def pol(c,*pairs):d.polygon(pairs,rgb(c))
def dot(c,x,y,rx,ry):d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=rgb(c))
def sprite(x,y,pal,rows):
    for r,row in enumerate(rows):
        for i,ch in enumerate(row):
            if ch!='.':pt(pal[ch],x+i,y+r)
def taper(c,xy):
    for a,b in zip(xy,xy[1:]):
        x,y=a;xx,yy=b
        if xx==x:continue
        for t in range(x,xx+1):
            stop=round(y+(yy-y)*(t-x)/(xx-x))
            rect(c,t,stop,t,120)
# Reusable colour ramps. Distant materials borrow the hue of the sky.
MID='674965'; DEEP='263046'; DUSK='43364f'; BLACK='222538'; GOLD='ffc45b'
PINK='fd8170'; BLOOM='ffbe84'; CREAM='ffeca6'; WOOD='94504a'
def sky():
    rect('5a4850',0,0,W,H)
    for h,c in [(0,'9279af'),(5,'aa84b1'),(13,'cb8db2'),(23,'e697a9'),(30,'ffac93'),(39,'ffbd87'),(50,'ffd08d'),(59,'ffe39c')]:rect(c,0,h,W,124)
    # Cloud banks, stepped light on their lower edges.
    def cloud(x,y,s):
        coords=[(x+i,y+j) for i,j in s]
        pol('f99992',*coords);line('ffd39a',*[(a,b+1) for a,b in coords])
        line('fcb493',*coords[:len(s)//2])
    cloud(63,39,[(0,0),(12,-2),(20,-2),(24,-4),(31,-4),(37,-7),(40,-7),(42,-10),(50,-10),(54,-14),(62,-14),(67,-18),(73,-18),(77,-16),(84,-16),(86,-12),(93,-12),(94,-9),(105,-9),(111,-6),(130,-6),(117,-4),(93,-4),(88,-2),(55,-2),(48,0)])
    cloud(134,21,[(0,1),(16,-3),(21,-3),(25,-5),(29,-6),(35,-10),(46,-10),(49,-13),(63,-13),(68,-16),(77,-16),(79,-19),(88,-19),(80,-13),(66,-10),(62,-6),(39,-5),(34,-2),(24,-2),(17,0)])
    cloud(184,24,[(0,5),(21,0),(31,-6),(52,-6),(54,-10),(65,-10),(70,-14),(80,-13),(93,-17),(105,-18),(109,-25),(124,-25),(133,-21),(148,-22),(166,-20),(162,-7),(134,-8),(117,-4),(92,-3),(85,0),(52,0),(31,2)])
    for x,y,k in [(84,46,28),(130,43,10),(141,41,21),(130,20,9),(150,8,9),(224,21,22),(284,18,11),(98,28,13),(178,31,33),(131,54,24),(66,52,16)]:
        line('ffde99',(x,y),(x+k,y));rect('ffc589',x+5,y-1,x+k+4,y-1)
    dot('fff2ac',77,57,10,10)
    rect('ffd997',58,56,77,56);rect('ffde99',68,61,87,61)
    # Paired swallows
    for x,y in [(102,18),(112,15),(173,38),(178,35)]:
        line('815065',(x-2,y-1),(x,y),(x+2,y-2))
def distance():
    taper('c68a9c',[(0,56),(15,60),(30,64),(55,63),(92,78),(128,69),(147,72),(165,64),(180,62),(188,68)])
    taper('a57592',[(0,82),(51,78),(77,70),(85,67),(94,63),(107,54),(110,54),(121,59),(126,64),(132,64),(140,68),(146,68),(154,74),(167,82),(189,84)])
    # Folded planes of Merapi-like cone
    pol('dc8e91',(49,79),(84,67),(91,65),(105,55),(108,54),(99,64),(84,70),(96,68),(102,65),(89,74),(63,78))
    pol('8b6888',(112,56),(123,62),(134,70),(146,73),(136,73),(124,69),(121,68))
    pol('906889',(110,57),(121,73),(114,69),(110,67))
    line('ffb18a',(83,68),(93,63),(106,54),(111,54))
    line('fdb78b',(71,72),(89,66),(103,57))
    line('ce8394',(105,62),(98,69),(94,70))
    for x,y,k in [(55,75,34),(59,74,8),(92,77,19),(118,72,28),(112,73,12),(77,76,6)]:
        rect('fdac92',x,y,x+k,y);rect('ec9792',x+4,y-1,x+k-3,y-1)
    taper('786184',[(0,75),(12,73),(33,81),(55,79),(80,84),(103,78),(113,81),(139,73),(149,73),(162,67),(181,82)])
    for x in range(-6,180,6):
        y=rand(82,89)
        dot('5d5975',x,y,rand(4,10),rand(3,6))
        dot('786184',x,y-4,rand(3,6),2)
        rect('635371',x,y+3,x+8,114)
    def palm(x,y,k):
        col='55516b'
        line(col,(x-2,102),(x+1,y+10),(x,y))
        line('685568',(x-3,103),(x,y+12),(x-1,y+2))
        for s in [-1,1]:
            for dx,dy in [(13,-4),(14,2),(9,6),(6,-8)]:
                dx=round(dx*k);dy=round(dy*k)
                for i in range(dx):
                    Y=y+round(dy*i/dx-3.5*math.sin(math.pi*i/dx))
                    rect(col,x+i*s,Y,x+i*s,Y+(2 if i%3==0 else 1))
                pt(col,x+dx*s,y+dy+1)
        pt('a07583',x-4,y-5)
    palm(41,66,.94);palm(80,83,.72);palm(134,78,.8)
    # Neighbouring rooftops
    def house(x,y,w,h,paint):
        rect(paint,x+2,y+10,x+w-3,134)
        rect('67516a',x+3,y+12,x+w-5,y+16)
        for xx in range(x+5,x+w-10,9):
            rect('513f54',xx,y+14,xx+7,y+24)
            rect('ffb657',xx+1,y+15,xx+6,y+21);rect('ffdf84',xx+1,y+17,xx+5,y+21)
            line('765258',(xx+3,y+14),(xx+3,y+22))
        pol('64445b',(x-1,y+12),(x+h,y),(x+w-h,y),(x+w+1,y+12))
        for i in range(4):
            z=x+h-round(i*h/4);r=x+w-h+round(i*h/4)
            rect('b45853',z,y+i*3,r,y+i*3+1)
            for xx in range(z,r-1,4):
                line('d57659',(xx,y+i*3),(xx-1,y+i*3+1))
                pt('ed975f',xx-1,y+i*3+1)
        rect('693b52',x+h-1,y-1,x+w-h+1,y);rect('ef8052',x+h,y-2,x+w-h,y-2)
        line('f58e60',(x-1,y+10),(x+h-1,y))
    house(-4,84,54,10,'cb8e74');house(62,95,42,10,'a16c65');house(113,88,58,14,'a56a57');house(73,110,49,9,'c68161')
    # Gate opening and path
    rect('6c4c60',80,127,115,195)
    for y in range(142,187,3):
        k=rand(-4,3);rect('ae6a63',95+k,y,103+k,y);rect('ffc86d',97+k,y,99+k,y)
    for x,y in [(9,118),(43,114),(57,108),(70,119),(80,116),(133,117),(148,116),(121,123),(16,94)]:clump(x,y,10,1)
    # Banana leaves in the gap
    for dx,dy in [(-15,-21),(-18,-12),(-10,-28),(9,-21),(19,-16),(23,-8)]:
        X=115;Y=126;cx=X+dx;cy=Y+dy
        pol('334f51',(X,Y),(cx-2,cy+1),(cx+1,cy-2),(cx+3,cy+6))
        line('8b983f',(X,Y),(cx+1,cy));line('dbb84d',(cx+1,cy),(cx+3,cy+5))
def clump(x,y,k,pal=0):
    ramps=[['173846','24504b','3a6d48','72a03e','acb942'],['314856','426053','597347','929642','dbc454'],['162e3a','1d4642','315f40','5c7f36','a79f3c']]
    a,b,c,h,j=ramps[pal]
    for i in range(k+1):
        X=x+rand(-k,k);Y=y+rand(-k//2,k//2)
        dot(a,X,Y,rand(3,6),rand(3,5))
        dot(b,X-1,Y-2,rand(2,5),rand(1,3))
        pol(c,(X-4,Y-2),(X-1,Y-5),(X+1,Y-4),(X+2,Y-2),(X,Y-3),(X-3,Y-1))
        line(h,(X-3,Y-3),(X-1,Y-5),(X,Y-5))
        if i%3==0:pt(j,X-1,Y-5);line(h,(X+1,Y-1),(X+3,Y-3))
        if i%4==0:pt(c,X+4,Y+1);pt(h,X+2,Y)
def flowers(x,y,k):
    for i in range(k):
        X=x+rand(-k,k);Y=y+rand(-k//2,k//2)
        dot('9c315b',X,Y,3,2)
        rect('c82f61',X-2,Y-1,X+1,Y+2)
        rect('ed3c66',X-3,Y-1,X+1,Y)
        line('ff6490',(X-2,Y-2),(X-1,Y-2),(X,Y),(X+2,Y-2))
        pt('ffacc1',X-2,Y-2);pt('ffcc68',X,Y)


def lane():
    # Wall, capstones, freshly painted narrow gate
    for x,r in [(0,83),(112,166)]:
        rect('817164',x,124,r,186);rect('beb889',x,125,r,182);rect('cfbf8f',x,128,r,162)
        rect('adab80',x,126,r,128);rect('f6d299',x,123,r,124)
        rect('999676',x,181,r,184)
        for i in range(56):
            xx=rand(x,r);y=rand(176,184);b=rand(1,4)
            rect('a39f7b',xx,y,xx+b,y+1)
            if i%3:pt('988375',xx,y-1)
        for i in range(23):
            xx=rand(x,r);y=rand(130,177)
            rect('b5ac81',xx,y,xx+rand(0,2),y)
        for xx in range(x+9,r,19):
            line('c1b284',(xx,129),(xx,161))
    for x in [75,111]:
        rect('786e67',x,118,x+8,185);rect('d6bd8d',x+1,120,x+7,182);rect('f4d198',x,121,x+1,181)
        rect('a79574',x,120,x+7,122)
        rect('6f625b',x-1,118,x+9,120)
        rect('e8c58c',x-1,116,x+9,119);rect('ffdf99',x,115,x+8,116)
        rect('908668',x+7,116,x+9,119)
        for i in range(6):rect('b89570',x+rand(0,5),174+i,x+7,174+i)
    for x in range(84,112,4):
        rect('273848',x,127,x+1,182);line('477060',(x,127),(x,181));pt('f9be68',x,126)
    for y in [126,134,166,181]:
        rect('213446',84,y,111,y+2);rect('466558',84,y,111,y);rect('fcb85e',90,y,104,y)
    for i in [85,99]:
        line('6f8a69',(i,131),(i+5,127),(i+11,131),(i+6,134),(i,131))
    rect('9e795a',85,154,90,155);rect('ffdc8d',86,154,88,154)
    line('998471',(111,135),(115,134),(116,132),(122,131),(124,129))
    line('927064',(74,150),(78,146),(78,144),(82,143));rect('a48c70',76,146,77,147)
    line('a8896d',(151,146),(153,143),(157,142),(158,140))
    for x in [6,26,40,52,68,79,113,119,153,161]:
        for i in range(9):
            xx=x+rand(-3,2);line('71794c',(xx,185),(xx+rand(-2,2),rand(179,184)));pt('c1a64c',xx,182)
    # Utility lines, slight sag.
    for x,y,end,bow in [(59,34,40,12),(59,30,33,8),(58,39,49,12),(55,42,105,22)]:
        last=None
        for xx in range(-3,226):
            t=(xx-x)/162
            h=round(y+(end-y)*t+bow*4*t*(1-t)) if t>0 else round(y-9*t-28*t*t)
            if last:line('473545',last,(xx,h))
            last=(xx,h)
    rect('443343',55,21,61,184);rect('865c55',56,19,60,183);rect('b97954',59,20,60,180)
    line('e6975a',(60,70),(60,120));rect('635058',56,67,57,182)
    for y in [23,32,39,43,89,102,127,152,154,176]:
        rect('443449',55,y,61,y+1);rect('946557',59,y,61,y)
    rect('dfb98c',57,106,61,117);rect('b65a4e',58,107,60,110)
    line('fff1bb',(58,115),(60,115));pt('b65a4e',60,114)
    for x,y in [(51,37),(64,31),(63,39)]:
        rect('292739',x-1,y-2,x+1,y+2);rect('695356',x,y-2,x,y+1)
        line('323042',(x,y+2),(x,y+3),(58,y+3))
    for h in [1,3]:rect('79545a',59,133+h,60,133+h)
def roof():
    # Clay courses, each row widening toward the viewer.
    pol('38313a',(132,61),(152,56),(336,58),(336,77),(147,81))
    pol('3f3a39',(139,65),(160,65),(160,96))
    rect('234242',157,63,335,87)
    for bx in [159,164,326,332]:
        rect('356660',bx,72,bx+2,87);line('a58559',(bx+1,76),(bx+1,78))
    for i in range(151,336,14):
        rect('262e33',i,64,i+3,72);rect('815038',i+2,65,i+3,70)
    rect('201f2e',136,62,W,64);rect('5f3734',143,65,W,66)
    pol('6b3745',(133,62),(229,26),(336,26),(336,61))
    for row in range(6):
        y=27+row*6;start_x=226-16*row
        for x in range(start_x,343,10):
            a=rand(0,3)
            b=['a5493b','a14740','b04b3c','a3493c'][a]
            h=['ed7941','dc623c','e57142','ed7c45'][a]
            shift=round((x-262)/46)
            pol('522f3b',(x-3,y),(x+7,y),(x+8+shift,y+5),(x-2+shift,y+6))
            pol(b,(x-2,y),(x+6,y),(x+7+shift,y+4),(x-1+shift,y+5))
            line('85383b',(x-1,y),(x+shift-1,y+4),(x+shift+2,y+4))
            line(h,(x+2,y+1),(x+1+shift,y+4),(x+3+shift,y+4))
            line('c25839',(x+4,y+1),(x+5+shift,y+3));pt('f58c54',x+2+shift,y+4)
            if a==3:line('883931',(x+4,y+2),(x+2,y+2))
    # Hip and ridge caps
    for n in range(13):
        x=133+n*8;y=60-n*3
        pol('663443',(x,y),(x+8,y-3),(x+11,y),(x+3,y+3))
        line('cd5432',(x,y),(x+7,y-2),(x+9,y))
        line('fb9250',(x+1,y-1),(x+7,y-3))
    for xx in range(229,341,8):
        rect('642f38',xx,25,xx+7,29);rect('c65638',xx+1,25,xx+6,27)
        rect('f19252',xx+1,25,xx+5,25);pt('ffbb65',xx+1,26)
    # Flag
    line('453542',(320,1),(320,43));line('d08950',(321,3),(321,39));rect('59313b',318,40,323,41)
    if not MOBILE:flagcloth()
    pt('ffe389',320,1)
def flagcloth():
    pol('ac3034',(319,5),(311,6),(305,11),(300,12),(301,19),(306,18),(312,14),(319,13))
    pol('f04d34',(318,5),(313,6),(312,12),(317,12))
    pol('df4436',(300,12),(305,11),(306,17),(301,19))
    pol('ffeed1',(319,12),(311,13),(305,17),(301,19),(302,26),(308,24),(313,20),(319,20))
    pol('d8a581',(309,15),(311,14),(312,20),(309,23))
def boards(x,y,r,b):
    rect('24434a',x,y,r,b)
    for i in range(x,r,6):
        X=min(r-1,i+4);rect('367269',i,y,X,b);line('568e6f',(i,y),(i,b))
        line('40886d',(i+1,y+4),(i+1,b-1))
        for j in range(4):
            yy=rand(y,b);xx=rand(i,X)
            rect('528967',xx,yy-2,xx,yy)
            if j<2:rect('bb8051',xx,yy,xx,yy+1);pt('f7b665',xx,yy)
        rect('266063',i,b-4,X,b)
        rect('aa7041',i+2,b-2,i+3,b-1)
    line('ddb16e',(x,y),(r,y))
def shutters(x,y):
    rect('1e3038',x,y,x+18,y+35)
    rect('275551',x+1,y+1,x+17,y+34)
    for yy in range(y+2,y+35,3):
        rect('397562',x+2,yy,x+16,yy+1)
        rect('759464',x+2,yy+1,x+14,yy+1)
        rect('396458',x+12,yy,x+16,yy)
    line('f9b466',(x+17,y+2),(x+17,y+29))
    rect('d39749',x+15,y+16,x+16,y+18)
FONT={'W':'41514149492A2200'.lower(),'A':'0e1111111f1111','R':'1e11111e141211','U':'1111111111110e','N':'11191915131311','G':'0f10101711110f',
      'M':'111b1515111111','E':'1f10101e10101f','L':'1010101010101f','T':'1f040404040404','I':'0e04040404040e'}
def sign():
    rect('382735',168,69,324,93);rect('845239',169,70,323,92)
    rect('d79450',170,71,322,91);rect('ffdd93',171,71,321,89);rect('f5cc83',173,73,319,87)
    for x in [172,320]:
        for y in [72,88]:pt('734130',x,y)
    x=174
    for char in 'WARUNG MELATI':
        if char==' ':x+=4;continue
        size=7 if char=='W' else (3 if char=='I' else 5)
        rows=bytes.fromhex('41414149495522' if char=='W' else ('07020202020207' if char=='I' else FONT[char]))
        for j,v in enumerate(rows):
            for i in range(size):
                if v&(1<<(size-i-1)):
                    xx=x+i*2;yy=74+j*2
                    rect('d89950',xx,yy+2,xx+1,yy+2)
                    rect('194344',xx,yy,xx+1,yy+1)
        x+=size*2+2
    # Fabric stripes and narrow folded edge
    rect('3e2b32',163,98,327,109)
    for i in range(17):
        a=170+9*i;b=160+10*i
        cr=['c03e34','f7cb8c'][i%2];bright=['ed5d3c','ffe0a0'][i%2];dark=['8c3537','d09068'][i%2]
        pol(cr,(a,91),(a+8,91),(b+9,102),(b,102))
        line(bright,(a+2,92),(b+1,101));line(dark,(a+8,92),(b+9,101))
        rect(bright,b,101,b+9,102);rect(cr,b,103,b+9,105)
        rect(cr,b+1,105,b+8,106);rect(dark,b+2,107,b+7,107)
        rect(dark,b+8,103,b+9,105)
        pt(bright,b+1,105)


def bottle(x,b,i):
    liquid=['843836','9a482b','376442','874926'][i%4]
    label=['ffc35d','ef6351','d7d853','ffcd73'][i%4]
    rect('432c34',x,b-6,x+3,b);rect(liquid,x+1,b-6,x+3,b-1)
    rect('683931',x+1,b-9,x+2,b-7);rect('eeb248',x+1,b-9,x+2,b-9)
    rect(label,x+1,b-4,x+3,b-2);rect('ffefa5',x+1,b-6,x+1,b-5);pt('af3f27',x+2,b-3)
def jar(x,y,i):
    rect('56343c',x,y+2,x+10,y+11);rect('774136',x+1,y+1,x+9,y+12)
    rect('825649',x+1,y+2,x+9,y+10);rect('ba7442',x+2,y+5,x+8,y+10)
    for n in range(11):
        xx=x+rand(2,8);yy=y+rand(6,10);c=[('e58029','fdb94b'),('b94225','fd8438'),('c28c34','fbd450')][i]
        rect(c[0],xx,yy-1,xx+1,yy);pt(c[1],xx,yy-1)
    rect('d7b297',x+1,y+3,x+1,y+9);rect('ffe7b1',x+2,y+2,x+4,y+2)
    rect('e63923',x+1,y,x+9,y+1);line('ff9166',(x+2,y),(x+7,y));pt('fff4b6',x+2,y+4)
def store():
    boards(157,68,335,182)
    rect('172936',172,105,313,149)
    shutters(174,109);shutters(295,109)
    rect('4b2a29',194,103,293,177)
    rect('6e3926',196,108,289,146)
    rect('904a27',217,107,255,144)
    dot('a55023',240,121,19,16);dot('d57c26',240,117,12,11)
    # Timber shelves & doorway
    for xx in [193,215,250,268,293]:
        rect('382931',xx,106,xx+1,148);line('995121',(xx+2,108),(xx+2,144))
    for y in [118,130,143]:
        rect('422332',195,y,216,y+1);rect('bf6633',196,y,216,y)
        rect('422332',256,y+1,290,y+2);rect('c4672b',258,y+1,288,y+1)
        for xx in range(197,215,5):bottle(xx,y-1,rand(0,3))
    for y in [125,137]:
        rect('52242b',217,y,251,y+2);rect('cc6f22',220,y,249,y)
        for xx in range(219,250,5):bottle(xx,y-1,1+rand(0,2))
    rect('251e27',255,134,269,180);rect('43212a',256,135,267,176);rect('69402e',257,136,260,176)
    for y in [138,149,161,171]:
        rect('99552c',257,y,267,y+2);rect('c08236',259,y,264,y+1)
        rect('4c2e2f',263,y+3,266,y+8);rect('80452c',258,y+5,261,y+8)
    # Snack sachets
    for col in range(6):
        x=259+col*6;y=107+(col%2)*3
        for k in range([2,2,3,4,3,2][col]):
            yy=y+k*7
            c=['d93b2d','eba929','618033','c22e27','ee6e25','c0372d'][col]
            rect('55212a',x,yy,x+5,yy+7);rect(c,x,yy,x+4,yy+5)
            rect('ffb84d',x,yy,x+3,yy);line('ffe7a3',(x+1,yy+3),(x+3,yy+2))
            pt('ff9934',x+2,yy+4)
    for i in range(3):jar(195+i*12,134,i)
    # Glass display case, two trays of gorengan
    rect('3b2b2a',231,132,253,148);rect('99441f',232,133,252,144)
    for yy in [139,145]:
        rect('e89942',232,yy,252,yy+1)
        for i in range(6):
            xx=233+i*3;h=rand(1,3)
            rect('e48220',xx,yy-h,xx+2,yy-1);pt('ffcf47',xx,yy-h)
            line('ffb629',(xx+1,yy-h-1),(xx+2,yy-h))
    for x in (232,249,252):line('f7cb7c',(x,133),(x,147))
    rect('fed886',231,132,253,133);line('f8b76a',(233,138),(236,135));pt('ffe7a3',242,142)
    boards(194,149,254,178);boards(270,148,294,177)
    rect('59363a',192,146,255,149);rect('bb7141',192,146,255,147)
    rect('ffc75a',217,146,254,146);rect('e58d38',238,147,253,147)
    rect('5c3830',269,146,295,149);rect('ce7134',269,146,295,146)
    rect('894d3c',195,177,270,186);rect('efb671',195,178,270,181);rect('fff0a8',230,178,260,179)
    for i in range(196,270,14):
        line('965641',(i,178),(i-1,181),(i-1,185))
        line('eca362',(i,182),(i+9,182))
    # Condiment tins over the side counter
    for x,w in [(270,7),(279,5),(286,5)]:
        rect('5c2c1e',x,136,x+w,145);rect('ca773c',x+1,137,x+w-1,144)
        rect('faa338',x+1,137,x+w-1,138);rect('d94425',x+1,139,x+w-1,143)
        rect('ffdf69',x+2,140,x+w-2,141);pt('fffbac',x+1,138)
    # Pendant
    line('372c2a',(240,103),(240,111))
    dot('df6d1d',240,114,8,7);dot('ff9218',240,114,7,6);dot('ffb824',240,114,5,5);dot('ffed7f',240,114,4,4);dot('fffee1',240,114,3,3)
    pol('38242b',(233,113),(238,109),(242,109),(247,113))
    line('d88e32',(234,113),(246,113))
    line('ffc349',(237,112),(239,110))
    roof();sign()
def plant(x,y,w,green=0):
    h=round(w*1.4)
    dot('432934',x-3,y,w+2,1)
    pol('532f39',(x-w,y-h),(x+w,y-h),(x+w-2,y),(x-w+2,y))
    pol('b25331',(x-w+2,y-h),(x+w-1,y-h),(x+w-3,y-1),(x-w+4,y-1))
    pol('e47137',(x-w+3,y-h),(x-w+5,y-1),(x+1,y-1),(x+1,y-h))
    rect('8e3927',x-w-1,y-h-1,x+w+1,y-h+2);rect('d36537',x-w,y-h-1,x+w,y-h)
    rect('ff9c4c',x-w+1,y-h-1,x+2,y-h-1)
    rect('713433',x-w+1,y-h-2,x+w-1,y-h-2)
    y=y-h-2
    for i,j in [(-1,-1.4),(-.5,-2.4),(1.8,-1.1),(1.4,-1.8),(.5,-2.35),(-1.7,-1.3),(-1.9,-.85),(1.1,-.8),(-.4,-1.55),(.2,-1.4)]:
        X=x+round(i*w);Y=y+round(j*w)
        a=(x+round(i*.55*w),Y-2)
        pol('1d473d',(x,y),a,(X,Y+2),(X,Y+4),(X-2,Y+1),(x,y-3))
        pol(['447034','397642'][green],(x,y-1),a,(X,Y),(a[0],Y+2))
        line(['adad46','76aa47'][green],(x,y-2),a,(X,Y))
        if j<-1:line('f5cf5a',a,(a[0]+(1 if i>0 else -1),Y-1))
        pt('83a23e',X,Y+1)
def furniture():
    # Bench and ginger cat.
    dot('483039',300,185,26,2)
    for x in (278,317):
        rect('422a2e',x,154,x+3,186);rect('935639',x+1,158,x+2,185)
    for y in [154,159,168]:
        rect('3d2d32',275,y,322,y+4)
        rect('ac6136',275,y,321,y+2);rect('d88a44',275,y,322,y)
        rect('7f4636',302,y+2,313,y+2);pt('3e3039',278,y+1);pt('3e3039',319,y+1)
    line('945234',(279,180),(317,180));line('ffb563',(278,168),(319,168))
    if not MOBILE:sleepcat()
    for x,y,w in [(166,186,8),(182,186,6),(198,184,4),(333,186,9)]:plant(x,y,w,(w%3)//2)
def sleepcat():
    sprite(286,158,{'d':'6e3731','a':'c66a2f','b':'f09a44','w':'ffeaba','c':'ffca79','n':'492636','p':'f98b58'},[
    '...d......dddddddd....',
    '...bd..dddbbcabcbadd..',
    '..dcbd.bbbbcabbbacabd.',
    '..bbcbdbacbbacccbcabb.',
    '..bwwwbaaccccccwcacabd',
    '..bwwwccbccwwwwwwcabbd',
    '...nwnwwcwwwwwwwwwbdd.',
    '...wpwwwwwwwwwbaabaabd',
    '.wwwcwwwwwwwwdccbaabd.',
    'dddddddddddddddddddd..'])
    line('a45529',(287,161),(288,164),(291,164),(293,162),(293,161))
    line('ffc173',(287,162),(288,164),(290,164),(293,162))
    rect('fff0c8',287,164,293,166);rect('fff1cd',289,163,291,165)
    line('512533',(287,164),(288,164));line('512533',(291,164),(292,164));pt('ab4524',290,165)
    rect('75432c',288,161,288,162);pt('f8b36b',294,165)
    rect('ed8c42',302,162,305,163);line('c86331',(306,163),(307,166),(302,166))
def bicycle():
    # Hand-placed bicycle frame over narrow laced rims.
    tire='202637';spec='f5b272';metal='35706e';frame='1e4650'
    dot('483541',39,186,35,2)
    for x in (22,59):
        for a,b in [(0,12),(6,11),(9,8),(12,4),(12,-3),(9,-8),(5,-11)]:
            line('836858',(x-a,173-b),(x+a,173+b))
        for rad,c in [(13,tire),(12,'313440'),(11,'d29464')]:
            d.ellipse((x-rad,173-rad,x+rad,173+rad),outline=rgb(c))
        line('ffcc89',(x-8,163),(x-4,161),(x+3,161))
        rect('443439',x-1,172,x+1,174);pt('ffc076',x,173)
    line(tire,(14,156),(30,156),(33,159));line('517169',(14,155),(29,155))
    line(tire,(16,157),(22,173),(30,158))
    rect('962c39',12,157,13,160);pt('ff6842',12,157)
    for s,c in [(1,tire),(-1,tire),(0,frame)]:
        line(c,(22+s,173),(32+s,158),(53+s,154),(38+s,173),(32+s,158),(30+s,154))
        line(c,(22,173+s),(38,173+s))
        line(c,(59+s,173),(52+s,151),(48+s,146))
    line('709178',(33,157),(51,154));line('95a56a',(34,163),(36,169))
    pol(tire,(27,151),(34,152),(37,153),(33,155),(27,155),(26,153))
    rect('ae522e',27,152,34,153);rect('ed9650',27,152,30,152)
    line(tire,(53,154),(49,145),(47,144),(43,145));rect(tire,40,144,46,146)
    line(spec,(41,144),(46,144));pt('ffe991',49,144)
    rect('48302e',53,147,63,155)
    for xx in range(54,64,2):
        line('997149',(xx,148),(xx,154))
    line('d7984f',(53,147),(63,147));line(tire,(53,151),(63,151))
    pol(tire,(20,172),(38,171),(41,173),(40,177),(20,175))
    line('406369',(21,172),(37,172));line('84614e',(38,174),(39,180),(42,180))
    rect('ffc275',37,173,38,174);line(tire,(38,180),(42,180))


def foliage():
    # Trunk and cut-in shadows of the bougainvillea canopy
    pol('322334',(-2,36),(7,46),(42,4),(65,-4),(43,17),(30,42),(8,69),(0,99))
    pol('673936',(0,55),(35,21),(21,42),(34,36),(22,48),(9,56),(0,82))
    line('a36238',(0,66),(5,54),(12,47),(21,41))
    pol('382932',(-3,94),(1,67),(19,32),(18,15),(24,7),(22,34),(4,79))
    line('36283a',(1,64),(30,28),(55,18),(77,20),(86,24))
    line('36283a',(23,17),(97,8),(122,5),(144,12),(161,12))
    for x,y,k in [(0,20,19),(9,5,21),(25,9,11),(45,1,17),(62,7,16),(83,1,14),(101,6,12),(115,1,14),(139,6,8),(46,19,8),(88,22,5),(9,36,7),(4,50,3)]:
        clump(x,y,k,2)
    for x,y,k in [(7,10,8),(17,16,6),(36,5,7),(44,12,8),(67,20,6),(85,8,6),(100,17,5),(129,5,5),(14,30,3)]:
        flowers(x,y,k)
    for x,y in [(149,10),(146,9),(137,12),(92,33),(91,35),(78,17),(89,24),(103,22),(62,27),(49,17),(127,8),(119,12)]:
        pol('314539',(x,y),(x+3,y+1),(x+2,y+4))
        line('738937',(x,y),(x+1,y+2));pt('c8ac3c',x+2,y+4)
    for x,y,k in [(12,114,16),(2,105,10),(22,119,13),(11,128,12),(40,124,8),(4,137,8)]:
        clump(x,y,k)
    for x,y,k in [(2,108,7),(13,118,8),(6,127,6),(20,132,6),(30,121,6),(42,123,5),(9,145,3)]:
        flowers(x,y,k)
def ground():
    # Sidewalk and wet basalt
    rect('775360',0,185,W,197)
    for y in [185,190]:
        for xx in range(-14+(y%2)*9,W,18):
            rect(['9e6a63','aa7064','846066'][rand(0,2)],xx,y,xx+16,y+3)
            rect('c7896b',xx+2,y,xx+13,y)
            line('dd986e',(xx+14,y+3),(xx+16,y+1))
    rect('443449',0,195,W,203)
    rect('d69470',0,194,W,194)
    for x in range(0,W,19):
        rect('67505a',x,195,x+17,199);rect('996861',x,195,x+17,195);pt('c98762',x,196)
    rect('322e46',0,201,W,223)
    for i in range(43):
        x=rand(-10,W);y=rand(202,223)
        rect('493c55',x,y,x+rand(3,23),y+1)
    for xx in range(10,334,19):
        rect('815563',xx,196,xx+5,196);pt('b47771',xx+2,197)
        rect('ab7566',xx-8,195,xx-1,195)
    # Layered pools catching the sky and hanging lamp
    for x,y,w in [(21,208,49),(100,213,41),(145,221,43),(249,212,60),(312,217,40),(12,223,28)]:
        for j in range(-4,6):
            ww=w-round(j*j*.85)
            l=x-ww+rand(-7,9);r=x+ww+rand(-10,10)
            if j in (0,1,2,3):rect('635579',l,y+j,r,y+j)
            else:rect('564962',l,y+j,r,y+j)
            rect('77648a',l,y+j,l+rand(5,23),y+j)
            if j%3==0:rect('9c7991',l,y+j,l+rand(1,12),y+j)
            if j==1:rect('443447',x-18,y+2,x+12,y+2)
    for cx,half in [(46,3),(98,8),(205,4),(240,17),(263,3),(306,3)]:
        for yy in range(185,224):
            if 195<=yy<202 or rand(0,5)==0:continue
            x=cx+rand(-half//2,half//2);w=rand(1,half)
            rect('d3764c',x-w,yy,x+w,yy)
            if yy%3:rect('f8954d',x-w//2,yy,x+w//2+2,yy)
            if yy%4==1:rect('ffce70',x-3,yy,x+1,yy)
            if yy%6==0:pt('ffef90',x+5,yy)
    for x,y,k in [(102,210,4),(44,215,8),(254,218,6),(228,208,3),(196,214,9),(118,221,3),(97,192,3),(243,189,4)]:
        line('ffcf78',(x,y),(x+k,y));pt('ffedd0',x+1,y)
def petals():
    for x,y in [(5,189),(9,188),(21,191),(34,186),(43,189),(50,192),(64,191),(71,190),(82,187),(86,189),(29,192),(24,207),(9,211),(94,214),(157,210),(174,193),(283,188),(304,187),(272,219),(313,192)]:
        rect('793754',x-1,y+1,x+3,y+1);line('ed4970',(x-1,y),(x,y-1),(x+2,y))
        pt('ffafb4',x+2,y);pt('faa46c',x,y)
def make(dest,mobile=False):
    global rand,MOBILE
    MOBILE=mobile
    dest=Path(dest)
    dest.mkdir(parents=True,exist_ok=False)
    scene=Image.new('RGBA',(W,H))
    records=[]
    for name,fn,ratio,seed in [('sky',sky,0.05,3),('village',distance,.23,84),('pavement',ground,1.,24),('gate',lane,1.,17),('warung',store,1.,99),('canopy',foliage,1.,81),('shop_props',furniture,1.,121),('bicycle',bicycle,1.,0),('blossoms',petals,1.,6)]:
        start();rand=random.Random(seed).randint
        fn()
        im.save(dest/(name+'.png'))
        scene.alpha_composite(im)
        records.append(dict(image=name+'.png',parallax=ratio,bounds=im.getbbox()))
    scene.save(dest/'melati.png')
    assert scene.getchannel('A').getextrema()==(255,255)
    info={'size':[W,H],'groundY':GROUND,'spawn':[134,GROUND],'layers':records,
          'zones':[{'id':'sepeda','x':39,'radius':15},{'id':'warung','x':239,'radius':20},{'id':'kucing','x':298,'radius':16}]}
    (dest/'scene.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
    print('Melati',len(records),'layers',len(scene.getcolors(5000)),'opaque colors')
if __name__=='__main__':make(sys.argv[1])
