from typing import List

from sqlalchemy.orm import Session

from app.core.logging import logger
from app.exceptions.exceptions import (DuplicateResourceException,
                                       ResourceNotFoundException)
from app.repositories.edge_repository import EdgeRepository
from app.repositories.node_repository import NodeRepository
from app.schemas.edge import EdgeCreate, EdgeResponse


class EdgeService:
    def __init__(self, db: Session):
        self.edge_repository = EdgeRepository(db)
        self.node_repository = NodeRepository(db)

    def create_edge(self, edge_data: EdgeCreate) -> EdgeResponse:
        source_node = self.node_repository.get_by_name(edge_data.source)
        if not source_node:
            logger.warning(f"Source node not found: {edge_data.source}")
            raise ResourceNotFoundException(
                message=f"Source node '{edge_data.source}' does not exist"
            )

        destination_node = self.node_repository.get_by_name(edge_data.destination)
        if not destination_node:
            logger.warning(f"Destination node not found: {edge_data.destination}")
            raise ResourceNotFoundException(
                message=f"Destination node '{edge_data.destination}' does not exist"
            )

        if self.edge_repository.exists_by_node_names(
            edge_data.source, edge_data.destination
        ):
            logger.warning(
                f"Attempt to create duplicate edge: {edge_data.source} -> "
                f"{edge_data.destination}"
            )
            raise DuplicateResourceException(
                message=f"Edge from '{edge_data.source}' to "
                f"'{edge_data.destination}' already exists"
            )

        edge = self.edge_repository.create(
            source_id=source_node.id,
            destination_id=destination_node.id,
            latency=edge_data.latency,
        )
        logger.info(
            f"Created edge with id {edge.id} from '{edge_data.source}' to "
            f"'{edge_data.destination}'"
        )
        return EdgeResponse(
            id=edge.id,
            source=edge_data.source,
            destination=edge_data.destination,
            latency=edge.latency,
        )

    def get_edge_by_id(self, edge_id: int) -> EdgeResponse:
        edge = self.edge_repository.get_by_id(edge_id)
        if not edge:
            logger.warning(f"Edge not found with id {edge_id}")
            raise ResourceNotFoundException(message=f"Edge with id {edge_id} not found")
        return EdgeResponse(
            id=edge.id,
            source=edge.source_node.name,
            destination=edge.destination_node.name,
            latency=edge.latency,
        )

    def get_all_edges(self, skip: int = 0, limit: int = 100) -> List[EdgeResponse]:
        edges = self.edge_repository.get_all_ordered(skip=skip, limit=limit)
        return [
            EdgeResponse(
                id=edge.id,
                source=edge.source_node.name,
                destination=edge.destination_node.name,
                latency=edge.latency,
            )
            for edge in edges
        ]

    def delete_edge(self, edge_id: int) -> None:
        edge = self.edge_repository.get_by_id(edge_id)
        if not edge:
            logger.warning(f"Edge not found with id {edge_id}")
            raise ResourceNotFoundException(message=f"Edge with id {edge_id} not found")
        self.edge_repository.delete(edge)
        logger.info(f"Deleted edge with id {edge_id}")

    def get_all_edges_for_graph(self) -> List[tuple]:
        edges = self.edge_repository.get_all_edges()
        return [
            (edge.source_node.name, edge.destination_node.name, edge.latency)
            for edge in edges
        ]
