"""Draw Sekar from pose keys and native-grid artwork. Python 3.10+ and Pillow."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageColor

from pixel_grid import Grid, edge
from sekar_motion import CLIPS, pose

MODEL = Path(__file__).with_suffix(".json")
BOOK = json.loads(MODEL.read_text(encoding="utf-8"))
KEYS = "Dnpql" "sabcef" "vuoyYLH" "dtTgGM" "rROP" "kwWX"
INK = dict(zip(KEYS, map(ImageColor.getrgb, BOOK["palette"]), strict=True))
FAR_KEYS = "DDnpq" "rsabce" "rvuoyYL" "DdtTgG" "srRO" "pkwW"
FAR = {k: INK[v] for k, v in zip(KEYS, FAR_KEYS, strict=True)}


def ponytail(a, j):
    z = a.at(j["head"])
    # The root follows the cranium; the free lock reverses later than the tip.
    swing, tip = j["tail"], j["flutter"]
    run, walk = j["running"], j["profile"]
    x = -34 - (21 if run else 7 if walk else 0) - tip
    y = (18 if run else 36 if walk else 46) - swing
    a1 = (-21, 4 - swing // 2)
    a2 = (x + 10, y // 2 - 2)
    z.poly("D", (-9, 9), (-13, 1), (-18, -2), (-24, -2), (-30, 1), (x+3, y//2-6),
           (x+1, y-8), (x-4, y-4), (x-9, y-5), (x-6, y), (x, y+2), (x+6, y),
           (x+12, y-6), (x+10, y-1), (x+16, y-7), (-16, 14), (-11, 13))
    z.poly("n", (-10, 7), (-17, 0), (-23, -1), (-29, 2), (x+4, y//2-5),
           (x+2, y-8), (x-3, y-3), (x-7, y-4), (x-4, y), (x+2, y),
           (x+10, y-6), (x+13, y-12), (x+13, y-6), (-17, 11))
    z.poly("p", (-13, 6), (-19, 0), (-25, 1), (x+5, y//2-4), (x+4, y-9),
           (x, y-3), (x+5, y-7), a2, (-20, 6))
    z.line("q", (-16, 3), (-21, 1), (-25, 2), (x+6, y//2-3))
    z.line("l", (-23, 2), (-26, 3))
    z.line("D", (-16, 9), (-22, 10), (x+11, y//2+2), (x+9, y-9))
    z.line("q", (x+3, y-8), (x, y-4), (x-4, y-3))
    z.line("n", a1, (-26, 6), (x+8, y//2-1))
    z.line("D", (-18, 0), (-23, -4), (-28, -4), (-31, -2))
    if run:
        # A delayed second wave at the base of the flying locks.
        z.poly("D", (-17, 1), (-23, -3), (-28,-3), (-36, -tip), (-43, 2-tip),
               (-48,-tip), (-44,5-tip), (-38,8-tip), (-27,4), (-23,5))
        z.poly("n", (-19,2), (-25,-2), (-29,-1), (-39,4-tip), (-45,3-tip),
               (-38,7), (-26,6))
        z.line("p", (-22,2), (-29,1), (-40,6-tip), (-46,5-tip))
        z.line("q", (-25,1), (-29,1), (-33,3))
        z.line("D", (-27,10), (-34,14-tip), (-40,15-tip), (x+5,y), (x-2,y+3))
        z.line("n", (-32,10), (-40,14-tip), (x+6,y-1), (x+2,y))
    else:
        z.line("D", (x+5,y//2-6), (x+1,y//2), (x-2,y-13), (x-1,y-9))
        z.line("p", (x+5,y//2-4), (x+1,y-14), (x+1,y-11))
        z.line("n", (x+12,y-14), (x+10,y-6), (x+5,y+2), (x+1,y+4))
        z.line("p", (x+11,y-18), (x+8,y-10), (x+4,y-7))
    z.poly("r", (-14, 3), (-18, 8), (-22-tip, 14), (-27-tip, 16), (-21-tip, 16),
           (-20-tip, 20), (-15, 15), (-12, 7))
    z.line("O", (-14, 6), (-18, 13), (-22-tip, 15))
    z.stamp(-20, -5, "...rrr.....", "..rROPr....", "..rROOPr.rr", "..rROOORrOr",
            ".rrRRRORRPr", "rPPOORRORRr", "rOORRRORrr.", ".rrrrrRRr..", "....rROr...")


def expression(z, j, left):
    # Eye designs change with projection, expression and lids. The gaze
    # moves only iris/highlight pixels, preserving both eyelid contours.
    profile = j["profile"]
    x = 6 if profile else -1
    high = j["brow"] == "high"
    b = 12 if high else 13
    if j["brow"] == "focus":
        z.line("D", (x-1, 12), (x+3, 13), (x+6, 15))
        z.line("n", (x, 13), (x+4, 14))
    else:
        z.line("n", (x-1, b+1), (x+1, b), (x+4, b), (x+6, b+1))
        z.line("s", (x+1, b+1), (x+4, b+1))
        if not profile:
            z.line("n", (10, b+1), (12, b), (14, b))
    if j["lid"] == 2:
        z.stamp(x-1, 18, "D.....c", ".DD...n", "...DDD.")
        if not profile:
            z.stamp(10, 19, "n..D", ".DD.")
    elif j["lid"] == 1:
        z.stamp(x-1, 17, "bcccccb.", "nDDDDDDn", ".cWnDnw.", "...aba..")
        if not profile:
            z.stamp(10, 18, "nDDD", "wDDc")
    else:
        if high:
            z.stamp(x-1, 15, "..nDDDD.", "DDWnnDDn", ".DWXDDrW", ".XWnDDsW",
                    ".WWsrsbW", "..wwaaw.", "...ccc..")
        elif j["gaze"]:
            z.stamp(x-1, 16, "..nDDDD.", "DDWWDDDn", ".DWWXDDr", ".cWWnDsw", "..cwsab.")
        else:
            z.stamp(x-1, 16, "..nDDDD.", "DDWDDDDn", ".DWXDDsW", ".cWnDsbw", "..cwaab.")
        if not profile:
            z.stamp(10, 15 if high else 16, ".nDDD", "wWDDn", "WXDDc", "WnDs.", ".ba..")
    if not left:
        z.stamp(x, 22, "s")
    z.stamp(0, 23, "bb")
    z.stamp(3, 22, "ebeb")
    if profile:
        z.stamp(14, 21, "ee.", "cfe", "ba.")
    else:
        z.stamp(8, 21, "e.", "cf", "ba")
    mx = 9 if profile else 5
    lips = {
        "smile": ("s.....a", ".sssaa.", "..cee.."),
        "line": (".asssa.", "...c..."),
        "breath": (".sssa.", "..bf.."),
        "ee": ("asssssa", ".XWWWW.", ".asssa.", "..cee.."),
        "oh": ("..ssa..", ".srrs..", ".sROs..", "..aa..."),
        "ah": ("asssssa", ".WWWXs.", ".srrrs.", ".sOOPa.", "..aaa.."),
    }
    z.stamp(mx, 25, *lips[j["mouth"]])


def head(a, j, left):
    z = a.at(j["head"])
    # Hair shell and jaw are separate so the same speaker can turn into profile.
    z.poly("D", (-15, 8), (-11, 3), (-5, 0), (5, 0), (12, 3), (16, 9),
           (16, 16), (14, 21), (8, 25), (-3, 28), (-9, 27), (-14, 24), (-17, 16))
    z.poly("n", (-16, 12), (-13, 6), (-6, 2), (5, 1), (12, 4), (15, 9),
           (15, 16), (4, 22), (-7, 26), (-13, 22))
    z.poly("s", (-9, 16), (3, 6), (14, 11), (15, 15), (15, 24),
           (13, 28), (9, 31), (4, 31), (-4, 27), (-6, 24), (-9, 23))
    z.poly("b", (-8, 16), (4, 7), (14, 12), (14, 24), (12, 28), (9, 30),
           (4, 30), (-4, 26), (-6, 23))
    z.poly("c", (-4, 17), (6, 9), (14, 13), (14, 25), (9, 30), (5, 30), (-3, 25))
    z.poly("e", (-2, 16), (6, 10), (11, 14), (12, 21), (11, 24), (6, 27),
           (2, 25), (1, 21), (-3, 20))
    z.line("e", (6, 29), (9, 29), (12, 27))
    z.stamp(-11, 17, ".saaas.", "abcccb.", "sceeaba", "scbaaca", ".abccs.", "..sss..")
    z.stamp(-9, 22, ".u.", "yYy", "yHY", ".o.")
    # Painted parting, fringe and bands of reflected sky.
    z.poly("D", (-14, 10), (-10, 6), (6, 3), (14, 7), (17, 12), (17, 16),
           (14, 14), (9, 9), (6, 8), (1, 14), (2, 11), (-4, 16), (-5, 21),
           (-7, 16), (-10, 17), (-13, 15))
    z.poly("n", (-15, 11), (-10, 5), (-4, 2), (6, 1), (13, 6), (16, 13),
           (9, 7), (5, 7), (0, 11), (-6, 15), (-12, 15))
    z.poly("p", (-15, 10), (-10, 4), (-4, 1), (4, 0), (10, 3), (14, 8),
           (7, 5), (4, 6), (-2, 10), (1, 6), (-7, 11), (-5, 7), (-12, 12))
    z.line("q", (-14, 9), (-8, 4), (-3, 2), (3, 1))
    z.line("q", (-7, 7), (0, 3), (5, 3), (8, 5))
    z.line("l", (-5, 5), (-2, 4))
    z.stamp(0, 0, "p", "....q", ".....qq", ".......q")
    z.line("n", (2, 3), (-4, 6), (-7, 9))
    z.line("p", (6, 6), (7, 9), (8, 10))
    z.line("n", (10, 7), (14, 11), (17, 13), (18, 16))
    z.line("p", (11, 6), (15, 9), (17, 11))
    z.line("n", (-5, 19), (-4, 24), (-2, 27), (-2, 29))
    z.line("p", (-14, 15), (-13, 19), (-10, 23))
    if j["profile"]:
        z.poly("n", (-9, 13), (4, 8), (2, 17), (0, 20), (0, 16), (-4, 23), (-5, 16))
        z.line("p", (2, 10), (-1, 15), (-4, 17))
    if left:
        z.poly("n", (-14, 12), (-5, 6), (2, 5), (-6, 15), (-5, 20), (-4, 23),
               (-7, 20), (-8, 14), (-11, 16))
        z.line("p", (-12, 13), (-9, 10), (-4, 8), (-8, 12), (-8, 16))
        z.line("q", (-11, 11), (-7, 8), (-4, 7))
        z.line("D", (-6, 17), (-5, 22), (-3, 25))
    else:
        z.stamp(-15, 7, "....WW.....", "...WXXW....", "...WXXW..W.", ".WWWXXWWXXW",
                "WXXXWLYXXW.", ".WXXLYLWW..", "..wWYowXW..", "..WXXwWXXW.", ".WXXW.wXXW.",
                "..WW...ww..")
    expression(z, j, left)


def shoe(a, ankle, style):
    """Six toe pitches plus a heel strike; boot and sole rotate around the ankle."""
    z = a.at(ankle)
    if style == "flat":
        z.stamp(-5,-6,
                ".......rrr.........", ".rrrrrrRPOrr.......", "rRPPPORORORr.......",
                "rROOOOORWWROr......", "rROWWOORRRWWRr.....", "rOWXWOOORRROWWr....",
                "rROWWOOOORRRROWWrr.", "rRROOOOOOOORRRWWWXr", "rRRRROOOOOOORWXXXXW",
                "rwwwwwwwwwwwwwwwwWw", "kwwWWWWWWWWWWWWWWwk", "kwwwwWWWwwwwwwwwwkd",
                ".ddddddddddddddddd.")
        return
    heel, toe, end, drop = {
        "heel": (-5, 13, 6, 3),
        "lift": (-5, 12, 4, 8), "roll": (-6, 9, 1, 12),
        "toe": (-6, 5, 0, 14), "drop": (-6, 2, -2, 15), "back": (-6, -1, -3, 15),
    }[style]
    steep = style in ("toe", "back", "drop")
    u, v = (heel, end), (toe, drop)
    z.poly("r", (-5, -6), (3, -5), (4, -2), edge(u, v, .87, 6),
           edge(u, v, 1, 3), v, u, (-5, -2))
    z.poly("R", (-4, -5), (3, -4), (3, -1), edge(u, v, .87, 5),
           edge(u, v, 1, 2), edge(u, v, 0, 1))
    z.band("O", u, v, (.08, 3, 6), (.4, 3, 7), (.8, 3, 5))
    z.band("d", u, v, (0, 0, 2), (1, 0, 2))
    z.band("w", u, v, (0, 1, 2), (1, 1, 2))
    z.band("W", u, v, (.15, 1, 2), (.88, 1, 2), (1, 1, 2))
    z.line("d", u, v)
    z.line("W", edge(u,v,.08,1), edge(u,v,1,1))
    z.line("w", edge(u,v,.06,2), edge(u,v,1,2))
    z.line("P", (-4, -4), (2, -4))
    z.stamp(-2, -1, ".OOO", "POOO", ".OO.")
    z.stamp(-3, -2, ".W.", "WXW", ".W.")
    for f in (.5, .68):
        z.line("X", edge(u, v, f-.06, 5), edge(u, v, f+.04, 7 if steep else 6))
    z.band("W", u, v, (.76, 3, 4), (.87, 3, 5), (1, 2, 3))
    z.line("X", edge(u,v,.84,5), edge(u,v,.96,4))


def leg(a, chain, pocket):
    h, k, b, style = chain
    # Loose twill with a tapered shin. The tucks are anchored at the knee
    # and the rolled cuff, so a knee bend changes the exposed fabric.
    a.band("s", k, b, (.48, -4, 4), (1, -3, 3))
    a.band("c", k, b, (.6, -2, 3), (.93, -1, 2))
    a.band("d", h, k, (-.2, -7, 6), (.3, -10, 10), (.78, -8, 9), (1.08, -7, 6))
    a.band("T", h, k, (-.15, -6, 6), (.3, -9, 9), (.8, -7, 8), (1, -6, 6))
    a.band("g", h, k, (.1, -5, 6), (.5, -4, 8), (.95, 2, 6))
    a.band("G", h, k, (.15, 4, 6), (.5, 6, 7), (.77, 6, 7))
    a.band("t", h, k, (.15, -8, -5), (.65, -7, -4), (.94, -5, 1))
    a.band("d", k, b, (-.09, -7, 6), (.22, -8, 7), (.47, -7, 6), (.72, -5, 5))
    a.band("T", k, b, (-.06, -6, 6), (.25, -7, 6), (.45, -6, 5), (.7, -4, 4))
    a.band("g", k, b, (-.05, -3, 3), (.21, -1, 5), (.5, -2, 3), (.65, 1, 4))
    a.band("G", k, b, (.09, 2, 5), (.17, 4, 5), (.37, 3, 4))
    a.band("t", k, b, (.16, -7, -6), (.33, -5, 1), (.38, -6, -2), (.62, -4, -3))
    a.line("t", edge(h,k,.75,-6), edge(k,b,.06,3), edge(k,b,.09,4))
    a.line("G", edge(h,k,.81,1), edge(h,k,.92,6))
    a.line("g", k, edge(k,b,.09,1))
    if pocket:
        a.band("t", h, k, (.31, -8, 2), (.68, -7, 2))
        a.band("T", h, k, (.36, -7, 1), (.63, -6, 1))
        a.band("G", h, k, (.31, -8, 2), (.39, -8, 2))
        a.line("g", edge(h,k,.47,-6), edge(h,k,.59,-6), edge(h,k,.59,0))
        a.line("M", edge(h,k,.35,-3), edge(h,k,.35,-2))
    a.band("d", k, b, (.57, -6, 6), (.76, -5, 5))
    a.band("G", k, b, (.6, -5, 5), (.71, -5, 5))
    a.band("M", k, b, (.6, 0, 5), (.65, -2, 5))
    a.line("g", edge(k,b,.64,-5), edge(k,b,.64,-3))
    shoe(a, b, style)


def jacket(a, j, left):
    chest = j["chest"]
    hips = j["hips"]
    x, y = hips
    p = a.at(hips)
    running, profile = j["running"], j["profile"]
    flare = (6 if running else 2 if profile else 0) + j["flutter"] // 2
    # Waistband and seam. The center seam turns with the hips.
    mid = 8 if profile else 4
    p.poly("d", (-13,-9), (11,-10), (13,4), (mid,9), (-12,5))
    p.poly("T", (-12,-8), (11,-8), (12,4), (mid,8), (-11,5))
    p.poly("g", (mid,-7), (11,-7), (11,3), (mid+1,6))
    p.line("t", (mid,6), (mid,-5), (mid+1,-5))
    p.line("G", (mid+2,-4), (mid+2,1))
    p.poly("v", (-13,-5), (11,-8), (11,-4), (-13,0))
    p.line("a", (-12,-3), (10,-6))
    p.stamp(mid-1,-7,"uuuu","uYYu","uLLu","uuuu")
    # Undershirt with a curved neckline, folds over the ribcage.
    c = a.at(chest)
    dx, dy = x-chest[0], y-chest[1]-8
    seam = 5 if profile else 0
    c.poly("v", (-10,0), (-3,-3), (6,-3), (12,0), (15,10), (dx+12,dy),
           (dx+3,dy+2), (dx-12,dy), (-13,5))
    c.poly("w", (-6,2), (8,0), (13,10), (dx+10,dy), (dx,dy), (-7,17))
    c.poly("W", (-5,0), (8,0), (13,10), (12,14), (dx+3,dy), (dx-3,dy-3))
    c.poly("X", (-3,0), (7,1), (11,9), (4,12), (0,11))
    c.line("w", (5,15), (12,12))
    c.line("w", (dx+1,dy-5), (dx+6,dy-4), (dx+9,dy-6))
    c.line("X", (dx+3,dy-1), (dx+8,dy-3))
    # Far lapel and folded hood.
    c.poly("v", (4,-5), (10,-4), (15,2), (16,14), (dx+16,dy+3), (dx+10,dy+2),
           (12,15), (10,6))
    c.poly("y", (6,-4), (10,-2), (14,2), (15,11), (dx+14,dy+2), (dx+11,dy+1),
           (13,13), (10,4))
    c.line("Y", (7,-3), (12,2), (14,10), (dx+12,dy))
    c.line("L", (8,-3), (12,2))
    c.line("o", (14,15), (dx+13,dy-4), (dx+14,dy-2))
    # The near hem swings out further at speed.
    back = dx-14-flare
    front = dx+seam-1
    c.poly("v", (-4,-4), (-13,0), (-16,10), (back,dy-1), (back+3,dy+2),
           (front,dy+3), (seam+1,13), (seam-1,4))
    c.poly("o", (-5,-3), (-12,1), (-13,9), (back+1,dy-2), (back+3,dy+1),
           (front-1,dy+2), (seam,12), (seam-2,5))
    c.poly("y", (-5,-2), (-11,2), (-10,15), (back+4,dy), (front-2,dy+1), (seam,13), (seam-2,4))
    c.poly("Y", (-8,1), (-4,0), (seam-2,7), (seam-1,15), (front-2,dy-1),
           (back+8,dy-2), (-7,16))
    c.line("L", (seam-1,6), (seam,12), (front-1,dy+1))
    c.line("u", (seam,6), (seam+1,13), (front,dy+2))
    c.line("o", (back+2,dy-2), (front-2,dy))
    c.line("L", (back+4,dy-1), (front-2,dy+1))
    c.line("u", (front-9,dy-5), (front-5,dy-9))
    c.line("L", (front-9,dy-6), (front-5,dy-10))
    c.stamp(front-1,dy-2,"Lu","Hy","uo")
    c.poly("v", (-5,-6), (-13,-6), (-17,-3), (-18,4), (-13,7), (-9,3), (seam,5))
    c.poly("o", (-6,-5), (-13,-5), (-16,-2), (-17,3), (-13,5), (-10,1), (seam-1,4))
    c.poly("Y", (-6,-5), (-13,-4), (-16,-2), (-12,0), (-7,0), (seam,4))
    c.line("L", (-15,-2), (-11,-3), (-5,-2), (seam-1,3))
    c.line("u", (-13,0), (-8,0), (seam,5))
    # Neck and collar connect at separate anchors even when the head recoils.
    h = (j["head"][0], j["head"][1]+24)
    neck = (chest[0]+2, chest[1]+2)
    a.band("s", h, neck, (0,-6,5), (.72,-5,4), (1,-4,4))
    a.band("b", h, neck, (.45,-4,3), (.85,-4,3), (1,-3,4))
    a.band("c", h, neck, (.7,-1,3), (1,1,3))
    c.line("w", (-3,1), (1,4), (6,4), (8,2))
    c.line("X", (-2,3), (1,5), (6,5), (8,3))
    if not left:
        p.stamp(-16, -5 + j["flutter"]//2,
                "....vvvvvvvvvv.", "..vvabbbaaaasv.", ".vabbccccbbbasv",
                ".vbbbbbbbbbaasv", "vabbbbaaaaaasv.", "vaaaaasuuussav.",
                "vassssuYLusav..", "vsaaaaoyYuaav..", "vaabbauuuaasv..",
                "vabbbbbbaaasv..", "vabbbbbaaasv...", ".vbaaaaaassv...",
                ".vssssssssv....", "..vvvvvvvv.....")
    else:
        p.line("g", (-10,-1), (-9,3), (-6,6))
        p.line("G", (-8,0), (-7,3))


def fingers(z, hand, side):
    if hand == "palm":
        z.stamp(-1,-5, "...ab........", "...bc...aa.a.", "....cea.cecb.",
                "..abceeeffea.", ".bceeeeeeeb..", "abcccccbbba..", "bbccbbbaa....",
                ".baaaaa......", "..ss.........")
    elif hand == "open":
        z.stamp(-3,-10, ".....a...", "...baeb..", ".b.ceceba", ".cecececb",
                ".cececec.", "..ceeeec.", "b.ceeeec.", "bceeeecb.", ".bcccccb.",
                "..bcccb..", "..abbba..", "...aaa...")
    elif hand == "fist":
        z.stamp(-3,-5 if side>0 else -2, "..aaaab.", ".bceeeeb", "abecbcba", "acccaaab",
                "bceebccb", ".baaaccb", ".bbbaaa.", "..saaa..")
    elif side > 0:
        z.stamp(-2,-1, ".abcb...", "abcecb..", "bbceeea.", ".bcbcea.", "..cceccb", "..acbcbc",
                "..ab.ab.", "...a....")
    elif side < 0:
        z.stamp(-5,-1, "...abbca", "..abccca", ".abcecb.", ".bccccb.", "abccbc..", "abcaba..",
                ".bb.a...", ".a......")
    else:
        z.stamp(-3,-1, ".abccba.", ".bceccb.", "abceeec.", "abcecceb", "abcbcb.b", ".acbcb..",
                ".abcb...", "..aa....")


def arm(a, chain, hand):
    s, e, w = chain
    a.band("s", e,w, (-.12,-4,4), (.38,-4,4), (.97,-3,3))
    a.band("b", e,w, (0,-3,3), (.35,-3,3), (1,-2,2))
    a.band("c", e,w, (0,-1,3), (.27,-2,3), (.85,-1,2), (1,0,2))
    a.band("e", e,w, (.11,1,3), (.4,1,2), (.78,1,2))
    a.band("v", s,e, (-.16,-5,4), (.13,-7,7), (.75,-7,6), (1.01,-6,6))
    a.band("o", s,e, (-.16,-4,4), (.2,-6,6), (.6,-6,5), (.95,-5,5))
    a.band("y", s,e, (-.1,-4,3), (.2,-5,6), (.57,-4,5), (.8,-2,4))
    a.band("Y", s,e, (0,-4,3), (.33,-4,5), (.6,-1,2), (.8,1,4))
    a.line("L", edge(s,e,.04,-4), edge(s,e,.26,-4), edge(s,e,.48,-3))
    a.at(s).stamp(-5,-5, "...oyyyo...", ".oyYLLLYyo.", "oyYLLLLLYyo", "yYLLYYYYYYy",
                  "YYLYYYYYYYy")
    a.line("u", edge(s,e,.52,-5), edge(s,e,.71,1))
    a.line("L", edge(s,e,.62,-5), edge(s,e,.78,0))
    a.band("v", s,e, (.78,-7,6), (1.04,-6,6))
    a.band("y", s,e, (.82,-6,5), (.99,-5,5))
    a.band("L", s,e, (.84,-4,5), (.96,-1,5))
    a.line("H", edge(s,e,.82,-3), edge(s,e,.82,4))
    side = 1 if w[0]-e[0] > 6 else -1 if w[0]-e[0] < -4 else 0
    fingers(a.at(w), hand, side)


def draw(clip, i, left=False):
    j = pose(clip, i)
    im = Image.new("RGBA", BOOK["size"])
    a, far = Grid(im, INK), Grid(im, FAR)
    ponytail(a, j)
    if left:
        far.at(j["hips"]).stamp(-16,-4, ".vvv", "vaab", "vbbc", "vaab", "vssa", "vabb",
                                 "vabb", "vaba", "vaba", ".vss", "..vv")
    arm(far, j["arm_far"], "fist" if j["hand"] == "fist" else "relax")
    leg(far, j["leg_far"], left)
    leg(a, j["leg_near"], not left)
    jacket(a, j, left)
    arm(a, j["arm_near"], j["hand"])
    head(a, j, left)
    if left:
        # The opposite side is already drawn. Reflect only the coordinate system.
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        def reflect(pt):
            return im.width-1-pt[0], pt[1]
        for key in ("head", "chest", "hips"):
            j[key] = reflect(j[key])
        for key in ("leg_near", "leg_far", "arm_near", "arm_far"):
            j[key][:3] = map(reflect, j[key][:3])
    j["shoulder"] = j["arm_near"][0]
    j["knee"], j["ankle"] = j["leg_near"][1:3]
    return im, j


def build(dest, left=False):
    dest.mkdir(parents=True, exist_ok=False)
    ident = "sekar_kiri" if left else "sekar"
    data = {k: BOOK[k] for k in ("size", "pivot", "palette")}
    data.update(id=ident, facing="left" if left else "right", clips=[])
    poses = {}
    for name, clip in CLIPS.items():
        (dest/name).mkdir()
        frames = []
        for i, ms in enumerate(clip.ms):
            im, joints = draw(name, i, left)
            key = f"{name}_{i:02}"
            poses[key] = joints
            file = f"{name}/{ident}_{key}.png"
            im.save(dest/file)
            frames.append({"file": file, "ms": ms})
        data["clips"].append(dict(name=name, loop=clip.loop, speed=clip.speed, frames=frames))
    for name, obj in (("design", data), ("poses", poses)):
        (dest/f"{name}.json").write_text(json.dumps(obj, indent=2)+"\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dest", type=Path)
    ap.add_argument("--left", action="store_true")
    args = ap.parse_args()
    print(build(args.dest, args.left)["id"], args.dest)
