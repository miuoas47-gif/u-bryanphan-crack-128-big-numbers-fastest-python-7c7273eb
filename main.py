#!/usr/bin/env python3
"""Fast deterministic factorer for up to 128 integers below 2**62.

Pipeline per number: primorial-gcd trial division by all primes <= 1000,
deterministic Miller-Rabin for < 2**64, perfect square/cube shortcuts,
then Pollard-Brent rho with batched gcd.  Rho seeds are derived only from
the number itself, so output is byte-identical across runs.
"""
import os
import sys
from math import gcd, isqrt, prod


def _primes_upto(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * len(sieve[i * i :: i])
    return [i for i in range(2, limit + 1) if sieve[i]]


_SMALL = _primes_upto(1000)
_PRIMORIAL = prod(_SMALL)

# Deterministic Miller-Rabin base sets by size (well-known thresholds).
_BASES_SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
_BASES_64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in _BASES_SMALL:
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    if n < 4759123141:
        bases = (2, 7, 61)
    else:
        bases = _BASES_64
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n):
    """Return a nontrivial factor of composite n (Pollard-Brent).

    Inner loops are unrolled eight-wide: the advance phase is a pure
    quadratic iteration, and the comparison phase folds eight differences
    into the batched-gcd product with a single modular reduction.  Batch
    size 64 keeps gcd calls rare without overshooting a collision by
    many steps.
    """
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    _gcd = gcd
    c = 1
    while True:
        y = 2 + (n % 89)
        r = 1
        q = 1
        g = 1
        x = y
        ys = y
        while g == 1:
            x = y
            # Advance y by r steps (r is a power of two).
            left = r
            while left >= 8:
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                y = (y * y + c) % n
                left -= 8
            while left:
                y = (y * y + c) % n
                left -= 1
            k = 0
            while k < r and g == 1:
                ys = y
                m = r - k
                if m > 64:
                    m = 64
                left = m
                while left >= 8:
                    y = (y * y + c) % n
                    d1 = x - y
                    y = (y * y + c) % n
                    d2 = x - y
                    y = (y * y + c) % n
                    d3 = x - y
                    y = (y * y + c) % n
                    d4 = x - y
                    y = (y * y + c) % n
                    d5 = x - y
                    y = (y * y + c) % n
                    d6 = x - y
                    y = (y * y + c) % n
                    d7 = x - y
                    y = (y * y + c) % n
                    q = q * d1 * d2 * d3 * d4 * d5 * d6 * d7 * (x - y) % n
                    left -= 8
                while left:
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                    left -= 1
                g = _gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = _gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def _factor_into(n, out, cache):
    """Append prime factors of n to out using an explicit stack."""
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        hit = cache.get(m)
        if hit is not None:
            out.extend(hit)
            continue
        # Strip small prime factors in one gcd against the primorial.
        if gcd(m, _PRIMORIAL) > 1:
            for p in _SMALL:
                if p * p > m:
                    break
                while m % p == 0:
                    out.append(p)
                    m //= p
                if m == 1:
                    break
            if m == 1:
                continue
        if is_prime(m):
            out.append(m)
            continue
        root = isqrt(m)
        if root * root == m:
            stack.append(root)
            stack.append(root)
            continue
        # Perfect cube shortcut (higher prime powers are squares/cubes
        # or have a prime base <= 1000, already stripped above).
        cube = round(m ** (1.0 / 3.0))
        for cand in (cube - 2, cube - 1, cube, cube + 1, cube + 2):
            if cand > 1 and cand * cand * cand == m:
                stack.append(cand)
                stack.append(cand)
                stack.append(cand)
                break
        else:
            d = _rho(m)
            stack.append(d)
            stack.append(m // d)


def factor(n, cache):
    hit = cache.get(n)
    if hit is not None:
        return hit
    out = []
    _factor_into(n, out, cache)
    out.sort()
    cache[n] = out
    return out


def solve_text(text, cache):
    data = text.split()
    if not data:
        return ""
    count = int(data[0])
    values = [int(tok) for tok in data[1 : 1 + count]]
    lines = [" ".join(map(str, factor(v, cache))) for v in values]
    return "\n".join(lines) + ("\n" if lines else "")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    try:
        names = sorted(name for name in os.listdir(in_dir) if name.endswith(".in"))
    except OSError:
        names = []
    cache = {}
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "r", encoding="utf-8") as fh:
                result = solve_text(fh.read(), cache)
            out_name = name[:-3] + ".out"
            with open(os.path.join(out_dir, out_name), "w", encoding="utf-8") as fh:
                fh.write(result)
    else:
        sys.stdout.write(solve_text(sys.stdin.read(), cache))


if __name__ == "__main__":
    main()
