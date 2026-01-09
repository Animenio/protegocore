from __future__ import annotations

from protegocore.domain.models_execution import GateResult, TransactionContext
from protegocore.domain.types import ReasonCode


class SimpleGateService:
    def check_request(self, context: TransactionContext) -> GateResult:
        if context.region == "UNSUPPORTED":
            return GateResult(allowed=False, reason_code=ReasonCode.BLOCK_REGION_UNSUPPORTED, ui_message="Region unsupported.")
        if context.amount_minor > 1_000_000:
            return GateResult(
                allowed=False,
                reason_code=ReasonCode.BLOCK_WEEKLY_LIMIT_EXCEEDED,
                ui_message="Weekly limit exceeded.",
            )
        return GateResult(allowed=True, reason_code=ReasonCode.ALLOW_OK, ui_message="Allowed.")
