"""Raras | authored manually posed two-sided pixel cels. Run with Python + Pillow."""
from pathlib import Path
import json,math,sys
from PIL import Image,ImageDraw,ImageColor
ROOT=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'drawings'
INK={
'D':'251e35','n':'332841','p':'493854','q':'664b66','l':'91627a',
's':'8e4352','a':'c36458','b':'ec9267','c':'ffc488','e':'ffdfa2',
'v':'702d46','r':'a22f47','R':'da4243','O':'f26345','o':'ff9863',
'd':'17263e','t':'203b52','T':'235769','g':'318084','G':'57aaa0',
'k':'a58990','w':'dfc5ac','W':'fff1cb',
'u':'a35038','y':'e58a2d','Y':'ffcb43','L':'ffec81'
}
P={i:ImageColor.getrgb('#'+v)+(255,) for i,v in INK.items()}
# Indexed maps. Ink is placed at integer coordinates, no antialiasing.
class Art:
    def __init__(self):
        self.im=Image.new('RGBA',(80,80))
        self.d=ImageDraw.Draw(self.im)
    def dot(self,x,y,i):self.d.point((x,y),P[i])
    def line(self,i,*pts): self.d.line(pts,P[i],width=1)
    def poly(self,i,*pts): self.d.polygon(pts,fill=P[i])
    def block(self,i,x,y,X,Y): self.d.rectangle((min(x,X),min(y,Y),max(x,X),max(y,Y)),P[i])
    def stamp(self,x,y,rows,tr=None):
        for j,row in enumerate(rows):
            for h,i in enumerate(row):
                if i not in ' .':self.dot(x+h,y+j,tr.get(i,i) if tr else i)
    def tile(self,x,y):return Tile(self,x,y)
class Tile:
    def __init__(self,a,x,y):self.a,self.x,self.y=a,x,y
    def p(self,i,*pts):self.a.poly(i,*[(self.x+x,self.y+y) for x,y in pts])
    def l(self,i,*pts):self.a.line(i,*[(self.x+x,self.y+y) for x,y in pts])
    def b(self,i,x,y,X,Y):self.a.block(i,x+self.x,y+self.y,X+self.x,Y+self.y)
    def d(self,i,x,y):self.a.dot(self.x+x,self.y+y,i)
    def s(self,x,y,rows,tr=None):self.a.stamp(x+self.x,y+self.y,rows,tr)

# Hair crown, cheek, ear and fringe. Face points right. Copper barrette.
BOB=[
'......nnppppn.....',
'....nppppqqpppn...',
'...nppqqqpppqqpn..',
'..nppqppppppppppn.',
'..ppqqppnnppnpppnn',
'.npppnnnnnnppnpppn',
'.nppnnpnnpnnnpannp',
'.npnnnpppnnnDpbbnn',
'.nnnnnnpnnnnDccccc',
'.nnnnnnnaabnDceDDe',
'.nnnDnnbccbDbccDpc',
'.nDnDnnnabDbcccbcc',
'nnnnDnnnDYDbccccce',
'nnnDDnDnDDDsacccb.',
'nDDDDDDnDD.saab...',
'.nDD.nDDn.........',
]
def head(a,x,y,eye,tail,wind,tilt,left=False):
    z=a.tile(x,y)
    # Neck shadow and light. Chin clears the collar.
    z.p('s',(-3,10),(2,10),(2,17),(-3,18))
    z.p('b',(-1,13),(2,13),(2+tilt,17),(0,18),(-2,16))
    z.b('a',-2,14,1,14)
    z.s(-9,0,BOB)
    # Loose hair masses are drawn one beat behind the body.
    if tail or wind:
        z.p('n',(-7,7),(-6,12),(-8,14-tail),(-10-wind,14-tail),(-9,12-tail),(-8,8))
        z.l('p',(-8,8),(-9,11-tail),(-10-wind,12-tail))
        z.l('D',(-11-wind,14-tail),(-8,13-tail),(-7,12-tail))
        z.l('n',(-6,12),(-8-wind,15-tail))
        z.d('p',-10-wind,13-tail)
    if left:
        # Unpinned side. A side part, cowlick and curl in front of the ear.
        z.s(-6,4,['..qpp.','.ppnpp','pnnpnn','nnpnnn','nnpnnD','D.nnD.','..nD..'])
        z.l('q',(-2,3),(-3,4),(-4,6))
        z.l('p',(1,5),(2,6),(2,9))
    else:
        z.s(-5,6,["..yY","yYL.","Yy.."])
        z.d('Y',-4,8)
        z.d('L',-3,7)
    z.l('b',(3,8),(5,8))
    z.l('s',(5,8),(6,8))
    z.d('s',8,12)
    z.d('b',8,11)
    z.d('b',7,13)
    z.d('a',6,14)
    z.l('b',(2,11),(4,11))
    z.d('a',3,11)
    z.d('Y',0,12);z.d('L',0,11)
    if eye==0:
        z.s(5,9,['nDD','cDc'])
    elif eye==1:
        z.s(5,9,['ccc','pDn'])
    else:
        z.s(5,9,['ccc','ccc','bpn'])
    if tilt:
        z.d('n',8,8);z.d('a',7,8)
    z.d('c',8,10);z.d('e',9,11);z.d('b',8,12);z.d('s',7,13)
    z.d('b',6,13);z.d('b',5,14);z.d('a',3,11)
    z.d('l',-4,2);z.l('q',(-5,3),(-4,3));z.d('l',2,2)
    z.l('p',(-3,11),(-4,13))
    z.d('D',-7,12);z.d('D',-8,13)

# Shoe maps all share an ankle anchor. Each angle has its own heel and sole.
SHOES={
'flat':(-2,-2,[
'vrRRRw...',
'vRROWOR..',
'vRRRvRROr',
'kwwWWWWWW',
'ddttttttd']),
'heel':(-2,-3,[
'...RRo...',
'.rORRWOOr',
'vRRRrRRRW',
'vrRwwWWtd',
'kwWtt....',
'dt.......']),
'lift':(-2,-2,[
'vrRRO....',
'vRRRwR...',
'krRRRWO..',
'.wWrRrrR.',
'..twWWWWw',
'....ttttd']),
'roll':(-2,-2,[
'.vRRO...',
'vrRRR...',
'wrRROW..',
'.wrRRO..',
'..WrRrR.',
'...wWrRr',
'....tWWw',
'......td']),
'toe':(-3,-2,[
'..vRR..',
'.vrRR..',
'kwrRO..',
'.wrRW..',
'.twrRO.',
'..WrRW.',
'..twRRr',
'...kWRr',
'....tww']),
'drop':(-3,-3,[
'..rrR.',
'.vrRR.',
'kwrRO.',
'.wrRW.',
'.wrRO.',
'.kwRW.',
'..wrRr',
'..trRr',
'...tww',
'...tt.']),
'back':(-3,-2,[
'.vrRO..',
'kwrRR..',
'twrRO..',
'.wrRW..',
'.wrRO..',
'.wrRW..',
'.wrRr..',
'.twrR..',
'..tww..']),
}
FAR={'v':'D','r':'v','R':'r','O':'a','o':'R','W':'w','w':'k','k':'p','d':'d','t':'D','b':'a','c':'b','e':'c','a':'s','s':'v'}
def shoe(a,x,y,kind,near):
    dx,dy,rows=SHOES[kind];a.stamp(x+dx,y+dy,rows,None if near else FAR)

def mid(A,B,f):
    return tuple(round(x+(y-x)*f) for x,y in zip(A,B))
def off(A,dx,dy):return A[0]+dx,A[1]+dy
def norm(A,B):
    x,y=B[0]-A[0],B[1]-A[1];m=math.hypot(x,y) or 1
    return y/m,-x/m
def edge(A,B,t,w):
    x,y=norm(A,B);m=mid(A,B,t);return round(m[0]+w*x),round(m[1]+w*y)
def strip(a,i,A,B,steps):
    a.poly(i,*( [edge(A,B,t,r) for t,l,r in steps]+[edge(A,B,t,l) for t,l,r in reversed(steps)] ))
def leg(a,hip,knee,ankle,foot,near):
    c=(lambda i:i) if near else (lambda i:FAR.get(i,i))
    H,K,A=hip,knee,ankle
    strip(a,c('s'),H,K,[(0,-3,3),(.46,-3,3),(.8,-2,2),(1,-1.7,2)])
    strip(a,c('b'),H,K,[(0,-2,2),(.50,-2,2.8),(.84,-1,2),(1,-1,2)])
    strip(a,c('c'),H,K,[(.52,0,2.2),(.88,0,2),(1,0,1)])
    strip(a,c('a'),K,A,[(0,-1.8,1.8),(.27,-2.3,2),(.70,-1.6,1.4),(1,-1.5,1.5)])
    strip(a,c('b'),K,A,[(0,-1,2),(.32,-1.4,1.7),(.74,-1,1)])
    strip(a,c('c'),K,A,[(0,0,1.4),(.48,0,1.3),(.68,0,1)])
    # Model the patella as one overlapping plane even when the calf folds.
    z=a.tile(*K)
    z.s(-2,-1,['abbcb','abccb','.abb.'],None if near else FAR)
    # Highlight on knee. Sock follows calf, rib at the top.
    a.line(c('e'),edge(H,K,.90,1),edge(H,K,.97,1))
    strip(a,c('k'),K,A,[(.54,-2.1,2),(.66,-2,2),(1,-1.6,1.4)])
    strip(a,c('w'),K,A,[(.54,-1,2),(.85,-1,1.4),(1,-1.5,1.4)])
    strip(a,c('W'),K,A,[(.54,0,2),(.72,0,1.6),(.94,0,1)])
    a.line(c('r'),edge(K,A,.64,-1.5),edge(K,A,.64,1.6))
    shoe(a,*A,foot,near)

def skirt(a,x,y,back,front,bounce,pleat):
    z=a.tile(x,y)
    L=-9-back;R=8+front; left=8-bounce;right=8-pleat
    z.p('d',(-5,-5),(4,-5),(R,right),(R-1,right+1),(4,9),(2,10),(-3,10),(L,left+1))
    z.p('t',(-5,-3),(4,-3),(R,right-1),(4,8),(2,9),(-3,9),(L+1,left))
    z.p('T',(-4,-2),(4,-2),(R-1,right-1),(3,8),(-1,9),(-3,8),(L+3,left))
    z.p('g',(0,-2),(4,-2),(R-1,right-1),(4,8),(1,5))
    z.p('t',(-3,0),(-4,8),(L+3,left),(-4,4))
    z.p('d',(-5,4),(L+3,left),(L+2,left))
    z.p('g',(-2,1),(-2,8),(0,8),(0,5))
    z.l('t',(0,3),(1,7),(2,9))
    z.l('T',(2,1),(5+front//2,7-pleat))
    z.l('G',(3,0),(5+front//2,3),(R-2,right-1))
    z.l('G',(-2,5),(-2,7));z.l('g',(-5,6),(L+3,left-1))
    z.d('t',3,8)
    # Little break in the hem over the leading thigh.
    z.l('T',(R-2,right),(R,right-1))

def coat(a,x,y,twist,flare,dy): # from shoulder to waist
    z=a.tile(x,y)
    B=15+dy; L=-7-twist; F=5-twist
    z.p('v',(-2,-2),(-6,0),(L,6),(-7,10),(L-1-flare,B),(0,B+1),(6,B),(6,9),(7,5),(5,1),(2,-1))
    z.p('r',(-3,-1),(-6,1),(L,5),(-6,10),(L-flare,B-1),(-3,B),(4,B-1),(5,9),(6,5),(5,2),(2,0))
    z.p('R',(-4,0),(-5,4),(-5,10),(-6-flare,B-2),(0,B-2),(4,10),(5,4),(4,1),(1,0))
    # Shirt
    z.p('k',(2,-1),(5,1),(6,5),(5,10),(5,B),(2,B),(3,7))
    z.p('w',(2,-1),(5,1),(6,5),(4,9),(5,B-2),(3,B-2),(3,7))
    z.p('W',(2,0),(4,1),(6,4),(5,7),(3,6))
    z.l('W',(4,9),(4,12));z.d('W',5,B-2)
    z.l('t',(3,B),(5,B));z.d('y',4,B)
    z.l('v',(2,5),(2,11),(1,B));z.l('o',(1,4),(1,10),(0,B-2))
    z.l('O',(0,7),(0,10),(-2,B-2))
    z.l('r',(-5,8),(-3,10),(0,11));z.l('O',(-6,13),(-3,12))
    z.b('O',-3,B-2,0,B-2);z.d('Y',1,B-1)
    # Hood
    z.p('v',(-6,0),(-8,-1),(-9,1),(-8,4),(-6,5),(0,2),(0,0))
    z.p('R',(-6,0),(-8,-1),(-8,2),(-7,4),(-4,3),(0,1))
    z.l('O',(-8,0),(-5,1),(-2,0));z.d('o',-8,0)
    z.l('r',(-8,3),(-6,3),(-4,1))
    # Collar and sling strap
    z.s(-2,-2,['rOOOo','vRROWw','vrORYW','.vrOo'])
    if getattr(a,'left',False):
        z.l('v',(-4,2),(-1,8),(3,B))
        z.l('u',(-3,2),(0,8),(4,B))
        z.l('y',(-2,3),(1,9),(5,B))
        z.d('Y',2,10)
        return
    z.l('d',(2,0),(1,4),(-3,10),(-6,B))
    z.l('u',(1,0),(0,4),(-4,10),(-7,B));z.d('Y',0,4);z.d('y',-1,4)
    z.d('o',1,7);z.d('Y',2,10)
    z.l('O',(5,1),(7,4),(7,6),(6,8))
    z.l('R',(6,8),(6,12),(7,B-1));z.d('r',7,B)

def bag(a,x,y):
    z=a.tile(x,y)
    z.s(0,0,[
'...vvvvv..',
'..uuYYYYuv',
'.uyYLLLLYu',
'vuyYYYYYYu',
'vuyyYYYyyu',
'vvuuuwuuuD',
'vuyyWLyyyD',
'.vuuyyyyuD',
'..vvvvvvD.'])

def arm(a,S,E,W,near,grip,angle,palm=0):
    c=(lambda i:i) if near else (lambda i:FAR.get(i,i))
    # Keyed fabric shape over humerus and radius. Roll up at the wrist.
    strip(a,c('v'),S,E,[(0,-2.6,2.8),(.28,-3.2,3.1),(.75,-3,2.5),(1,-2.5,2.4)])
    strip(a,c('r'),S,E,[(0,-2.5,2.5),(.45,-2.6,2.7),(.85,-2.2,2),(1,-2,2)])
    strip(a,c('R'),S,E,[(0,-2,2.7),(.34,-2,2.5),(.77,-1.3,1.8),(.95,-1,1)])
    strip(a,c('O'),S,E,[(0,-2,1.5),(.29,-1,2),(.55,1,2)])
    z=a.tile(*S)
    z.s(-3,-2,['.rOOOr.','rROooOR','rROOOOR'],None if near else FAR)
    # Seam and folded elbow
    a.line(c('r'),edge(S,E,.60,-2),edge(S,E,.82,1))
    a.line(c('O'),edge(S,E,.72,-1),edge(S,E,.86,1))
    z=a.tile(*E)
    z.s(-2,-2,['.rrr.','rRRRr','rRRRr','vrRrr','.vvr.'],None if near else FAR)
    strip(a,c('r'),E,W,[(0,-2.4,2.4),(.33,-2.8,2.7),(.78,-2.1,2.3),(.96,-1.8,1.7)])
    strip(a,c('R'),E,W,[(0,-1.5,1),(.24,-2,2),(.65,-1,2),(.88,-1,2)])
    if angle>0:
        strip(a,c('O'),E,W,[(.1,-1,-.7),(.32,-2,0),(.80,-2,-1)])
    else:
        strip(a,c('O'),E,W,[(.2,1,2),(.58,0,2),(.78,1,2)])
    a.line(c('v'),edge(E,W,.78,-2.3),edge(E,W,.78,2.3))
    a.line(c('o'),edge(E,W,.88,-1.6),edge(E,W,.88,1.6))
    z=a.tile(*W)
    if palm==1:
        z.s(0,-3,['..cb.','.ceec','bcccb','bcba.','.as..'])
    elif palm==2:
        z.s(0,-5,['..c.c','.cecb','bcecb','bcca.','bcb..','as...'])
    elif palm==3:
        z.s(-2,-6,['..c.c','.cecb','.cecb','bcecb','bccba','.bca.','.aa..'])
    elif grip:
        if angle>0:z.s(-1,-3,['.sbb.','bccec','bcccb','abbas','.ss..'],None if near else FAR)
        else:z.s(-2,-1,['.bcb.','bccca','accba','.aas.'],None if near else FAR)
    elif angle>0:z.s(-1,-1,['.bbb.','bcceb','accc.','.abs.'],None if near else FAR)
    elif angle<0:z.s(-2,-1,['.bb.','bcca','bcb.','ab..'],None if near else FAR)
    else:z.s(-1,0,['bcb','bccb','acc.','ab..'],None if near else FAR)


# Each leg row describes knee, ankle, redrawn shoe. Six-frame phase offset.
WALK=[
(6,56, 9,71,'heel'),(6,57, 6,71,'flat'),(5,57, 3,71,'flat'),
(3,57, 0,71,'flat'),(0,56,-3,71,'flat'),(-3,56,-6,70,'lift'),
(-2,56,-9,68,'roll'),(2,57,-9,65,'toe'),(5,57,-7,64,'toe'),
(8,56,-2,66,'roll'),(8,54,4,68,'lift'),(7,55,8,69,'heel')]
RUN=[
(7,56, 9,71,'flat'),(7,57,3,71,'flat'),(5,57,-3,70,'lift'),
(0,56,-9,68,'roll'),(-6,54,-15,66,'toe'),(-8,52,-20,60,'drop'),
(-5,56,-19,53,'back'),(0,59,-13,52,'back'),(6,57,-8,54,'drop'),
(10,52,-1,61,'roll'),(12,49,9,63,'lift'),(10,53,12,67,'heel')]
# Shoulder -> elbow -> wrist, relative to that shoulder.
AW=[(-6,8,-9,16),(-7,8,-9,16),(-5,9,-5,18),(-2,10,0,19),
 (1,10,5,18),(4,9,9,16),(5,9,12,14),(5,9,12,13),(4,9,9,16),
 (1,10,5,18),(-2,10,0,19),(-5,9,-5,18)]
AR=[(-9,4,-7,13),(-10,3,-8,12),(-9,6,-4,14),(-5,9,3,14),
 (1,10,10,10),(5,9,13,4),(8,6,14,-1),(9,5,14,-3),(6,8,13,2),
 (1,10,10,9),(-4,9,4,14),(-8,6,-3,14)]
DUR={'idle':[440,260,240,160,220,240,320,180,100,60,100,560],
     'walk':[80]*12,'run':[60]*12,
     'wave':[80*i for i in (2,2,1,2,2,3,4,3,4,2,1,2,1,3)],
     'brake':[80]*3,'depart':[80]*3}
WAVE=[(-1,10,1,19,0),(1,10,6,18,0),(3,10,11,15,0),(5,9,14,10,1),
      (7,7,16,4,2),(9,5,16,-1,3),(10,4,16,-3,3),(9,5,18,1,2),
      (10,4,16,-3,3),(9,5,16,-1,3),(7,8,16,5,2),(5,10,14,11,1),
      (2,10,8,17,0),(-1,10,1,19,0)]
# Foot files are keyed separately. X offset and foot choice constrain the
# contact at (+9) relative to the last heel strike in walk 06.
BRIDGE={
    'brake': [
       (43,(1,56,-10,67,'roll'),(6,57,6,71,'flat'),(5,9,10,15),(-6,8,-8,17),1,0,1,1),
       (43,(2,57,-9,67,'roll'),(5,57,4,71,'flat'),(3,10,7,17),(-4,9,-5,18),1,1,1,1),
       (42,(0,57,-6,69,'lift'),(4,57,4,71,'flat'),(1,10,4,19),(-1,10,0,19),0,1,0,1)],
    'depart':[
       (43,(-1,57,-4,70,'lift'),(4,58,4,71,'flat'),(0,10,2,19),(1,10,3,19),0,0,0,1),
       (43,(2,57,-6,68,'roll'),(4,58,4,71,'flat'),(1,10,4,18),(-1,10,1,19),1,0,1,1),
       (42,(5,57,-5,66,'roll'),(4,57,3,71,'flat'),(2,10,6,18),(-2,10,-1,19),1,-1,1,0)]}
def pose(clip,i,left=False):
    a=Art();a.left=left
    wave=clip=='wave';idle=clip=='idle' or wave;run=clip=='run';f=i%6;k=(i+6)%12
    key=i
    if wave:i=[0,1,1,2,3,4,5,6,7,8,9,9,10,11][key]
    if idle:
        H=42
        C=[0,0,0,0,1,1,1,1,1,1,1,0][i]+40
        S=[25,25,24,24,24,24,25,25,25,25,25,25][i]
        X=C+1; Y=[9,9,9,8,8,8,8,9,9,9,9,9][i]
        eye=[0,0,0,0,0,0,0,0,1,2,1,0][i]
        tail=[0,0,0,0,1,1,1,0,0,0,0,0][i]
        pleat=[0,0,0,1,1,1,0,0,0,0,0,0][i]
        flare=0;back=0;front=0;tw=0
        nl=(-2,57,-4,71,'flat');fl=(4,57,4,71,'flat')
        na=[(-1,10,1,19),(-1,10,2,19),(-1,10,2,19),(-1,10,2,19),
            (-1,10,1,19),(-1,10,0,19),(-1,10,0,19),(-1,10,0,19),
            (-1,10,1,19),(-1,10,1,19),(-1,10,2,19),(-1,10,1,19)][i]
        fa=(1,10,3,19)
        if wave:
            na=WAVE[key][:4]
            eye=2 if key==10 else 0
            fa=(2,10,4 if i<4 or i>9 else 6,19)
            if 4<=i<=9:
                Y+=1
                X+=1
        swing=[0,0,0,0,0,1,1,1,1,1,1,0][i];bagy=[0,0,0,-1,-1,0,0,0,0,0,0,1][i]
    else:
        H=([42,44,43,41,40,40] if run else [42,43,43,42,41,41])[f]
        C=40+(2 if run else 0)
        S=H-17+(1 if run else 0)
        X=C+(3 if run else 1)
        Y=([11,12,12,10,9,9] if run else [9,10,10,9,8,8])[f]
        eye=0;tail=([1,2,2,1,0,0] if run else [0,1,1,0,0,0])[f]
        pleat=([2,2,1,0,1,2] if run else [1,1,0,0,0,1])[f]
        flare=(2 if run else 0)+[0,1,1,0,0,0][f]
        back=([3,4,4,4,3,3] if run else [1,1,0,0,0,1])[f]
        front=([3,1,1,2,4,4] if run else [1,1,0,0,1,1])[f]
        tw=[1,1,0,0,-1,-1,-1,-1,0,0,1,1][i]
        legs=RUN if run else WALK;arms=AR if run else AW
        nl=legs[i];fl=legs[k];na=arms[i];fa=arms[k]
        swing=([2,3,3,2,1,1] if run else [1,1,1,0,0,0])[f]
        bagy=([-2,-3,-2,0,0,-1] if run else [0,-1,-1,0,1,0])[f]
    if clip in BRIDGE:
        H,nl,fl,na,fa,tail,bagy,swing,pleat=BRIDGE[clip][i]
        C=40;S=H-17;X=41;Y=H-33;tw=0;back=tail;front=0;flare=tail;eye=0
    def makeleg(pts,near):
        kx,ky,ax,ay,foot=pts
        h=(40+(-1 if near else 1),H)
        knee=(40+kx,ky);ankle=(40+ax,ay)
        leg(a,h,knee,ankle,foot,near)
        return [list(h),list(knee),list(ankle),foot]
    def makearm(pts,near):
        ex,ey,wx,wy=pts
        shoulder=(C+(-2-tw if near else 3+tw),S+2)
        elbow=off(shoulder,ex,ey);wrist=off(shoulder,wx,wy)
        arm(a,shoulder,elbow,wrist,near,run,1 if wx>4 else -1 if wx<-2 else 0,WAVE[key][4] if wave and near else 0)
        return [list(shoulder),list(elbow),list(wrist)]
    bx,by=(29 if left else 28)-swing,H-6+bagy
    joints={'head':[X,Y],'bag':[bx,by],'eye':eye,'hem':pleat,'hair':tail}
    if left:
        # Far side satchel under the body, with a foreshortened flap.
        a.stamp(bx,by,['.vvvvvv','vyyyyyy','uyYYLYY','uyyyYyy','uyyuuuy','uyyyuuy','vuyyyyy','.vuuuuu','..vvvvv'])
    joints['arm_far']=makearm(fa,False)
    joints['leg_far']=makeleg(fl,False)
    joints['leg_near']=makeleg(nl,True)
    skirt(a,40,H,back,front,tail+int(run),pleat)
    coat(a,C,S,tw,flare,H-S-17)
    if not left:bag(a,bx,by)
    joints['arm_near']=makearm(na,True)
    head(a,X,Y,eye,tail,2 if run else 0,int(run),left)
    if left:
        # Reflect the completed reverse-side construction, never the right-hand frame.
        a.im=a.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        for limb in ('arm_near','leg_near','arm_far','leg_far'):
            for q in joints[limb][:3]:q[0]=79-q[0]
        joints['head'][0]=79-X
        joints['bag'][0]=79-bx-6
    return a.im,joints

def build(out=None,left=False):
    dest=Path(out or OUT)
    dest.mkdir(parents=True,exist_ok=False)
    name='raras_kiri' if left else 'raras'
    data={'id':name,'size':[80,80],'pivot':[40,74],
        'palette':['#'+x for x in INK.values()],'clips':[],
        'facing':'left' if left else 'right'}
    joints={}
    grid=Image.new('RGB',(80*max(map(len,DUR.values())),80*len(DUR)),'#1b3039')
    for r,(action,times) in enumerate(DUR.items()):
        d=dest/action;d.mkdir()
        item={'name':action,'frames':[],'loop':action in ('idle','walk','run'),
              'speed':{'walk':37.5,'run':100}.get(action,0)}
        for i,ms in enumerate(times):
            im,j=pose(action,i,left);k=f'{action}_{i:02}'
            joints[k]=j
            x=i*80;y=r*80
            draw=ImageDraw.Draw(grid)
            draw.rectangle((x,y,x+79,y+79),['#efd7ac','#afd2c5'][(i+r)%2])
            draw.line((x,y+74,x+79,y+74),fill='#ad9985')
            grid.paste(im,(x,y),im)
            path=d/f'{name}_{k}.png';im.save(path)
            item['frames'].append({'file':path.relative_to(dest).as_posix(),'ms':ms})
        data['clips'].append(item)
    (dest/'poses.json').write_text(json.dumps(joints,indent=2),encoding='utf-8')
    (dest/'design.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    grid.save(dest/'check.png')
    print(name,len(joints),'poses in',len(DUR),'actions')
if __name__=='__main__':build(left='--left' in sys.argv[2:])
