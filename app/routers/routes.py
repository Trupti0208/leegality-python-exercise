from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.route import (RouteHistoryFilters, RouteHistoryResponse,
                               ShortestRouteRequest, ShortestRouteResponse)
from app.services.route_service import RouteService

router = APIRouter(prefix="/routes", tags=["routes"])


@router.post("/shortest", response_model=ShortestRouteResponse)
def find_shortest_route(
    route_request: ShortestRouteRequest, db: Session = Depends(get_db)
) -> ShortestRouteResponse:
    """Find the shortest path between two nodes using Dijkstra's algorithm.

    Args:
        route_request: Request containing source and destination node names
        db: Database session

    Returns:
        Shortest route with total latency and path
    """
    route_service = RouteService(db)
    return route_service.find_shortest_route(route_request)


@router.get("/history", response_model=List[RouteHistoryResponse])
def get_route_history(
    source: Optional[str] = Query(None, description="Filter by source node name"),
    destination: Optional[str] = Query(
        None, description="Filter by destination node name"
    ),
    limit: Optional[int] = Query(
        None, ge=1, le=100, description="Maximum number of results"
    ),
    date_from: Optional[datetime] = Query(None, description="Filter by date from"),
    date_to: Optional[datetime] = Query(None, description="Filter by date to"),
    db: Session = Depends(get_db),
) -> List[RouteHistoryResponse]:
    """Get route calculation history with optional filters.

    Args:
        source: Filter by source node name
        destination: Filter by destination node name
        limit: Maximum number of results to return
        date_from: Filter by date from
        date_to: Filter by date to
        db: Database session

    Returns:
        List of route history records
    """
    filters = RouteHistoryFilters(
        source=source,
        destination=destination,
        limit=limit,
        date_from=date_from,
        date_to=date_to,
    )
    route_service = RouteService(db)
    return route_service.get_route_history(filters)
