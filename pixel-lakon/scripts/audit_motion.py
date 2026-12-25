"""Check bone lengths, visible acting, painted flight frames and world-space support."""
import argparse
import json
import math
from pathlib import Path

from PIL import Image

from check_contacts import inspect, read


def timeline(clip, pivot, left):
    """Use exported speed and every cel duration. Repeat loops to cover the seam."""
    frames = []
    ms = 0
    dx = (-1 if left else 1) * clip.get("speed", 0) / 1000
    for _ in range(2 if clip["loop"] else 1):
        for index, cel in enumerate(clip["frames"]):
            frames.append(dict(n=len(frames), clip=clip["name"], pose=index,
                               pivot=[pivot[0]+round(dx*ms, 6), pivot[1]]))
            ms += cel["ms"]
    return {"frames": frames}


def audit(source, model, out):
    data, joints = read(source/"design.json"), read(source/"poses.json")
    rules = read(model)["motion"]
    left = data["facing"] == "left"
    out.mkdir(parents=True, exist_ok=False)
    issues, contacts, lengths, flight = [], {}, {}, {}
    features = rules["features"]
    regions = [{} for _ in features]
    for c, clip in enumerate(data["clips"]):
        name = clip["name"]
        flight[name] = []
        for i, cel in enumerate(clip["frames"]):
            key = f"{name}_{i:02}"
            j = joints[key]
            for limb, bounds in rules["bones"].items():
                for depth in ("near", "far"):
                    chain = j[f"{limb}_{depth}"]
                    for n, (lo, hi) in enumerate(bounds):
                        length = math.dist(chain[n], chain[n+1])
                        lengths.setdefault(f"{limb}_{n}", []).append(length)
                        if not lo <= length <= hi:
                            issues.append(f"{key} {limb}_{depth}[{n}] {length:.2f}px")
            with Image.open(source/cel["file"]) as png:
                im = png.convert("RGBA")
            gap = data["pivot"][1] - im.getchannel("A").getbbox()[3]
            if gap < 0:
                issues.append(f"{key} below ground")
            if gap > 0:
                flight[name].append(i)
            for rule, variants in zip(features, regions):
                if rule["clip"] != name:
                    continue
                x, y = j[rule["anchor"]]
                l, t, r, b = rule["box"]
                if left:
                    l, r = 1-r, 1-l
                state = str(j[rule["track"]])
                pixels = im.crop((x+l, y+t, x+r, y+b)).tobytes()
                variants.setdefault(state, set()).add(pixels)
        if flight[name] != rules["flight"].get(name, []):
            issues.append(f"{name} flight {flight[name]}")
        path = out/f"timeline_{c}.json"
        path.write_text(json.dumps(timeline(clip, data["pivot"], left)), encoding="utf-8")
        result = inspect(source, path)
        contacts[name] = result
        if not result["comparedSpans"] or result["flagged"]:
            issues.append(f"{name} missing or sliding support")
    visible = {}
    for rule, variants in zip(features, regions):
        # A different label alone is insufficient: states must have disjoint
        # painted regions. Multiple gazes for one lid state are legitimate.
        key = rule["clip"] + "." + rule["track"]
        visible[key] = sorted(variants)
        count = sum(map(len, variants.values()))
        if len(variants) < rule["minVariants"] or len(set().union(*variants.values())) < count:
            issues.append(f"{key} missing or indistinguishable states")
    if not set(rules["flight"]).issubset(flight):
        issues.append("missing flight clip")
    report = dict(issues=issues, visibleStates=visible, airborne=flight, contacts=contacts,
                  boneChecks=sum(map(len, lengths.values())),
                  ranges={k: [min(v), max(v)] for k, v in lengths.items()})
    (out/"motion.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "model", "out"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    result = audit(args.source, args.model, args.out)
    print(result["boneChecks"], "segments;", result["visibleStates"], result["issues"])
    if result["issues"]:
        raise SystemExit(2)
