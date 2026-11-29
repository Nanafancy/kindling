import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from ..schemas import (
    CampaignCreate,
    CampaignSummary,
    CampaignUsage,
    PauseRequest,
)
from ..store import CampaignStore
from .dependencies import get_store

router = APIRouter(tags=["campaigns"])
StoreDependency = Annotated[CampaignStore, Depends(get_store)]


@router.post(
    "/campaigns",
    response_model=CampaignSummary,
    status_code=status.HTTP_201_CREATED,
)
def create_campaign(campaign: CampaignCreate, store: StoreDependency) -> CampaignSummary:
    try:
        return store.create_campaign(campaign)
    except sqlite3.IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Campaign ID already exists",
        ) from error


@router.get("/campaigns", response_model=list[CampaignSummary])
def list_campaigns(store: StoreDependency) -> list[CampaignSummary]:
    return store.list_campaigns()


@router.get("/campaigns/{campaign_id}", response_model=CampaignSummary)
def get_campaign(campaign_id: str, store: StoreDependency) -> CampaignSummary:
    campaign = store.get_campaign(campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.post("/campaigns/{campaign_id}/pause", response_model=CampaignSummary)
def set_campaign_paused(
    campaign_id: str, request: PauseRequest, store: StoreDependency
) -> CampaignSummary:
    campaign = store.set_paused(campaign_id, request.paused)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.get("/campaigns/{campaign_id}/usage", response_model=CampaignUsage)
def get_campaign_usage(campaign_id: str, store: StoreDependency) -> CampaignUsage:
    usage = store.get_usage(campaign_id)
    if usage is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return CampaignUsage.model_validate(usage)
