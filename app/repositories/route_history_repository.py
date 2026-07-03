import json
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy.orm import Session, joinedload

from app.models.route_history import RouteHistory
from app.repositories.base import BaseRepository


class RouteHistoryRepository(BaseRepository[RouteHistory]):
    """Repository for route history operations."""

    def __init__(self, db: Session):
        super().__init__(RouteHistory, db)

    def create_with_path(
        self,
        source_id: Optional[int],
        destination_id: Optional[int],
        total_latency: float,
        path: List[str],
    ) -> RouteHistory:
        """Create a route history record with path information."""
        db_obj = RouteHistory(
            source_id=source_id,
            destination_id=destination_id,
            total_latency=total_latency,
            path=json.dumps(path),
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj

    def get_filtered(
        self,
        source: Optional[str] = None,
        destination: Optional[str] = None,
        limit: Optional[int] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
    ) -> List[RouteHistory]:
        """Get route history with optional filters."""
        query = (
            self.db.query(RouteHistory)
            .options(
                joinedload(RouteHistory.source_node),
                joinedload(RouteHistory.destination_node),
            )
            .join(RouteHistory.source_node)
            .join(RouteHistory.destination_node)
        )

        if source:
            query = query.filter(RouteHistory.source_node.name == source)

        if destination:
            query = query.filter(RouteHistory.destination_node.name == destination)

        if date_from:
            query = query.filter(RouteHistory.created_at >= date_from)

        if date_to:
            query = query.filter(RouteHistory.created_at <= date_to)

        query = query.order_by(RouteHistory.created_at.desc())

        if limit:
            query = query.limit(limit)

        return query.all()

    def get_all_ordered(self, skip: int = 0, limit: int = 100) -> List[RouteHistory]:
        """Get all route history ordered by creation date."""
        return (
            self.db.query(RouteHistory)
            .order_by(RouteHistory.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
