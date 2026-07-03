from typing import List

from sqlalchemy.orm import Session

from app.core.logging import logger
from app.exceptions.exceptions import (DuplicateResourceException,
                                       ResourceNotFoundException)
from app.repositories.node_repository import NodeRepository
from app.schemas.node import NodeCreate, NodeResponse


class NodeService:
    def __init__(self, db: Session):
        self.node_repository = NodeRepository(db)

    def create_node(self, node_data: NodeCreate) -> NodeResponse:
        if self.node_repository.exists_by_name(node_data.name):
            logger.warning(f"Attempt to create duplicate node: {node_data.name}")
            raise DuplicateResourceException(
                message=f"Node with name '{node_data.name}' already exists"
            )

        node = self.node_repository.create(name=node_data.name)
        logger.info(f"Created node with id {node.id} and name '{node.name}'")
        return NodeResponse(id=node.id, name=node.name)

    def get_node_by_id(self, node_id: int) -> NodeResponse:
        node = self.node_repository.get_by_id(node_id)
        if not node:
            logger.warning(f"Node not found with id {node_id}")
            raise ResourceNotFoundException(message=f"Node with id {node_id} not found")
        return NodeResponse(id=node.id, name=node.name)

    def get_node_by_name(self, name: str) -> NodeResponse:
        node = self.node_repository.get_by_name(name)
        if not node:
            logger.warning(f"Node not found with name '{name}'")
            raise ResourceNotFoundException(
                message=f"Node with name '{name}' not found"
            )
        return NodeResponse(id=node.id, name=node.name)

    def get_all_nodes(self, skip: int = 0, limit: int = 100) -> List[NodeResponse]:
        nodes = self.node_repository.get_all_ordered(skip=skip, limit=limit)
        return [NodeResponse(id=node.id, name=node.name) for node in nodes]

    def delete_node(self, node_id: int) -> None:
        node = self.node_repository.get_by_id(node_id)
        if not node:
            logger.warning(f"Node not found with id {node_id}")
            raise ResourceNotFoundException(message=f"Node with id {node_id} not found")
        self.node_repository.delete(node)
        logger.info(f"Deleted node with id {node_id}")
