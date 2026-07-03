from sqlalchemy import (CheckConstraint, Column, Float, ForeignKey, Index,
                        Integer, UniqueConstraint)
from sqlalchemy.orm import relationship

from app.core.database import Base


class Edge(Base):
    __tablename__ = "edges"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(
        Integer, ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    destination_id = Column(
        Integer, ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    latency = Column(Float, nullable=False)

    source_node = relationship(
        "Node", foreign_keys=[source_id], back_populates="source_edges"
    )
    destination_node = relationship(
        "Node", foreign_keys=[destination_id], back_populates="destination_edges"
    )

    __table_args__ = (
        UniqueConstraint("source_id", "destination_id", name="unique_edge"),
        CheckConstraint("latency > 0", name="check_latency_positive"),
        Index("idx_edge_source_dest", "source_id", "destination_id"),
    )
