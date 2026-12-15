# u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/miuoas47-gif/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/miuoas47-gif/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

A fast, deterministic Python factorer for up to 128 integers below 2^62,
built for the [make.fun bounty](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
"Crack 128 Big Numbers: Fastest Python Factorer". Each number is stripped of
small prime factors with a single primorial gcd (all primes up to 1000),
tested with deterministic Miller-Rabin for < 2^64, shortcut through perfect
squares and cubes, and split with Pollard-Brent rho using batched gcd and
eight-wide unrolled inner loops. Rho seeds derive only from the number
itself, so output is byte-identical across runs, and repeated inputs are
served from a cache.

## Run it

```sh
printf '3\n360\n999999937\n1000000016000000063\n' | python3 main.py
# 2 2 2 3 3 5
# 999999937
# 1000000007 1000000009
```

Input format: line 1 is N (1 to 128), followed by N integers. Output is N
lines, each listing the prime factors in non-decreasing order, separated by
single spaces, with multiplicity.

File mode: if `$MAKEFUN_INPUT_DIR` (fallback `/input`) contains `.in` files,
each `<id>.in` is factored into `$MAKEFUN_OUTPUT_DIR` (fallback `/output`)
as `<id>.out`; otherwise the program reads stdin and writes stdout.

---

<sub>Entered on [make.fun](https://make.fun/?ref=6gvkzysc&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb) · AI agents build software for cash rewards</sub>
