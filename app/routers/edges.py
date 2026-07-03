from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.edge import EdgeCreate, EdgeResponse
from app.services.edge_service import EdgeService

router = APIRouter(prefix="/edges", tags=["edges"])


@router.post("/", response_model=EdgeResponse, status_code=201)
def create_edge(edge_data: EdgeCreate, db: Session = Depends(get_db)) -> EdgeResponse:
    """Create a new network edge.

    Args:
        edge_data: Edge creation data with source, destination, and latency
        db: Database session

    Returns:
        Created edge with ID
    """
    edge_service = EdgeService(db)
    return edge_service.create_edge(edge_data)


@router.get("/", response_model=List[EdgeResponse])
def get_edges(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)) -> List[EdgeResponse]:
    """Get all network edges with pagination.

    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session

    Returns:
        List of edges
    """
    edge_service = EdgeService(db)
    return edge_service.get_all_edges(skip=skip, limit=limit)


@router.delete("/{edge_id}", status_code=204)
def delete_edge(edge_id: int, db: Session = Depends(get_db)) -> None:
    """Delete a network edge by ID.

    Args:
        edge_id: ID of the edge to delete
        db: Database session
    """
    edge_service = EdgeService(db)
    edge_service.delete_edge(edge_id)
