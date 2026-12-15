"""Measure horizontal and vertical drift during flat-footed support in a side view.
Usage: python check_contacts.py film/gambar film/game/panggung/adegan.json new.json
Inputs are authored joint coordinates, NOT automatic estimates from painted pixels.
"""
import argparse, json, math
from pathlib import Path

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def inspect(source,timeline,tolerance=0):
    if not (math.isfinite(tolerance) and tolerance>=0):raise ValueError('Bad tolerance')
    table=read(source/'poses.json')
    px,py=read(source/'design.json')['pivot']
    frames=read(timeline)['frames']
    spans=[]
    for limb in ('leg_far','leg_near'):
        points=[]
        def finish():
            if len(points)>1:
                xs=[q[1] for q in points];ys=[q[2] for q in points]
                dx,dy=max(xs)-min(xs),max(ys)-min(ys)
                spans.append(dict(limb=limb,start=points[0][0],end=points[-1][0],
                    x0=xs[0],y0=ys[0],driftX=dx,driftY=dy,
                    flagged=max(dx,dy)>tolerance))
            points.clear()
        for n,f in enumerate(frames):
            if f['n']!=n:raise ValueError('Use sequential frame indices starting at zero')
            key=f"{f['clip']}_{f['pose']:02d}"
            hip,knee,ankle,shoe=table[key][limb]
            # Use stage-space positions. Supply the camera offset if a camera moves.
            x,y=f['pivot']; cx,cy=f.get('camera',[0,0])
            if shoe=='flat' and not f.get('cut',False):
                points.append([n,x+cx+ankle[0]-px,y+cy+ankle[1]-py])
            else:finish()
        finish()
    flagged=sum(s['flagged'] for s in spans)
    return dict(method='fixed ankle offset while shoe == flat, per contiguous span of at least two samples',
        tolerancePx=tolerance,frameCount=len(frames),comparedSpans=len(spans),flagged=flagged,
        peakDriftPx=max((max(q['driftX'],q['driftY']) for q in spans),default=None),
        note='Check drawn soles, rolls, toe-off, single-frame contacts and the loop seam visually.',
        spans=spans)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('timeline',type=Path)
    p.add_argument('out',type=Path);p.add_argument('--tolerance',type=float,default=0)
    a=p.parse_args()
    report=inspect(a.source,a.timeline,a.tolerance)
    a.out.parent.mkdir(exist_ok=True,parents=True)
    with a.out.open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(report['comparedSpans'],'flat support spans,',report['flagged'],'flagged, peak drift',report['peakDriftPx'])
    if not report['comparedSpans']:print('No multi-frame flat support. Review manually.')
