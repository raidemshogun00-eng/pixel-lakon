"""Build and verify both Sekar packs. Open the resulting index.html for review."""
import argparse
import base64
import json
from pathlib import Path
import shutil
import sys

from PIL import Image, ImageDraw

import audit
import audit_motion
import engine_check
import export_sprites

ASSETS = Path(__file__).resolve().parents[1]/"assets"
sys.path.insert(0, str(ASSETS))
import sekar


def previews(source, dest):
    data = audit.read(source/"design.json")
    poses = audit.read(source/"poses.json")
    times, images = [], []
    strip = Image.new("RGB", (120*len(data["clips"]), 160), "#fff2d9")
    for r, clip in enumerate(data["clips"]):
        name = clip["name"]
        sample = {"idle":0, "talk":5, "surprise":4, "walk":0, "run":11, "jump":6}[name]
        for i, cel in enumerate(clip["frames"]):
            with Image.open(source/cel["file"]) as f:
                im = f.convert("RGBA")
            if i == sample:
                rect = (14,0,134,160)
                if r % 2:
                    strip.paste("#c6dcd1", (120*r,0,120*r+120,160))
                strip.paste(im.crop(rect), (r*120,0), im.crop(rect))
            if name not in ("talk", "surprise", "jump"):
                continue
            # Zoom the production pixels, not a separately drawn portrait.
            stage = Image.new("RGB", (240,160), "#f9ebd1")
            pen = ImageDraw.Draw(stage)
            pen.rectangle((120,0,239,159), fill="#99beb3")
            pen.line((0,150,119,150), fill="#dbb98f")
            pen.ellipse((30,148,92,152), fill="#c59471")
            stage.paste(im, (-20,0), im)
            x, y = poses[f"{name}_{i:02}"]["head"]
            portrait = im.crop((x-30, y-17, x+30, y+63))
            portrait = portrait.resize((120,160), Image.Resampling.NEAREST)
            stage.paste(portrait, (120,0), portrait)
            images.append(stage.resize((720,480), Image.Resampling.NEAREST))
            times.append(cel["ms"])
    strip.save(dest/"poses-1x.png")
    strip.resize((strip.width*2,320), Image.Resampling.NEAREST).save(dest/"poses.png")
    images[0].save(dest/"acting.gif", save_all=True, append_images=images[1:],
                   loop=0, duration=times, optimize=False, disposal=2)


def build(dest):
    dest.mkdir(parents=True, exist_ok=False)
    viewer, summary = {}, {}
    for side in ("right", "left"):
        source, pack, qa = (dest/k/side for k in ("source", "game", "qa"))
        data = sekar.build(source, left=side == "left")
        model = audit.check(source, sekar.MODEL, qa/"identity")
        motion = audit_motion.audit(source, sekar.MODEL, qa/"action")
        if model["status"] != "clean" or motion["issues"]:
            raise ValueError((side, model["before"]["issues"][:10], motion["issues"]))
        pack.mkdir(parents=True)
        result = export_sprites.save_pack(source/"design.json", pack, 3)
        atlas_path = pack/(data["id"]+".json")
        status = engine_check.run(atlas_path, qa/"atlas")
        if result["warnings"]:
            raise ValueError(result["warnings"])
        spans = list(motion["contacts"].values())
        summary[side] = dict(frames=result["frames"], landmarks=model["before"]["landmarkChecks"],
                             bones=motion["boneChecks"], spans=sum(s["comparedSpans"] for s in spans),
                             maxFlatDriftPx=max(s["peakDriftPx"] for s in spans),
                             atlas=status["dataCheck"], editor=status["editorProbe"])
        png = (pack/(data["id"]+".png")).read_bytes()
        viewer[side] = dict(png=base64.b64encode(png).decode("ascii"), atlas=audit.read(atlas_path),
                            poses=audit.read(source/"poses.json"))
    export_sprites.write_json(dest/"summary.json", summary)
    shutil.copyfile(sekar.MODEL, dest/"source/sekar.json")
    shutil.copyfile(ASSETS.parent/"references/ekspresi.md", dest/"README.md")
    template = (ASSETS/"sekar_study.html").read_text(encoding="utf-8")
    packed = json.dumps(viewer, separators=(",", ":")).replace("<", "\\u003c")
    (dest/"index.html").write_text(template.replace("/*PACK*/null", packed), encoding="utf-8")
    previews(dest/"source/right", dest)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="a new output folder")
    build(parser.parse_args().destination)
