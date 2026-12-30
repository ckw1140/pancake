"""Rational checks of the numerical margins in §§3–9 of the nearly balanced paper."""

from fractions import Fraction as Q
from math import factorial


def e(power):
    return Q(1, 10**power)


def check():
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    # Throughout, 1/n <= inv_n and 1/d <= inv_d. All constants are exact.
    inv_n, inv_d = e(150), 7 * e(150)
    tau = e(90)
    deg, marginal = e(148), e(145)

    # §§3–4. If no derangement has positive weight, discard f >= 2.
    loss = 49 * e(79)
    assert loss <= 5 * e(78)
    assert e(79) + 2 * loss <= e(76)
    assert e(56) - loss >= e(57) > 147 * 10**5 * e(76)

    # §5. Degree and pair marginals, including deleted diagonal entries.
    assert 6 * e(150) <= deg
    assert (1 + deg) * (deg + inv_d) + deg < marginal
    assert deg + inv_d <= e(147)
    assert 3 * e(147) < e(145)  # scaling and rank-one completion
    assert (1 + deg) * e(145) < e(143) and 7 * e(143) < e(141)

    # Bad roots and monochromatic triangles in a putative large bad set B.
    assert 7**5 * e(500) / e(280) == 7**5 * e(220) < e(16)
    ramsey = 3
    for colours in range(2, 8):
        ramsey = colours * (ramsey - 1) + 2
    assert ramsey <= 10**5
    inv_b = inv_n / e(16)
    assert (1 - inv_b) * (1 - 2 * inv_b) > Q(1, 2)
    assert e(16)**2 / (2 * 10**15) > e(54) / 49

    # §6. Surviving terms force R and exclude F, even after avoiding three vertices.
    assert 7 * factorial(7) * 2 * tau < e(85)
    assert 2 * tau - e(143) > tau
    assert 2 * tau - (1 + deg) * e(145) > tau
    assert tau - 21 * inv_d >= tau / 2
    assert tau**3 / 4 > e(280)
    assert 2 * (e(85) + e(143)) < e(79)
    assert 2 * e(54) - e(141) - e(85) > e(56)
    print(f"Sections 3-6 OK, seven-colour Ramsey bound {ramsey}")

    # §7. Normalize the cross-pair error by d^2, then the W errors by n^2.
    assert e(15) / 21 >= e(17)
    assert 20 * marginal < e(143)
    assert 3 * e(143) + 70 * tau < e(85)
    assert (e(85) / 49 + inv_n) / e(41) < e(42)
    assert 2 * e(41) + 4 * deg / 7 < e(40)
    assert e(17) * (2 * (1 - deg) / 7 - e(42)) > e(18)
    assert e(85) / 49 + 2 * e(40) < e(39)
    assert 1 - 2 * (1 + deg) / 7 > Q(1, 2)
    assert (e(18) / 7 - inv_n) / 2 > e(39)

    # §8. Off-diagonal sums, exceptional incidences, majority of a missing colour.
    assert 2 * e(16) + e(15) <= 2 * e(15)
    assert marginal + 35 * tau < e(86)
    assert 7 * marginal + 6 * e(86) < e(84)
    assert 70 * tau / e(40) < e(40)
    assert (2 + 2 * e(84) + e(40)) / (1 - deg) < Q('2.01')
    assert Q('2.01') + 1 + deg < Q('3.02')
    assert 2 * e(15) + e(40) < e(13)
    assert 1 - e(13) - Q('3.02') / 7 > Q(1, 2)
    print("Sections 7-8 OK, cross-pair and majority margins")

    # §9. J-degree, closed two-balls, common neighbours and external colours.
    assert deg + 7 * e(13) + 35 * tau / e(36) < e(10)
    assert 4 - 3 * deg - 2 * e(36) - (1 + deg) > Q('2.99')
    assert inv_d + 1 + deg + (1 + e(84)) / Q('2.99') < Q('1.34')
    assert 2 * (1 - e(10)) - Q('1.34') > Q('0.65') > (1 + e(10)) / 2
    assert deg + e(10) < e(9)
    assert 3 * e(9) + 2 * e(36) < 4 * e(9)
    assert 8 * e(9) / (1 - e(10)) < e(7)
    assert 1 - e(7) > Q('0.999') > e(9) / (1 - e(10))
    assert Q('1.34') < 7 * (1 - e(13))
    assert (1 + deg) / Q('0.999') < Q('1.01')
    assert 6 * Q('1.01') < 7 * (1 - e(13))
    assert 1 - e(10) > Q('0.99') and 8 * Q('0.99') > 7
    assert 2 * Q('0.999') * Q('0.99') > 1 + deg
    print("Section 9 OK, diameter at most 2 and exactly 7 components under the reductions")


if __name__ == "__main__":
    check()
