"""Exact rational test for the Fourier bound in enclosures.tex.

With no arguments, verify the examples in the note. To search over s use
    python3 enclose.py 2 1/4 4
For a single test use
    python3 enclose.py 2 1/4 4 13/10 -N 64 -J 2
Numbers may be integers, fractions or decimal strings. No floating-point
operations, quadrature libraries, sampling or model data are needed.
"""

import argparse
from fractions import Fraction as Q
from math import ceil


def rational(value):
    if isinstance(value, float):
        raise TypeError("Pass rational numbers or strings, not binary floats")
    return Q(value)


def validate(d, xi, N, J):
    if not (isinstance(d, int) and d >= 2 and 0 < xi < 1):
        raise ValueError("Require d >= 2 and 0 < xi < 1")
    if N < 2 or J < 0 or J % 2:
        raise ValueError("Require N >= 2 and J even and nonnegative")


def bounds(d, xi, s, N, J):
    """Return a lower bound on D and an upper bound on C, both divided by L_d."""
    xi, s = map(rational, (xi, s))
    validate(d, xi, N, J)
    if not 0 < s < 2 - xi:
        raise ValueError("Require 0 < s < 2 - xi")
    a, b = d + s, d + 2 - xi
    h, lower, upper = Q(1), Q(0), Q(0)
    for n in range(N):
        u, v = 2*n + xi, 2*n + 2 - s
        lower += h * a * (v - u) * (u + v + a) / (u * v * (u + a) * (v + a))
        for j in range(J + 1):
            t = v + j*b
            upper += (-1)**j * h * 2*a*a / (t * (t + a) * (t + 2*a))
        h *= (1 + xi/(2*n + 2)) * (1 + xi/(2*n + d + 2))
    # At this point h = h_N. Bound the full remaining positive C series.
    upper += a*a*h / (4*N*(N - 1))
    return lower, upper


def check(d, xi, p, s, N, J):
    """Print the result for exact inputs and return whether the test passes."""
    xi, p, s = map(rational, (xi, p, s))
    if p <= 2:
        raise ValueError("Require p > 2")
    lower, upper = bounds(d, xi, s, N, J)
    gap = lower - (p - 2)*upper
    label = f"d={d} xi={xi} p={p} s={s} N={N} J={J}"
    if gap < 0:
        print(f"{label}   inconclusive")
        return False
    # Round the margin DOWN for display only. Decisions use the full fraction.
    units = int(gap * 10**6)
    print(f"{label}   margin >= {units}/1000000"
          f"   tau >= {p*s/2}   Delta <= {p*(2 - xi - s)/2}")
    return True


def search(d, xi, p, N, J, grid):
    """Find the largest passing s on a grid of spacing 1/grid."""
    xi, p = map(rational, (xi, p))
    validate(d, xi, N, J)
    if p <= 2 or grid < 1:
        raise ValueError("Require p > 2 and grid >= 1")
    # The n-th drift term decreases with s, as v_n < u_n + a.
    # The even geometric polynomial in r^b is positive and independent
    # of s, while r^(1-s), (1-r^a)^2 and the tail bound increase with s.
    low, high = 0, ceil((2 - xi)*grid)
    while high - low > 1:
        mid = (low + high) // 2
        lower, upper = bounds(d, xi, Q(mid, grid), N, J)
        if lower >= (p - 2)*upper:
            low = mid
        else:
            high = mid
    if low == 0 or p*Q(low, grid)/2 <= 2 - xi:
        print("No improvement over the draft's bound on this grid.")
        return False
    return check(d, xi, p, Q(low, grid), N, J)


EXAMPLES = (
    (2, "1/10", 4, "853/500", 128, 8),
    (2, "1/4", 4, "13/10", 64, 2),
    (2, "1/4", 4, "1307/1000", 128, 8),
    (3, "1/4", 4, "63/50", 64, 8),
    (2, "1/3", 4, "11/10", 32, 4),
    (2, "1/2", 4, "151/200", 128, 8),
    (2, "1/4", "5/2", "81/50", 32, 4),
    (2, "1/4", 6, "19/20", 64, 4),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("parameters", nargs="*", metavar="PARAM",
                        help="d xi p [s], or none for the table")
    parser.add_argument("-N", type=int, default=64, help="number of angular series terms")
    parser.add_argument("-J", type=int, default=4, help="even degree for geometric bound")
    parser.add_argument("--grid", type=int, default=1000, help="denominator in the search for s")
    args = parser.parse_args()
    if not args.parameters:
        return 0 if all([check(*row) for row in EXAMPLES]) else 1
    if len(args.parameters) not in (3, 4):
        parser.error("supply d xi p and optionally s")
    d, xi, p = args.parameters[:3]
    try:
        if len(args.parameters) == 3:
            return 0 if search(int(d), xi, p, args.N, args.J, args.grid) else 1
        s = args.parameters[3]
        return 0 if check(int(d), xi, p, s, args.N, args.J) else 1
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
