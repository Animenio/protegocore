from __future__ import annotations


def round_half_up_div(numer: int, denom: int) -> int:
    if isinstance(numer, bool) or isinstance(denom, bool):
        raise TypeError("NON_INTEGER_INPUT")
    if not isinstance(numer, int) or not isinstance(denom, int):
        raise TypeError("NON_INTEGER_INPUT")
    if denom <= 0:
        raise ValueError("INVALID_DENOM")
    q, r = divmod(numer, denom)
    if 2 * r >= denom:
        return q + 1
    return q


def compute_split(
    total_cents: int,
    user_pct_bps: int,
    *,
    min_bps: int = 500,
    max_bps: int = 10000,
) -> tuple[int, int, int]:
    for value in (total_cents, user_pct_bps, min_bps, max_bps):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("NON_INTEGER_INPUT")
    if total_cents < 0:
        raise ValueError("NEGATIVE_TOTAL")
    eff_bps = max(user_pct_bps, min_bps)
    eff_bps = max(min_bps, min(eff_bps, max_bps))

    if total_cents == 0:
        return 0, 0, eff_bps

    max_int = 2**63 - 1
    if eff_bps > 0 and total_cents > max_int // eff_bps:
        raise ValueError("OVERFLOW")

    numer = total_cents * eff_bps
    alloc_b = round_half_up_div(numer, 10000)
    alloc_a = total_cents - alloc_b

    if alloc_a + alloc_b != total_cents:
        raise AssertionError("INVARIANT_SUM")
    if alloc_a < 0 or alloc_b < 0 or alloc_b > total_cents:
        raise AssertionError("INVARIANT_RANGE")

    return alloc_a, alloc_b, eff_bps
