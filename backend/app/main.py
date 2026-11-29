from fastapi import FastAPI

from .api.campaigns import router as campaigns_router
from .api.sponsor import router as sponsor_router
from .store import SQLiteCampaignStore


def create_app(database_path: str | None = None) -> FastAPI:
    app = FastAPI(
        title="Kindling API",
        description=(
            "Local MVP for campaign policy quotes and usage reporting. "
            "It does not authenticate sponsors or submit transactions to Stellar."
        ),
        version="0.1.0",
    )
    app.state.store = SQLiteCampaignStore(database_path)
    app.include_router(campaigns_router)
    app.include_router(sponsor_router)

    @app.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
