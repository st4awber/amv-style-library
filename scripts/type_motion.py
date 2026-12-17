"""Glyph poses for PV studies 12-22. Run with --help or import pose."""
import argparse
import csv
import sys
from math import pi, sin, cos, exp, isfinite


def smooth(x):
    x = min(1., max(0., x))
    return x**3 * (10 - 15*x + 6*x*x)


def pose(style, index, count, beats):
    """Return x/W, y/W, scale, clockwise degrees, opacity, reveal for this glyph."""
    if count < 1 or not 0 <= index < count or not isfinite(beats):
        raise ValueError("Invalid glyph index, count or time")
    u = index/max(1, count-1)
    k = index-(count-1)/2
    sign = 1 if index % 2 == 0 else -1
    step = min(.24, .78/count)
    t = beats-index*step
    f = smooth(t/.62)
    back = 1-f
    x, y = k*step, 0.
    scale, angle = 1., 0.
    alpha = smooth(t/.24)
    if style == 12:
        y, scale = -.19*back, .72+.28*f
        f = smooth(t/.85)
    elif style == 13:
        angle = -90*(1-smooth(beats/1.06))
        r = angle*pi/180
        dx = x+.31
        x, y = dx*cos(r)-.31, dx*sin(r)+.31*back
    elif style == 14:
        scale = .60+.40*f
        f = smooth((t-.4)/.57)
    elif style == 15:
        x, y = .13*sign*back, k*step
        f = smooth((t-.34)/.65)
    elif style == 16:
        x, y, angle = .38*back+x*f, back*k*step, 90*back
    elif style == 17:
        scale = 1.55-.55*f
        y = .11*sign*back
        f = smooth(t/.88)
    elif style == 18:
        f = smooth((t-.74)/.95)
        x += sign*f*f*.36
        angle, alpha = sign*f*33, alpha*(1-f)
    elif style == 19:
        x, y = .1*sign*back, k*step
        f = smooth((beats-.84)/.35)
    elif style == 20:
        # Common diagonal camera track. Pivot at each successive 1-beat stop.
        b = max(0., min(beats, count-1))
        progress = int(b)+smooth((b % 1-.29)/.64)
        offset = index-progress
        x, y = offset*.34, offset*.34
        scale = .52+.48*exp(-3*offset*offset)
        alpha = .15+.85*exp(-2.8*offset*offset)
        angle, f = -13*offset, smooth(.98-abs(offset))
    elif style == 21:
        x += .27*sin(index*2.53+1)*back
        y, angle = sign*(.19+.17*u)*back, 32*sign*back
    elif style == 22:
        x += sign*sin(t*23)*.135*back
        angle = sign*11*back
        f = smooth((t-.25)/.55)
    else:
        raise ValueError("Style must be 12-22")
    return x, y, scale, angle, alpha, f


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--style', type=int, required=True, choices=range(12, 23))
    p.add_argument('--count', type=int, default=3)
    p.add_argument('--beat', type=float, default=60/136, help='Seconds per beat')
    p.add_argument('--fps', type=int, default=60)
    a = p.parse_args()
    if a.fps < 1 or a.count < 1 or not (0 < a.beat < float('inf')):
        p.error("Use positive frame rate, count and beat length")
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('frame time_s index x_w y_w scale roll_deg alpha reveal'.split())
    duration = (a.count if a.style == 20 else 2.6)*a.beat
    for frame in range(round(duration*a.fps)+1):
        t = frame/a.fps
        for j in range(a.count):
            v = pose(a.style, j, a.count, t/a.beat)
            out.writerow([frame, round(t, 7), j]+[round(x, 7) for x in v])


if __name__ == '__main__':
    main()
