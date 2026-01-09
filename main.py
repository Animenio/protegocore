from __future__ import annotations

import os

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse

from protegocore.api.routes import router
from protegocore.observability.logging import configure_logging
from protegocore.observability.metrics import render_metrics


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(title="ProtegoCore", version="0.1.0")
    api_keys = {key.strip() for key in os.getenv("PROTEGO_API_KEYS", "").split(",") if key.strip()}

    @app.middleware("http")
    async def api_key_guard(request: Request, call_next):
        if request.url.path in {"/health", "/metrics"}:
            return await call_next(request)
        key = request.headers.get("X-API-Key")
        if not key or key not in api_keys:
            return PlainTextResponse("Unauthorized", status_code=401)
        return await call_next(request)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/metrics", response_class=PlainTextResponse)
    def metrics() -> str:
        return render_metrics()

    app.include_router(router)
    return app


app = create_app()
