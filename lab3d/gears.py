"""Involute spur gear outlines."""
import math

import numpy as np


def gear_outline(module, teeth, pressure=20, backlash=0.15, steps=8):
    """Closed outline of a spur gear.

    module is the pitch diameter divided by the tooth count. Two gears mesh when they
    share a module and their centres are module * (teeth_a + teeth_b) / 2 apart.
    backlash (mm) thins every tooth a little so printed gears do not bind.
    """
    pa = math.radians(pressure)
    rp = module * teeth / 2            # pitch radius
    rb = rp * math.cos(pa)             # base circle: the involute starts here
    ro, rr = rp + module, rp - 1.25 * module
    inv = math.tan(pa) - pa
    half = math.pi / (2 * teeth) - backlash / (2 * rp)     # half a tooth, as an angle
    r_start = max(rb, rr)
    flank = []
    for r in np.linspace(r_start, ro, steps):
        a = math.acos(min(1, rb / r))
        flank.append((r, half + inv - (math.tan(a) - a)))   # angle from tooth centre
    pts = []
    for i in range(teeth):
        c = 2 * math.pi * i / teeth
        tooth = [(rr, c - flank[0][1])] if rr < r_start else []
        tooth += [(r, c - w) for r, w in flank] + [(r, c + w) for r, w in reversed(flank)]
        if rr < r_start:
            tooth.append((rr, c + flank[0][1]))
        pts += [(r * math.cos(a), r * math.sin(a)) for r, a in tooth]
    return np.array(pts)
