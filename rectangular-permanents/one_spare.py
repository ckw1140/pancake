"""Exact one-spare optimum for prescribed sums 1 + r_i, with entries in [0,1]."""
from fractions import Fraction
from sys import argv


def one_spare(ratios):
    """Return the maximum and an attaining layout in zero-based row indices.

    Each row has weight 1 in its own column. The other weight r_i goes to
    the partner's column for a pair, or the spare column for a star member.
    Ties favor fewer pairs. The scan after sorting takes O(n) arithmetic steps.
    """
    r = tuple(map(Fraction, ratios))
    if not r or any(x < 0 or x > 1 for x in r):
        raise ValueError("Provide at least one ratio, all in [0, 1]")
    order = sorted(range(len(r)), key=r.__getitem__, reverse=True)
    suffix = 1 + sum(r)
    prefix = Fraction(1)
    best, split = suffix, 0
    for end in range(2, len(r) + 1, 2):
        a, b = r[order[end-2]], r[order[end-1]]
        prefix *= 1 + a * b
        suffix -= a + b
        score = prefix * suffix
        if score > best:
            best, split = score, end
    pairs = list(zip(order[:split:2], order[1:split:2]))
    return best, pairs, order[split:]


if __name__ == "__main__":
    if not argv[1:]:
        raise SystemExit("Usage: python3 one_spare.py 1 1 1 1 1/2 1/2")
    try:
        value, pairs, star = one_spare(argv[1:])
    except (ValueError, ZeroDivisionError) as error:
        raise SystemExit(str(error)) from None
    print(f"maximum={value}  pairs={pairs}  star={star}")
