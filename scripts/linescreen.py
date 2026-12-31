"""Line screen: shapes drawn only by varying the weight of evenly spaced vertical lines.

A shape is a signed distance function (negative inside). Every line is swept
top to bottom and gets heavier where it passes through the shape.
"""
from math import hypot, inf


def box(x0, y0, x1, y1, r=0.0):
    cx, cy, hw, hh = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - r, (y1 - y0) / 2 - r

    def d(x, y):
        dx, dy = abs(x - cx) - hw, abs(y - cy) - hh
        return hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - r
    return d


def disc(cx, cy, r):
    return lambda x, y: hypot(x - cx, y - cy) - r


def ellipse(cx, cy, rx, ry):
    # First-order distance estimate, close enough at line-screen resolution.
    def d(x, y):
        u, v = (x - cx) / rx, (y - cy) / ry
        k = hypot(u, v)
        if k == 0:
            return -min(rx, ry)
        return (k - 1) * k / (hypot(u / rx, v / ry) or 1e-9)
    return d


def union(*s):
    return lambda x, y: min(f(x, y) for f in s)


def cut(a, *b):
    return lambda x, y: max(a(x, y), *(-f(x, y) for f in b))


def both(*s):
    return lambda x, y: max(f(x, y) for f in s)


def move(f, dx, dy):
    return lambda x, y: f(x - dx, y - dy)


def poly(*pts):
    """Convex polygon, points clockwise on screen."""
    edges = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        n = hypot(bx - ax, by - ay)
        edges.append((ax, ay, (by - ay) / n, (ax - bx) / n))
    return lambda x, y: max((x - ax) * nx + (y - ay) * ny for ax, ay, nx, ny in edges)


def _simplify(pts, tol):
    """Ramer-Douglas-Peucker on (y, half_width) samples."""
    if len(pts) < 3:
        return pts
    (y0, w0), (y1, w1) = pts[0], pts[-1]
    worst, at = 0, 0
    for i in range(1, len(pts) - 1):
        y, w = pts[i]
        e = abs(w - (w0 + (w1 - w0) * (y - y0) / (y1 - y0)))
        if e > worst:
            worst, at = e, i
    if worst <= tol:
        return [pts[0], pts[-1]]
    return _simplify(pts[:at + 1], tol)[:-1] + _simplify(pts[at:], tol)


def _n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def line(x, y0, y1, shape, thick, soft=(3.0, 6.0), step=1.0, tol=0.05):
    """Path data for one vertical line at x.

    soft is how far the line keeps tapering outside and inside the edge.
    """
    out, into = soft
    n = max(2, round((y1 - y0) / step))
    pts = []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        t = min(1, max(0, (out - shape(x, y)) / (out + into)))
        pts.append((y, thick * t * t * (3 - 2 * t) / 2))
    pts = _simplify(pts, tol)
    if max(w for _, w in pts) < 0.05:
        return ""
    right = [f"{_n(x + w)} {_n(y)}" for y, w in pts]
    left = [f"{_n(x - w)} {_n(y)}" for y, w in reversed(pts)]
    return "M" + "L".join(right + left) + "Z"


def stroke(points, width):
    """A constant-width stroke along a polyline, with flat ends."""
    segs = list(zip(points, points[1:]))
    last = len(segs) - 1

    def d(x, y):
        best, past = inf, -inf
        for i, ((ax, ay), (bx, by)) in enumerate(segs):
            vx, vy = bx - ax, by - ay
            raw = ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)
            t = min(1, max(0, raw))
            e = hypot(x - ax - t * vx, y - ay - t * vy)
            if e < best:
                best, past = e, -inf
                if i == 0 and raw < .5:
                    past = -raw * hypot(vx, vy)
                elif i == last and raw > .5:
                    past = (raw - 1) * hypot(vx, vy)
        return max(best - width / 2, past)
    return d
