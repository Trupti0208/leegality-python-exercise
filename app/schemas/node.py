from pydantic import BaseModel, ConfigDict, Field


class NodeCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Node name")


class NodeResponse(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)
