from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

NonEmptyString = Annotated[str, Field(min_length=1)]


class CampaignPolicy(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    max_per_user: int = Field(gt=0)
    daily_limit: int = Field(gt=0)
    allowed_contracts: list[NonEmptyString] = Field(min_length=1)
    allowed_operations: list[NonEmptyString] = Field(min_length=1)
    allowed_users: list[NonEmptyString] = Field(default_factory=list)
    first_transaction_only: bool = False
    starts_at: datetime | None = None
    expires_at: datetime | None = None

    @field_validator("starts_at", "expires_at")
    @classmethod
    def require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.utcoffset() is None:
            raise ValueError("timestamps must include a timezone")
        return value

    def model_post_init(self, __context: object) -> None:
        if (
            self.starts_at is not None
            and self.expires_at is not None
            and self.expires_at <= self.starts_at
        ):
            raise ValueError("expires_at must be later than starts_at")


class CampaignCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    campaign_id: str = Field(min_length=1, max_length=64)
    sponsor: str = Field(min_length=1, max_length=128)
    token: str = Field(min_length=1, max_length=128)
    budget: int = Field(gt=0)
    policy: CampaignPolicy


class CampaignSummary(BaseModel):
    campaign_id: str
    sponsor: str
    token: str
    budget: int
    spent: int
    remaining: int
    paused: bool
    policy: CampaignPolicy
    created_at: datetime


class PauseRequest(BaseModel):
    paused: bool


class QuoteRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    campaign_id: NonEmptyString = Field(max_length=64)
    user: NonEmptyString = Field(max_length=128)
    contract: NonEmptyString = Field(max_length=128)
    operation: NonEmptyString = Field(max_length=128)
    fee: int = Field(gt=0)


class QuoteResponse(BaseModel):
    approved: bool
    reason: str
    campaign_id: str
    fee: int
    token: str


class UserUsage(BaseModel):
    user: str
    spent: int


class FailureReason(BaseModel):
    reason: str
    count: int


class CampaignUsage(BaseModel):
    campaign_id: str
    token: str
    spent: int
    remaining: int
    per_user: list[UserUsage]
    failure_reasons: list[FailureReason]
