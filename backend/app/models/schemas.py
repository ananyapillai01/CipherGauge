
from pydantic import BaseModel, Field


class PasswordRequest(BaseModel):
    password: str = Field(
        ...,
        min_length=1,
        max_length=256,
        description="Password to analyze",
    )

class GeneratePasswordRequest(BaseModel):
    length: int = Field(default=16, ge=12, le=64)

class PasswordHistoryRequest(BaseModel):
    profile_id: str = Field(
        ...,
        min_length=1,
        max_length=64,
    )
    password: str = Field(
        ...,
        min_length=1,
        max_length=256,
    )

class PasswordHistoryClearRequest(BaseModel):
    profile_id: str = Field(
        ...,
        min_length=1,
        max_length=64,
    )