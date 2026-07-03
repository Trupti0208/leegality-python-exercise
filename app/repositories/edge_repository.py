from typing import List, Optional

from sqlalchemy.orm import Session, joinedload

from app.models.edge import Edge
from app.repositories.base import BaseRepository


class EdgeRepository(BaseRepository[Edge]):
    def __init__(self, db: Session):
        super().__init__(Edge, db)

    def get_by_node_names(
        self, source_name: str, destination_name: str
    ) -> Optional[Edge]:
        return (
            self.db.query(Edge)
            .options(joinedload(Edge.source_node), joinedload(Edge.destination_node))
            .join(Edge.source_node)
            .join(Edge.destination_node)
            .filter(
                Edge.source_node.name == source_name,
                Edge.destination_node.name == destination_name,
            )
            .first()
        )

    def get_all_ordered(self, skip: int = 0, limit: int = 100) -> List[Edge]:
        return (
            self.db.query(Edge)
            .options(joinedload(Edge.source_node), joinedload(Edge.destination_node))
            .order_by(Edge.id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def exists_by_node_names(self, source_name: str, destination_name: str) -> bool:
        return (
            self.db.query(Edge)
            .join(Edge.source_node)
            .join(Edge.destination_node)
            .filter(
                Edge.source_node.name == source_name,
                Edge.destination_node.name == destination_name,
            )
            .first()
            is not None
        )

    def get_by_source_node_id(self, source_id: int) -> List[Edge]:
        return (
            self.db.query(Edge)
            .options(joinedload(Edge.source_node), joinedload(Edge.destination_node))
            .filter(Edge.source_id == source_id)
            .all()
        )

    def get_all_edges(self) -> List[Edge]:
        return (
            self.db.query(Edge)
            .options(joinedload(Edge.source_node), joinedload(Edge.destination_node))
            .all()
        )
