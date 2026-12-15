"""Package the Melati stage as a portable interactive atlas player.
python showcase.py FILM/game NEW.html
"""
import base64, json, sys, argparse, io
from pathlib import Path
from PIL import Image
from engine_check import verify

def build(game,out):
    if out.exists() or out.suffix.lower()!='.html':raise ValueError('Choose a new HTML name')
    root=game.resolve()
    def path(rel):
        p=(root/rel).resolve()
        if not p.is_relative_to(root):raise ValueError('Use files within the game directory')
        return p
    def read(rel):return json.loads(path(rel).read_text(encoding='utf-8-sig'))
    def embed(rel):
        f=path(rel)
        if f.suffix.lower()!='.png':raise ValueError('Expected PNG')
        return 'data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode('ascii')
    timeline=read('panggung/adegan.json')
    atlases={}
    for actor in ['raras','raras_kiri']:
        p=f'{actor}/{actor}.json'
        verify(path(p))
        atlases[actor]=read(p)
    stages={}
    for key in ('pagi','senja','malam','hujan'):
        stages[key]={a:embed(f'suasana/{key}/{a}.png') for a in (*atlases,'melati')}
    tracks={a:embed('panggung/'+tr['file']) for a,tr in timeline['tracks'].items()}
    # Only non-empty subrectangles are sent to the canvas. The review never needs Imagegen.
    effects={}
    for name,pages in timeline['effects'].items():
        track=[]
        for page in pages:
            with Image.open(path('panggung/'+page['file'])) as im:
                w,h=page['cell'];cols=page['columns']
                for n in range(page['frames']):
                    x=n%cols*w;y=n//cols*h
                    patch=im.crop((x,y,x+w,y+h))
                    # Encode coloured spans for sparse effects to keep decoded memory low on phones.
                    colors=patch.convert('RGBA').load()
                    lines=[]
                    for j in range(h):
                        i=0
                        while i<w:
                            p=colors[i,j]
                            if not p[3]:i+=1;continue
                            a=i;i+=1
                            while i<w and colors[i,j]==p:i+=1
                            lines.extend([a,j,i-a,(p[0]<<16)+(p[1]<<8)+p[2]])
                    track.append(lines)
        if len(track)!=len(timeline['frames']):raise ValueError('Incomplete FX')
        effects[name]=track
    data=dict(scene=timeline,actors=atlases,stages=stages,props=tracks,effects=effects)
    template=(Path(__file__).resolve().parents[1]/'assets'/'showcase.html').read_text(encoding='utf-8-sig')
    payload=json.dumps(data,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    if template.count('@@DATA@@')!=1:raise ValueError('Missing template')
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x',encoding='utf-8') as f:f.write(template.replace('@@DATA@@',payload))
    print('Offline scene',out.name,out.stat().st_size,'bytes')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('game',type=Path);ap.add_argument('out',type=Path)
    a=ap.parse_args(); build(a.game,a.out)
