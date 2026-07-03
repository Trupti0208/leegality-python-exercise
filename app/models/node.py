from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base


class Node(Base):
    __tablename__ = "nodes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)

    source_edges = relationship(
        "Edge",
        foreign_keys="Edge.source_id",
        back_populates="source_node",
        cascade="all, delete-orphan",
    )
    destination_edges = relationship(
        "Edge",
        foreign_keys="Edge.destination_id",
        back_populates="destination_node",
        cascade="all, delete-orphan",
    )
    route_histories_as_source = relationship(
        "RouteHistory",
        foreign_keys="RouteHistory.source_id",
        back_populates="source_node",
    )
    route_histories_as_destination = relationship(
        "RouteHistory",
        foreign_keys="RouteHistory.destination_id",
        back_populates="destination_node",
    )
