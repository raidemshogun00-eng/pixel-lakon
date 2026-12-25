"""Sekar's performance. Coordinates use the original 160 px grid, y increases downwards."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Clip:
    ms: tuple[int, ...]
    loop: bool = True
    speed: float = 0  # unsigned world pixels / second


CLIPS = {
    "idle": Clip((420, 230, 230, 240, 280, 210, 210, 240, 100, 80, 90, 450)),
    "talk": Clip((170, 90, 120, 80, 120, 150, 90, 80, 150, 100, 120, 240)),
    "surprise": Clip((110, 70, 70, 80, 150, 310, 120, 100, 100, 120, 150, 220), False),
    "walk": Clip((80,) * 12, speed=75),
    "run": Clip((60,) * 12, speed=10 / .06),
    "jump": Clip((100, 70, 90, 60, 50, 70, 100, 70, 50, 70, 90, 130), False),
}

# One leg from strike through passing to the next strike. The second leg
# uses the opposite half-cycle. x is relative to the pivot, y is absolute.
# Each shoe has a different sole profile; flat/heel contacts end on row 149.
WALK = (
    (11, 116, 18, 143, "heel"), (13, 115, 12, 143, "flat"),
    (10, 115, 6, 143, "flat"), (5, 115, 0, 143, "flat"),
    (0, 114, -6, 143, "flat"), (-3, 115, -12, 141, "lift"),
    (2, 117, -15, 137, "roll"), (4, 117, -19, 131, "toe"),
    (10, 115, -14, 129, "toe"), (14, 111, -4, 132, "roll"),
    (16, 109, 8, 136, "lift"), (14, 112, 16, 140, "heel"),
)
RUN = (
    (12, 115, 17, 143, "flat"), (14, 116, 7, 143, "flat"),
    (11, 117, -3, 141, "lift"), (6, 115, -10, 137, "roll"),
    (-4, 112, -23, 130, "toe"), (-10, 110, -36, 119, "drop"),
    (-10, 115, -37, 108, "back"), (-1, 120, -26, 108, "back"),
    (13, 116, -15, 111, "drop"), (21, 106, 0, 124, "roll"),
    (22, 101, 15, 128, "lift"), (17, 108, 21, 135, "heel"),
)

# Elbow and wrist relative to the moving shoulder. In the contact pose the
# near leg leads and the near arm trails. Keep wrists away from the face.
STROLL = (
    (-12, 16, -19, 33), (-14, 15, -20, 32), (-10, 18, -13, 36),
    (-5, 20, -3, 38), (2, 20, 10, 36), (8, 18, 20, 32),
    (11, 17, 26, 27), (11, 17, 26, 26), (8, 19, 20, 33),
    (3, 20, 10, 37), (-4, 20, -3, 38), (-9, 18, -13, 36),
)
SPRINT = (
    (-19, 6, -22, 24), (-20, 4, -23, 22), (-18, 10, -15, 28),
    (-12, 17, 4, 27), (-2, 20, 16, 20), (8, 18, 24, 9),
    (15, 13, 27, -1), (17, 11, 27, -5), (12, 16, 27, 5),
    (3, 20, 21, 18), (-7, 19, 9, 28), (-15, 14, -8, 31),
)

TALK = (
    (-4, 20, 0, 38), (-3, 20, 7, 35), (0, 20, 16, 29),
    (4, 20, 22, 22), (8, 18, 25, 12), (10, 17, 26, 8),
    (9, 18, 26, 11), (8, 18, 26, 15), (10, 17, 27, 12),
    (7, 19, 25, 19), (2, 20, 18, 29), (-2, 20, 7, 36),
)
STARTLE = (
    (-4, 20, 0, 38), (-6, 19, -6, 37), (-10, 18, 1, 33),
    (-10, 17, 8, 20), (-6, 19, 9, 9), (-4, 20, 9, 7),
    (-4, 20, 10, 9), (-5, 19, 11, 11), (-6, 19, 12, 18),
    (-6, 19, 9, 29), (-5, 19, 3, 35), (-4, 20, 1, 38),
)

# A small spot jump. The arc is baked into the cel; the origin stays on
# the floor. Crouch and landing have different silhouettes and timing.
# (pelvis x/y, chest x/y, skull x/y), near/far knee and ankle, arm swing.
JUMP = (
    ((0,87, 0,52, 1,15), (-5,115,-10,143,"flat"), (10,115,10,143,"flat"), (-4,20,0,38)),
    ((-2,92, 2,57, 5,20), (4,118,-10,143,"flat"), (17,115,10,143,"flat"), (-11,17,-16,34)),
    ((-6,100, 5,68, 13,33), (9,121,-10,143,"flat"), (21,117,10,143,"flat"), (-18,9,-32,21)),
    ((-4,97, 5,64, 11,28), (8,121,-10,143,"flat"), (20,117,10,143,"flat"), (-15,13,-21,30)),
    ((0,86, 3,51, 6,14), (-2,114,-9,141,"lift"), (10,113,11,141,"lift"), (1,20,15,32)),
    ((1,80, 3,45, 5,8), (8,106,-11,127,"roll"), (20,103,9,129,"roll"), (12,16,30,13)),
    ((2,79, 5,45, 9,8), (13,103,-12,116,"drop"), (27,96,12,120,"toe"), (17,10,32,0)),
    ((1,80, 5,46, 9,10), (10,105,-11,124,"toe"), (23,101,12,127,"roll"), (16,12,34,9)),
    ((0,86, 2,51, 4,14), (0,114,-9,141,"lift"), (12,113,11,141,"lift"), (9,18,24,28)),
    ((-4,98, 4,65, 9,29), (9,121,-10,143,"flat"), (20,117,10,143,"flat"), (-6,19,-3,37)),
    ((-3,94, 2,60, 5,24), (6,119,-10,143,"flat"), (17,116,10,143,"flat"), (-10,17,-14,35)),
    ((0,88, 1,53, 2,16), (-3,116,-10,143,"flat"), (11,115,10,143,"flat"), (-5,19,-2,37)),
)


def pose(clip, i):
    """Build the acting and body tracks together; no bitmap transformations."""
    if clip not in CLIPS or not 0 <= i < len(CLIPS[clip].ms):
        raise ValueError((clip, i))
    moving = clip in ("walk", "run")
    running = clip == "run"
    # Start with a grounded, slightly open stance. Weight is on the back leg.
    hip_x, hip_y = 0, 87
    near = (-5, 115, -10, 143, "flat")
    far = (10, 115, 10, 143, "flat")
    twist = 0
    chest_x = (0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0)[i]
    chest_y = (52, 52, 51, 50, 50, 50, 51, 51, 52, 52, 52, 52)[i]
    hx, hy = chest_x + 1, (15, 15, 15, 14, 13, 13, 13, 14, 14, 15, 15, 15)[i]
    tail = (0, 1, 2, 2, 1, 0, -1, -2, -2, -1, -1, 0)[i]
    flutter = (0, 0, 1, 2, 2, 1, 0, -1, -2, -2, -1, -1)[i]
    lid = (0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 1, 0)[i]
    brow, mouth, gaze = "soft", "smile", int(2 <= i <= 5)
    arm = (-4, 20, (0, 1, 1, 2, 2, 1, 0, -1, -1, 0, 0, 0)[i], 38)
    other = (4, 20, 7, 38)
    hand = "relax"
    if clip == "jump":
        centers, near, far, arm = JUMP[i]
        hip_x, hip_y, chest_x, chest_y, hx, hy = centers
        other = arm if i not in (0, 11) else (4, 20, 7, 38)
        if 4 <= i <= 8:
            hand = "fist"
        tail = (0, 4, 9, 4, -3, -5, 0, 4, 8, 12, 4, -2)[i]
        flutter = (0, 1, 3, 4, 1, -2, -4, -1, 2, 4, 3, 1)[i]
        lid = (0, 1, 2, 0, 0, 0, 0, 0, 1, 2, 1, 0)[i]
        mouth = ("smile", "line", "line", "breath", "oh", "ee", "ah", "ee",
                 "oh", "line", "line", "smile")[i]
        brow = "high" if 5 <= i <= 7 else "soft"
    elif moving:
        f, k = i % 6, (i + 6) % 12
        legs, arms = (RUN, SPRINT) if running else (WALK, STROLL)
        near, far, arm, other = legs[i], legs[k], arms[i], arms[k]
        hip_y = ((89, 92, 91, 87, 84, 84) if running else (89, 90, 89, 87, 86, 87))[f]
        twist = (2, 2, 1, 0, -1, -2, -2, -2, -1, 0, 1, 2)[i]
        chest_x = 6 if running else 1
        chest_y = hip_y - (34 if running else 35)
        hx = chest_x + (6 if running else 2)
        hy = ((19, 21, 21, 18, 15, 14) if running else (16, 17, 17, 15, 14, 14))[f]
        tail = ((3, 6, 5, 0, -4, -3) if running else (2, 4, 3, 0, -2, -2))[f]
        flutter = (1, 3, 4, 2, -1, -2)[f]
        lid, gaze = 0, 1
        if running:
            hand, brow, mouth = "fist", "focus", "breath"
    elif clip == "talk":
        arm = TALK[i]
        hand = "palm" if 3 <= i <= 9 else "relax"
        mouth = ("smile", "ee", "ah", "oh", "ee", "smile", "oh", "ah",
                 "ee", "ah", "ee", "smile")[i]
        lid = (0, 0, 0, 1, 2, 0, 0, 0, 0, 0, 0, 0)[i]
        brow = "high" if i in (1, 2, 5, 6, 7, 8) else "soft"
        hip_x = (0, 0, 1, 1, 2, 2, 2, 2, 1, 1, 0, 0)[i]
        chest_x = hip_x + (0, 1, 1, 2, 2, 1, 0, 0, 2, 2, 1, 0)[i]
        hx = chest_x + 1
        hy += (0, -1, 0, 2, 2, 0, -1, -1, 1, 2, 1, 0)[i]
        twist = -int(3 <= i <= 9)
    elif clip == "surprise":
        arm = STARTLE[i]
        hand = "open" if 3 <= i <= 8 else "relax"
        recoil = (0, 1, 0, -3, -5, -4, -3, -3, -2, -1, 0, 0)[i]
        dip = (0, 2, 3, 1, -1, -1, 0, 1, 2, 1, 0, 0)[i]
        chest_x, chest_y = recoil, 52 + dip
        hx, hy = 1 + recoil * 2, 15 + dip * 2
        hip_x, hip_y = recoil // 2, hip_y + dip
        near = (-5 + 2*dip, 115 + dip//2, -10, 143, "flat")
        far = (10 + dip, 115 + dip//2, 10, 143, "flat")
        other = (4 - recoil, 20 + recoil//2, 7 - 2 * recoil, 38 + recoil)
        lid = (0, 1, 2, 0, 0, 0, 0, 0, 1, 2, 1, 0)[i]
        brow = "high" if 3 <= i <= 8 else "soft"
        mouth = ("smile", "line", "line", "oh", "ah", "oh", "oh", "breath",
                 "line", "line", "smile", "smile")[i]
        gaze = int(3 <= i <= 8)
        tail = (0, 0, 3, 5, 2, -4, -5, -2, 0, 2, 2, 1)[i]

    def lower(row, side):
        kx, ky, ax, ay, shoe = row
        return [(80 + hip_x + side * (1 if moving else 3), hip_y), (80 + kx, ky), (80 + ax, ay), shoe]

    def upper(row, side):
        ex, ey, wx, wy = row
        x, y = 80 + chest_x + side * ((4 if moving else 9) + twist), chest_y + 2
        return [(x, y), (x + ex, y + ey), (x + wx, y + wy)]

    return {
        "head": (80 + hx, hy + 2), "chest": (80 + chest_x, chest_y), "hips": (80 + hip_x, hip_y),
        "arm_near": upper(arm, -1), "arm_far": upper(other, 1),
        "leg_near": lower(near, -1), "leg_far": lower(far, 1),
        "lid": lid, "brow": brow, "mouth": mouth, "gaze": gaze,
        "tail": tail, "flutter": flutter, "hand": hand, "twist": twist,
        "running": running, "profile": moving,
    }
