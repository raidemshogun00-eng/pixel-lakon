"""Verify a Pixel Lakon atlas. Optionally run a disposable engine import probe.
python engine_check.py pack/raras.json NEW_DIR [--engine unity|godot --exe PATH]
"""
import argparse,json,subprocess,shutil
from pathlib import Path
from PIL import Image

ASSETS=Path(__file__).resolve().parents[1]/'assets'
def check(ok,msg):
    if not ok:raise ValueError(msg)

def verify(path):
    data=json.loads(path.read_text(encoding='utf-8-sig'))
    m,fr=data['meta'],data['frames']
    png=(path.parent/m['image']).resolve()
    check(png.parent==path.parent.resolve() and png.suffix.lower()=='.png','Expected an adjacent PNG')
    sheet=Image.open(png).convert('RGBA');w,h=sheet.size
    rows_from_bottom=sheet.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    check(m['size']==dict(w=w,h=h),'Sheet size mismatch')
    cw,ch=m['cell']['w'],m['cell']['h'];px,py=m['pivot']['x'],m['pivot']['y']
    check(0<=px<=cw and 0<=py<=ch and min(cw,ch)>0,'Pivot outside cell')
    names={};used=set();next_index=0
    for tag in m['frameTags']:
        name=tag['name']
        check(name not in names and next_index==tag['from'] and tag['from']<=tag['to']<len(fr),'Invalid tag')
        total=0
        for i in range(tag['from'],tag['to']+1):
            elem=fr[i];r=elem['frame'];x,y=r['x'],r['y']
            check((x,y) not in used and r['w']==cw and r['h']==ch and x%cw==0 and y%ch==0,'Rect overlap or alignment')
            check(0<=x<=w-cw and 0<=y<=h-ch and not elem.get('trimmed') and not elem.get('rotated'),'Bounds or trim')
            used.add((x,y))
            unity_y=h-y-ch
            bottom_cell=rows_from_bottom.crop((x,unity_y,x+cw,unity_y+ch))
            top_cell=sheet.crop((x,y,x+cw,y+ch))
            check(bottom_cell.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()==top_cell.tobytes(),'Y-axis mismatch')
            check(sheet.crop((x,y,x+cw,y+ch)).getchannel('A').getbbox(),'Empty cel')
            check(elem['duration']>0,'Zero duration')
            total+=elem['duration']
        names[name]=total;next_index=tag['to']+1
    check(names and next_index==len(fr),'Unmapped records')
    return png,dict(dataCheck='passed',frames=len(fr),clipsMs=names,godotOffset=[-px,-py],
        unityPivot=[px/cw,1-py/ch],size=[w,h],editorProbe='not_run')

def prepare(atlas,png,root,engine):
    if engine=='unity':
        for p in ('Assets/Editor','Packages','ProjectSettings'):(root/p).mkdir(parents=True,exist_ok=True)
        (root/'Packages/manifest.json').write_text('{"dependencies":{"com.unity.modules.imageconversion":"1.0.0","com.unity.modules.jsonserialize":"1.0.0"}}')
        shutil.copyfile(ASSETS/'LakonCheck.cs',root/'Assets/Editor/LakonCheck.cs')
        shutil.copyfile(ASSETS/'PixelLakonPlayer.cs',root/'Assets/PixelLakonPlayer.cs')
        shutil.copyfile(atlas,root/'probe.json');shutil.copyfile(png,root/'probe.png')
        return [['-batchmode','-nographics','-quit','-projectPath',str(root),'-logFile',str(root/'unity.log'),'-executeMethod','LakonCheck.Run']]
    (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Lakon check"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
    shutil.copyfile(ASSETS/'pixel_lakon.gd',root/'pixel_lakon.gd')
    shutil.copyfile(atlas,root/'probe.json');shutil.copyfile(png,root/png.name)
    (root/'check.gd').write_text('''extends SceneTree
func _initialize():
    call_deferred("test_atlas")

func test_atlas():
    var actor = load("res://pixel_lakon.gd").new()
    actor.atlas_file = "res://probe.json"
    get_root().add_child(actor)
    var data = JSON.parse_string(FileAccess.get_file_as_string(actor.atlas_file))
    var sf = actor.sprite_frames
    for tag in data.meta.frameTags:
        var key = tag.name
        if not sf.has_animation(key) or sf.get_frame_count(key) != int(tag.to - tag.from + 1):
            quit(2)
            return
        actor.play(key)
        for i in range(sf.get_frame_count(key)):
            var frame = data.frames[int(tag.from) + i]
            var tex = sf.get_frame_texture(key, i)
            if tex == null or tex.get_width() != int(frame.frame.w) or abs(sf.get_frame_duration(key, i)*10 - frame.duration)>0.01:
                quit(3)
                return
    var f = FileAccess.open("res://passed.txt",FileAccess.WRITE)
    f.store_string(str(data.frames.size()) + " sprites, " + str(data.meta.frameTags.size()) + " clips")
    f.close()
    quit(0)
''',encoding='utf-8')
    return [['--headless','--path',str(root),'--import'],['--headless','--path',str(root),'--script','res://check.gd']]

def run(path,dest,engine=None,exe=None):
    png,out=verify(path);root=dest.resolve()
    root.mkdir(parents=True,exist_ok=False)
    if engine:
        cmds=prepare(path,png,root,engine)
        out.update(engine=engine,editorProbe='prepared')
        if exe:
            out['editorProbe']='blocked_or_failed'
            with (root/'console.log').open('wb') as log:
                try:
                    for args in cmds:
                        result=subprocess.run([str(exe.resolve()),*args],cwd=root,stdout=log,stderr=subprocess.STDOUT,timeout=150)
                        out['exitCode']=result.returncode
                        if result.returncode!=0:break
                    else:
                        if (root/'passed.txt').exists():
                            out.update(editorProbe='passed',message=(root/'passed.txt').read_text(encoding='utf-8-sig'))
                except (OSError,subprocess.TimeoutExpired) as err:out['error']=type(err).__name__
    (root/'status.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    return out

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('atlas',type=Path);ap.add_argument('dest',type=Path)
    ap.add_argument('--engine',choices=['unity','godot']);ap.add_argument('--exe',type=Path)
    args=ap.parse_args()
    if args.exe and not args.engine:ap.error('Specify --engine with --exe')
    result=run(args.atlas,args.dest,args.engine,args.exe)
    print(result)
    if args.exe and result['editorProbe']!='passed':raise SystemExit(2)
