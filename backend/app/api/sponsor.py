from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from ..schemas import QuoteRequest, QuoteResponse
from ..store import CampaignStore
from .dependencies import get_store

router = APIRouter(prefix="/sponsor", tags=["sponsor"])
StoreDependency = Annotated[CampaignStore, Depends(get_store)]


@router.post("/quote", response_model=QuoteResponse)
def quote_sponsorship(request: QuoteRequest, store: StoreDependency) -> QuoteResponse:
    campaign = store.get_campaign(request.campaign_id)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    reason = store.quote(
        campaign_id=request.campaign_id,
        user=request.user,
        contract=request.contract,
        operation=request.operation,
        fee=request.fee,
    )
    return QuoteResponse(
        approved=reason == "eligible",
        reason=reason,
        campaign_id=request.campaign_id,
        fee=request.fee,
        token=campaign.token,
    )
