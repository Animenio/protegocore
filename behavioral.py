from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from protegocore.config import thresholds


@dataclass(frozen=True)
class BehavioralResult:
    alert: bool
    alert_codes: list[str]
    set_cooldown_until_ms: int | None
    debug_features: dict[str, Any]


def evaluate_behavioral_risk(
    *,
    amount_cents: int,
    now_ms: int,
    rolling_avg_3m_cents: int,
    dep_10m_count: int,
    sum_30m_cents: int,
    monthly_limit_cents: int,
    mcc_in_scope: bool,
) -> BehavioralResult:
    if not mcc_in_scope:
        return BehavioralResult(alert=False, alert_codes=[], set_cooldown_until_ms=None, debug_features={})

    baseline_cents = max(rolling_avg_3m_cents, thresholds.BASELINE_FLOOR_CENTS)
    ratio = amount_cents / baseline_cents
    alert_codes: list[str] = []

    if ratio >= thresholds.RATIO_ALERT_THRESHOLD:
        alert_codes.append("SPIKE_VS_BASELINE")
    if dep_10m_count >= thresholds.DEP_10M_ALERT_THRESHOLD:
        alert_codes.append("HIGH_VELOCITY_10M")

    burn_rate_active = False
    burn_threshold_cents = None
    if monthly_limit_cents > 0:
        burn_threshold_cents = int(thresholds.BURN_30M_THRESHOLD_SHARE * monthly_limit_cents)
        if sum_30m_cents + amount_cents >= burn_threshold_cents:
            alert_codes.append("BURN_RATE_30M")
            burn_rate_active = True

    pause_due_velocity = dep_10m_count >= thresholds.DEP_10M_PAUSE_THRESHOLD
    pause_due_ratio = ratio >= thresholds.RATIO_PAUSE_THRESHOLD
    pause_due_burn = False
    if burn_rate_active and burn_threshold_cents is not None:
        pause_due_burn = sum_30m_cents + amount_cents >= int(
            burn_threshold_cents * thresholds.BURN_30M_PAUSE_MULTIPLIER
        )

    set_cooldown_until_ms = None
    if pause_due_velocity or pause_due_ratio or pause_due_burn:
        set_cooldown_until_ms = now_ms + thresholds.NUDGE_COOLDOWN_MS
        alert_codes.append("PAUSE_30M_SUGGESTED")

    debug_features = {
        "ratio": ratio,
        "baseline_cents": baseline_cents,
        "dep_10m_count": dep_10m_count,
        "sum_30m_cents": sum_30m_cents,
        "monthly_limit_cents": monthly_limit_cents,
        "burn_threshold_cents": burn_threshold_cents,
    }

    return BehavioralResult(
        alert=bool(alert_codes),
        alert_codes=alert_codes,
        set_cooldown_until_ms=set_cooldown_until_ms,
        debug_features=debug_features,
    )
