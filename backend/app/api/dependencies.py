from fastapi import Request

from ..store import CampaignStore


def get_store(request: Request) -> CampaignStore:
    return request.app.state.store
