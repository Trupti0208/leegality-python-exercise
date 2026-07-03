from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.node import NodeCreate, NodeResponse
from app.services.node_service import NodeService

router = APIRouter(prefix="/nodes", tags=["nodes"])


@router.post("/", response_model=NodeResponse, status_code=201)
def create_node(node_data: NodeCreate, db: Session = Depends(get_db)) -> NodeResponse:
    """Create a new network node.

    Args:
        node_data: Node creation data with name
        db: Database session

    Returns:
        Created node with ID
    """
    node_service = NodeService(db)
    return node_service.create_node(node_data)


@router.get("/", response_model=List[NodeResponse])
def get_nodes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)) -> List[NodeResponse]:
    """Get all network nodes with pagination.

    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session

    Returns:
        List of nodes
    """
    node_service = NodeService(db)
    return node_service.get_all_nodes(skip=skip, limit=limit)


@router.delete("/{node_id}", status_code=204)
def delete_node(node_id: int, db: Session = Depends(get_db)) -> None:
    """Delete a network node by ID.

    Args:
        node_id: ID of the node to delete
        db: Database session
    """
    node_service = NodeService(db)
    node_service.delete_node(node_id)
