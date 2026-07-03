from datetime import datetime, timezone

from sqlalchemy import (Column, DateTime, Float, ForeignKey, Index, Integer,
                        Text)
from sqlalchemy.orm import relationship

from app.core.database import Base


class RouteHistory(Base):
    __tablename__ = "route_histories"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(
        Integer, ForeignKey("nodes.id", ondelete="SET NULL"), nullable=True, index=True
    )
    destination_id = Column(
        Integer, ForeignKey("nodes.id", ondelete="SET NULL"), nullable=True, index=True
    )
    total_latency = Column(Float, nullable=False)
    path = Column(Text, nullable=False)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True
    )

    source_node = relationship(
        "Node", foreign_keys=[source_id], back_populates="route_histories_as_source"
    )
    destination_node = relationship(
        "Node",
        foreign_keys=[destination_id],
        back_populates="route_histories_as_destination",
    )

    __table_args__ = (
        Index("idx_route_source_dest", "source_id", "destination_id"),
        Index("idx_route_created_at", "created_at"),
    )
