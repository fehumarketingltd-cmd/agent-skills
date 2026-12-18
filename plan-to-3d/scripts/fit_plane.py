#!/usr/bin/env python3
"""Measure a segment on one photographed rectangle. Python standard library only."""
import argparse
import json
import math
import sys


def finite(*values):
    if not all(map(math.isfinite, values)):
        raise ValueError("Non-finite measurement")


def solve(rows):
    # Pivot a small augmented matrix. Source pixel coordinates are normalised.
    for j in range(len(rows)):
        i = max(range(j, len(rows)), key=lambda k: abs(rows[k][j]))
        rows[j], rows[i] = rows[i], rows[j]
        div = rows[j][j]
        if abs(div) < 1e-10:
            raise ValueError("Singular reference. Choose a wider view.")
        rows[j] = [v / div for v in rows[j]]
        for k, row in enumerate(rows):
            if k != j:
                rows[k] = [v - row[j] * p for v, p in zip(row, rows[j])]
    return [r[-1] for r in rows]


def fit(width, height, corners):
    finite(width, height, *corners)
    if min(width, height) <= 0 or len(corners) != 8:
        raise ValueError("Supply two positive dimensions and four image corners")
    points = list(zip(corners[::2], corners[1::2]))
    x0, y0 = (sum(axis) / 4 for axis in zip(*points))
    scale = max(math.hypot(x - x0, y - y0) for x, y in points)
    for i, (x, y) in enumerate(points):
        u, v = points[i-1]
        a, b = points[(i+1) % 4]
        if (x-u)*(b-y) - (y-v)*(a-x) <= 1e-4 * scale**2:
            raise ValueError("Use a convex rectangle in TL TR BR BL order, y down")
    rows = []
    for (px, py), (u, v) in zip(points, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        x, y = (px-x0)/scale, (py-y0)/scale
        rows.append([x, y, 1, 0, 0, 0, -u*x, -u*y, u])
        rows.append([0, 0, 0, x, y, 1, -v*x, -v*y, v])
    a, b, c, d, e, f, g, h = solve(rows)

    def convert(px, py):
        finite(px, py)
        x, y = (px-x0)/scale, (py-y0)/scale
        den = g*x + h*y + 1
        if den < 1e-7:
            raise ValueError("Point on or beyond the perspective horizon")
        return (width*(a*x+b*y+c)/den, height*(d*x+e*y+f)/den)
    return convert


def measure(width, height, corners, segment, controls=()):
    convert = fit(width, height, corners)
    a, b = convert(*segment[:2]), convert(*segment[2:])
    dx, dy = abs(b[0]-a[0]), abs(b[1]-a[1])
    if math.hypot(dx, dy) < 1e-10:
        raise ValueError("Select two distinct points")
    errors = []
    for px, py, u, v in controls:
        finite(px, py, u, v)
        errors.append(math.dist(convert(px, py), (u, v)))
    return {
        "from_top_left_m": [[round(v, 6) for v in p] for p in (a, b)],
        "span_u_m": round(dx, 6), "span_v_m": round(dy, 6),
        "length_m": round(math.hypot(dx, dy), 6),
        "fraction_u": round(dx/width, 6), "fraction_v": round(dy/height, 6),
        "outside_reference": any(x < -1e-7 or y < -1e-7 or
                                 x > width+1e-7 or y > height+1e-7 for x, y in (a, b)),
        "control_errors_m": [round(error, 6) for error in errors],
        "max_control_error_m": round(max(errors), 6) if errors else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=float, nargs=2, required=True, metavar=("WIDTH_M","HEIGHT_M"))
    parser.add_argument("--corners", type=float, nargs=8, required=True,
                        help="pixel pairs clockwise TL TR BR BL")
    parser.add_argument("--segment", type=float, nargs=4, required=True,
                        help="two pixel pairs on the same plane")
    parser.add_argument("--control", type=float, nargs=4, action="append", default=[],
                        help="independent pixel pair followed by expected U V metres from top left")
    args = parser.parse_args()
    try:
        result = measure(*args.size, args.corners, args.segment, args.control)
    except (ValueError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    sys.exit(main())
