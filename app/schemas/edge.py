from pydantic import BaseModel, ConfigDict, Field


class EdgeCreate(BaseModel):
    source: str = Field(
        ..., min_length=1, max_length=255, description="Source node name"
    )
    destination: str = Field(
        ..., min_length=1, max_length=255, description="Destination node name"
    )
    latency: float = Field(
        ..., gt=0, description="Edge latency (must be greater than 0)"
    )


class EdgeResponse(BaseModel):
    id: int
    source: str
    destination: str
    latency: float

    model_config = ConfigDict(from_attributes=True)
