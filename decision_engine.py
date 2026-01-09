from __future__ import annotations

from protegocore.config import thresholds
from protegocore.core.allocation import compute_split
from protegocore.core.behavioral import evaluate_behavioral_risk
from protegocore.domain.errors import GatekeeperBlock
from protegocore.domain.types import Decision, MoneyCents, ReasonCode, TxInput


class ProtegoDecisionEngine:
    ratio_alert: float = thresholds.RATIO_ALERT
    burst_alert_10m: int = thresholds.BURST_ALERT_10M
    burst_alert_share_30m: float = thresholds.BURST_ALERT_SHARE_30M
    ratio_infinite: float = thresholds.RATIO_INFINITE

    def decide(
        self,
        tx: TxInput,
        *,
        monthly_spend_cents: int,
        monthly_limit_cents: int,
        rolling_avg_3m_cents: int,
        dep_10m_count: int,
        sum_30m_cents: int,
        cooldown_until_ms: int,
        savings_pct_bps: int,
        now_ms: int,
        mcc_in_scope: bool,
    ) -> Decision:
        amount_cents = int(tx.amount_cents)
        if amount_cents <= 0:
            raise GatekeeperBlock(ReasonCode.VALIDATION_ERROR)
        if now_ms < cooldown_until_ms:
            raise GatekeeperBlock(ReasonCode.BLOCK_COOLDOWN_ACTIVE)
        if not mcc_in_scope:
            raise GatekeeperBlock(ReasonCode.BLOCK_REGION_UNSUPPORTED)
        if monthly_limit_cents == 0:
            raise GatekeeperBlock(ReasonCode.BLOCK_RISK_HIGH)
        if _checked_add(monthly_spend_cents, amount_cents) > monthly_limit_cents:
            raise GatekeeperBlock(ReasonCode.BLOCK_WEEKLY_LIMIT_EXCEEDED)

        behavioral = evaluate_behavioral_risk(
            amount_cents=amount_cents,
            now_ms=now_ms,
            rolling_avg_3m_cents=rolling_avg_3m_cents,
            dep_10m_count=dep_10m_count,
            sum_30m_cents=sum_30m_cents,
            monthly_limit_cents=monthly_limit_cents,
            mcc_in_scope=mcc_in_scope,
        )
        cooldown_new = behavioral.set_cooldown_until_ms

        alloc_a_cents, alloc_b_cents, _ = compute_split(
            amount_cents,
            savings_pct_bps,
        )

        features = {
            **behavioral.debug_features,
            "alert_codes": behavioral.alert_codes,
        }

        return Decision(
            allowed=True,
            reason_code=None,
            alert=behavioral.alert,
            cooldown_until_ms=cooldown_new,
            alloc_a_cents=MoneyCents(alloc_a_cents),
            alloc_b_cents=MoneyCents(alloc_b_cents),
            features=features,
        )


def _checked_add(left: int, right: int) -> int:
    total = left + right
    if total < 0:
        raise GatekeeperBlock(ReasonCode.VALIDATION_ERROR)
    return total
