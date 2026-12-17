#!/usr/bin/env python3
"""Sample the Sway v8 rig. Coordinates use output widths from the centre, +y down."""
import argparse
from bisect import bisect_right
import csv
import json
from itertools import chain
from math import sin, cos, tan, tanh, exp, log, pi, sqrt, copysign, radians
from pathlib import Path
import sys

PLAN = Path(__file__).resolve().parents[1] / "references" / "sway-v8.json"


def sat(x):
    return max(0., min(x, 1.))


def ease(x):
    x = sat(x)
    return x**3 * (10 + x * (6*x - 15))


def smooth(a, b, x):
    u = sat((x-a)/(b-a))
    return u*u*(3-2*u)


def bump(x, mid, half):
    return sat(1-((x-mid)/half)**2)**2


def mix(a, b, u):
    return a+(b-a)*u


def ramp(dt, half):
    # Negative time extrapolates the same plate through a sub-frame exposure.
    x = min(1., dt/half)
    return 1-x-sin(pi*x)/pi


def swipe(dt):
    u = dt/.152
    return u*1.64872*exp(-.5*u*u)


def phase(t):
    return 2*pi*(.652*t+.029*sin(.76*t))


def sway(t, gain):
    theta = 2*pi*(.52*t+.034*sin(.83*t)+.016*sin(1.45*t))
    shift = gain*complex(.085*sin(theta+.82), .149*cos(theta-.75))
    roll = gain*(6.7*sin(theta-.62)+.65*cos(.44*theta+1.24))
    return shift, roll


def edge(x, r):
    r = max(.001, r)
    k = .54*r
    if abs(x) < k:
        return x
    u = (abs(x)-k)/(r-k)
    return copysign(k+(r-k)*u/sqrt(1+u*u), x)


def frame_subject(s, aspect, aim, target, z, roll):
    """Fit a source at aim to target, then soft-limit the rotated crop."""
    hw = s.get("source_hw", aspect)
    width = max(1., aspect/hw)
    height = width*hw
    turn = complex(cos(radians(roll)), sin(radians(roll)))
    if "source_hw" in s:
        c, sn = abs(turn.real), sqrt(turn.imag**2+.0018)
        sx, sy = c+sn*aspect, c*aspect+sn
        bound = max(sx/width, sy/height)+.003
        e = z-bound
        z = bound+.5*(e+sqrt(e*e+.0049))
    p = target*turn.conjugate()-z*complex((aim.real-.5)*width, (aim.imag-.5)*height)
    if "source_hw" in s:
        p = complex(edge(p.real, .5*(z*width-sx)), edge(p.imag, .5*(z*height-sy)))
    return turn*p, z


def camera(data, t, shot=None):
    """Pin shot explicitly to evaluate either side through a cut. t is in seconds."""
    joins, shots = data["joins"], data["shots"]
    times = [j["frame"]/data["fps"] for j in joins]
    mids = [(a+b)*.5 for a, b in zip(times, times[1:])]
    i = max(0, min(len(shots)-1, bisect_right(times, t)-1)) if shot is None else shot
    s, a, b = shots[i], joins[i], joins[i+1]
    j = bisect_right(mids, t)
    if j == 0 or j == len(shots):
        gain = shots[0 if not j else -1]["gain"]
    else:
        fraction = (t-mids[j-1])/(mids[j]-mids[j-1])
        gain = mix(shots[j-1]["gain"], shots[j]["gain"], ease(fraction))
    now, left = t-times[i], times[i+1]-t
    u = sat(now/(now+left))
    q, arc = ease(u), sin(pi*u)**2
    inv, out = ramp(now, a["seconds"]), ramp(left, b["seconds"])
    base, roll0 = sway(t, gain)
    kick = .72*(complex(*a["whip"])*swipe(now)+complex(*b["whip"])*swipe(-left))
    offset = (base+kick)*(1-s.get("settle", 0)*q)*(1-s.get("soften", 0)*arc)
    roll = roll0+.76*(-a["twist"]*(inv-1+q)+b["twist"]*(out-q))
    logz = mix(log(s["scale"][0]), log(s["scale"][1]), q)-a["amount"]*inv+b["amount"]*out
    inner = bump(u, .503, .191) if now+left >= 1.1 else 0.
    ph = phase(t)
    z0 = exp(logz+s["punch"]*inner+.034*sin(.82*ph+.41)+.013*sin(.456*ph-.61))
    z = z0*(1+s.get("zoom_arc", 0)*arc)
    if s.get("cover"):
        if a["amount"] > 0:
            z *= 1+.225*(1-ease(now/.47))
        if b["amount"] < 0:
            z *= 1+.225*(1-ease(left/.47))
    start, span = s.get("aim_timing", (0, 1))
    aim = mix(complex(*s["aim"][:2]), complex(*s["aim"][2:]), ease((u-start)/span))
    aim += arc*complex(*s.get("aim_arc", (0, 0)))
    if "focus" in s:
        aim = mix(aim, complex(*s["focus"]), inner)
    target = mix(complex(*a["center"]), complex(*b["center"]), q)
    target += arc*complex(*s.get("target_arc", (0, 0)))
    origin, z = frame_subject(s, data["height_over_width"], aim, target+offset, z, roll)
    seam = i if now < left else i+1
    join = joins[seam]
    dt = t-times[seam]
    p = smooth(.674*join["seconds"], .007, abs(dt))
    p *= (.70+.30*p)*(.38 if seam == 0 else .35 if seam == len(shots) else 1)
    shutter = .029+.118*p+(.009*(1-p) if s["art"] else 0)
    if i == 0:
        shutter *= .64+.36*smooth(.15, .95, t)
    return dict(shot=s["id"], gain=gain, sway_x=base.real, sway_y=base.imag, sway_deg=roll0,
                offset_x=offset.real, offset_y=offset.imag, roll_deg=roll, zoom_raw=z0,
                origin_x=origin.real, origin_y=origin.imag, zoom=z, join=seam, dt_s=dt,
                blur=p, shutter_ms=shutter*1000, taps=10+int(54*p))


def hold(x, a, b):
    mid, r = (a+b)/2, (b-a)/2
    if r < .0001:
        return mid
    u = abs(x-mid)/r
    return x if u < .75 else mid+copysign(r*(.75+.25*tanh(4*(u-.75))), x-mid)


def quad(width, hw, roll, yaw, pitch):
    """Local projected TL, TR, BR, BL corners including perspective."""
    a, b, r = map(radians, (yaw, pitch, roll))
    for sx, sy in ((-1,-1), (1,-1), (1,1), (-1,1)):
        y = .5*sy*width*hw*cos(b)
        x = (.5*sx*width+y*tan(a)*tan(b))*cos(a)
        den = max(.1, 1-(tan(a)*x-tan(b)*y/cos(a))/1.55)
        yield complex(x, y)*complex(cos(r), sin(r))/den


def panel(item, k, t, aspect):
    """Sample a single lyric plane, including the v8 lateral exit and safe area."""
    a, b, e = item["cue"]
    j, s, peak = item["style"], -item["side"], item["peak"]
    head = k == 0
    arrival, reply = ease((t-a+.18)/.57), ease((t-b+.17)/.63)
    fly = ease((t-e+.82)/.78) if j != 2 else ease((t-item["exit"]+.83)/.82)
    scene = smooth(peak-.94, peak-.13, t)*smooth(peak+item["hold"], peak+.145, t)
    orbit = bump(t, peak-.31, .56)-bump(t, peak+.42, .61)
    cz = .078*sin((t-a)*3.51)+.118*scene-.192*bump(t, peak, .69)
    cz = mix(cz-.16*(1-arrival)-.11*bump(t, b, .39), -.17, fly)
    drift = s*(.039*sin((t-a)*3.03)+.061*orbit+.027*(1-reply))
    cam = complex(mix(drift, s*.058, smooth(.03, .94, fly)), .385*scene+.028*sin(t*3.2)+.014)
    rot = -3.4+s*(4.2*sin(phase(t)-1.63)+12.8*orbit+3.5*fly)
    rot += 14*orbit if j == 3 else -7.3*scene if j == 4 else 0
    start = a if head else b+(.43 if k == 2 else 0)
    born = ease((t-start+.14)/.56)
    inc = 1-born
    width = item["widths"][k]
    z = 1.66 if head else 1.01 if k == 2 else 1.19 if j == 2 else 1.12
    if head:
        aim = mix(complex(s*.076, .416), complex(s*.156, .146 if j == 2 else .243), reply)
        width *= mix(1.20, .79, reply)
    elif j == 2:
        aim = complex(-.066, .374) if k == 1 else complex(.025, .642)
    else:
        aim = complex(.06 if j == 3 else -.017*s, .502)
    near = (j == 2 and k == 1) or (j == 3 and head) or (j == 4 and not head)
    depth = max(.104, z-cz+(-.165 if near else 1.46)*inc)
    d = -s if head else s
    axis = aim*z-cam+inc*complex(d*(.61 if head else .62), -.55 if j == 3 else .27)
    axis += -.235j*scene if head else .12*inc if j == 2 and k == 2 else 0
    center = axis*complex(cos(radians(rot)), sin(radians(rot)))/depth
    lead = .142 if head else .072 if j == 2 and k == 1 else 0
    slide = ease((t-item["exit"]+.751+lead)/.732)
    span = max(.034, .455-.5*width*z/depth)
    cx = center.real if head else mix(center.real, span*tanh(center.real/span), born)
    cx = mix(cx, -s*(.404 if head else .38), slide)
    cy = center.imag+slide*(-.032 if head else .018)
    width *= z/depth*(1-.495*slide)
    roll = mix(rot+d*(inc*23+1.15*reply), -s*6.4, slide)
    yaw = s*(7+12*orbit-6*scene)+d*(18*inc+(7 if head else -3))
    pitch = 5-11*scene+6*sin(phase(t))+d*14*inc
    alpha = smooth(start-.085, start+.184, t)*smooth(.968, .372, slide)
    # Wider text or new aspect ratios may need a smaller physical plane.
    xmax, ymax = .468, .829*aspect/(16/9)
    hw = item["panel_hw"][k]
    for _ in range(12):
        corners = list(quad(width, hw, roll, yaw, pitch))
        xx = [p.real for p in corners]
        yy = [p.imag for p in corners]
        fit = min(2*xmax/(max(xx)-min(xx)), 2*ymax/(max(yy)-min(yy)))
        if fit >= 1:
            break
        width *= fit*.995
    else:
        raise ValueError("Lyric plane cannot fit. Check widths and panel_hw.")
    cx, cy = hold(cx, -xmax-min(xx), xmax-max(xx)), hold(cy, -ymax-min(yy), ymax-max(yy))
    fast = t < start+.44 or t > e-.90 or abs(t-b) < .36
    result = dict(plane=k+1, born=born, slide=slide, alpha=alpha, x=cx, y=cy, width=width,
                  roll_deg=roll, yaw_deg=yaw, pitch_deg=pitch,
                  shutter_ms=46 if fast else 25, taps=13 if fast else 5)
    for label, corner in zip(("tl", "tr", "br", "bl"), corners):
        result[label+"_x"], result[label+"_y"] = cx+corner.real, cy+corner.imag
    return result


def lyrics(data, t):
    for g, item in reversed(list(enumerate(data.get("lyrics", [])))):
        a, b, e = item["cue"]
        if a-.128 < t < e+.033:
            for k in range(len(item["widths"])):
                start = a if not k else b+(.43 if k == 2 else 0)
                if t > start-.14:
                    yield dict(group=g+1, **panel(item, k, t, data["height_over_width"]))
            break


def rows(data, fps, text=False):
    count = round(data["frames"]*fps/data["fps"])
    for frame in range(count):
        t = frame/fps
        samples = lyrics(data, t) if text else (camera(data, t),)
        for item in samples:
            yield dict(frame=frame, time_s=t, **item)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=PLAN, help="JSON edit plan")
    parser.add_argument("--fps", type=float, help="Output sampling rate, defaults to plan fps")
    parser.add_argument("--lyrics", action="store_true", help="Export text planes instead of camera")
    parser.add_argument("--csv", type=Path, help="New CSV file. Default is stdout")
    args = parser.parse_args()
    data = json.loads(args.plan.read_text(encoding="utf-8-sig"))
    fps = data["fps"] if args.fps is None else args.fps
    cuts = [j["frame"] for j in data["joins"]]
    if not (0 < fps < float("inf") and data["fps"] > 0 and data["frames"] > 0):
        parser.error("Need positive fps and duration")
    if (not data["shots"] or len(cuts) != len(data["shots"])+1 or cuts[0] != 0
            or cuts[-1] != data["frames"] or cuts != sorted(set(cuts))
            or any(j["seconds"] <= 0 for j in data["joins"])):
        parser.error("Expected increasing boundaries from 0 to frames and positive ramp durations")
    for layer in data.get("lyrics", []):
        if len(layer["widths"]) != len(layer["panel_hw"]) or min(layer["widths"]+layer["panel_hw"]) <= 0:
            parser.error("Each lyric plane needs positive width and height/width")
    items = rows(data, fps, args.lyrics)
    first = next(items, None)
    if first is None:
        parser.error("No matching samples in plan")
    try:
        stream = args.csv.open("x", encoding="utf-8", newline="") if args.csv else sys.stdout
    except FileExistsError:
        parser.error("Use a new CSV path to avoid overwriting a previous export")
    try:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(first.keys())
        for row in chain((first,), items):
            writer.writerow(round(x, 9) if isinstance(x, float) else x for x in row.values())
    finally:
        if args.csv:
            stream.close()


if __name__ == "__main__":
    main()
