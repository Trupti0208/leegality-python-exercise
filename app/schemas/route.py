from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ShortestRouteRequest(BaseModel):
    source: str = Field(
        ..., min_length=1, max_length=255, description="Source node name"
    )
    destination: str = Field(
        ..., min_length=1, max_length=255, description="Destination node name"
    )


class ShortestRouteResponse(BaseModel):
    total_latency: float
    path: list[str]


class RouteHistoryResponse(BaseModel):
    id: int
    source: str
    destination: str
    total_latency: float
    path: list[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RouteHistoryFilters(BaseModel):
    source: Optional[str] = Field(None, description="Filter by source node name")
    destination: Optional[str] = Field(
        None, description="Filter by destination node name"
    )
    limit: Optional[int] = Field(
        None, ge=1, le=100, description="Maximum number of results"
    )
    date_from: Optional[datetime] = Field(None, description="Filter by date from")
    date_to: Optional[datetime] = Field(None, description="Filter by date to")
