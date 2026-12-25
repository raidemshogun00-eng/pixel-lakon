"""Run from the repository root: python -m unittest discover -s tests."""
from pathlib import Path
import json
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]/"pixel-lakon"
sys.path[:0] = [str(ROOT/"assets"), str(ROOT/"scripts")]
import audit
import audit_motion
import sekar
import sekar_study


class SekarTests(unittest.TestCase):
    def test_both_sides_and_pack(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)/"study"
            sekar_study.build(dest)
            for side in ("right", "left"):
                report = audit.read(dest/"summary.json")[side]
                self.assertEqual(report["frames"], 72)
                self.assertEqual(report["landmarks"], 72*7)
                self.assertEqual(report["bones"], 72*8)
                self.assertEqual(report["maxFlatDriftPx"], 0)
                self.assertEqual(report["atlas"], "passed")
                self.assertEqual(report["editor"], "not_run")
            with self.assertRaises(FileExistsError):
                sekar_study.build(dest)
            with Image.open(dest/"acting.gif") as gif:
                self.assertEqual(gif.n_frames, 36)
            self.assertNotIn("/*PACK*/null", (dest/"index.html").read_text(encoding="utf-8"))

    def test_view_specific_design_and_repeatable_pixels(self):
        for name, clip in sekar.CLIPS.items():
            for frame in range(len(clip.ms)):
                a, ja = sekar.draw(name, frame)
                b, jb = sekar.draw(name, frame, True)
                self.assertEqual(a.tobytes(), sekar.draw(name, frame)[0].tobytes())
                self.assertNotEqual(a.tobytes(), b.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes())
                self.assertEqual(ja["head"][0] + jb["head"][0], a.width-1)

    def test_motion_audit_rejects_bad_performance(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp)/"source"
            data = sekar.build(source)
            clips = {c["name"]: c for c in data["clips"]}
            clips["walk"]["speed"] = 0
            (source/"design.json").write_text(json.dumps(data), encoding="utf-8")
            poses = audit.read(source/"poses.json")
            poses["idle_00"]["arm_near"][1][0] += 20
            (source/"poses.json").write_text(json.dumps(poses), encoding="utf-8")
            # Remove the painted blink while keeping the "closed" label.
            frame = clips["idle"]["frames"]
            with Image.open(source/frame[0]["file"]) as im:
                x,y = poses["idle_00"]["head"]
                open_eye = im.crop((x-2,y+16,x+6,y+21))
            path = source/frame[9]["file"]
            with Image.open(path) as im:
                cel = im.copy()
            x,y = poses["idle_09"]["head"]
            cel.paste(open_eye, (x-2,y+16))
            cel.save(path)
            result = audit_motion.audit(source, sekar.MODEL, Path(tmp)/"qa")
            for problem in ("walk missing or sliding", "idle_00 arm_near", "idle.lid missing"):
                self.assertTrue(any(problem in issue for issue in result["issues"]), problem)
