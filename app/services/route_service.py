import json
from typing import List

from sqlalchemy.orm import Session

from app.algorithms.dijkstra import DijkstraAlgorithm
from app.core.logging import logger
from app.exceptions.exceptions import (NoPathExistsException,
                                       ResourceNotFoundException)
from app.repositories.node_repository import NodeRepository
from app.repositories.route_history_repository import RouteHistoryRepository
from app.schemas.route import (RouteHistoryFilters, RouteHistoryResponse,
                               ShortestRouteRequest, ShortestRouteResponse)


class RouteService:
    def __init__(self, db: Session):
        self.route_history_repository = RouteHistoryRepository(db)
        self.node_repository = NodeRepository(db)
        self.dijkstra = DijkstraAlgorithm()

    def find_shortest_route(
        self, route_request: ShortestRouteRequest
    ) -> ShortestRouteResponse:
        source_node = self.node_repository.get_by_name(route_request.source)
        if not source_node:
            logger.warning(f"Source node not found: {route_request.source}")
            raise ResourceNotFoundException(
                message=f"Source node '{route_request.source}' does not exist"
            )

        destination_node = self.node_repository.get_by_name(route_request.destination)
        if not destination_node:
            logger.warning(f"Destination node not found: {route_request.destination}")
            raise ResourceNotFoundException(
                message=f"Destination node '{route_request.destination}' does not exist"
            )

        edges = self._get_all_edges()
        graph = self._build_graph(edges)

        result = self.dijkstra.find_shortest_path(
            graph=graph, start=route_request.source, end=route_request.destination
        )

        if not result:
            logger.warning(
                f"No path found between {route_request.source} and "
                f"{route_request.destination}"
            )
            raise NoPathExistsException(
                message=f"No path exists between {route_request.source} and "
                f"{route_request.destination}"
            )

        total_latency, path = result

        self.route_history_repository.create_with_path(
            source_id=source_node.id,
            destination_id=destination_node.id,
            total_latency=total_latency,
            path=path,
        )

        logger.info(
            f"Found shortest path from {route_request.source} to "
            f"{route_request.destination} with latency {total_latency}"
        )
        return ShortestRouteResponse(total_latency=total_latency, path=path)

    def get_route_history(
        self, filters: RouteHistoryFilters
    ) -> List[RouteHistoryResponse]:
        histories = self.route_history_repository.get_filtered(
            source=filters.source,
            destination=filters.destination,
            limit=filters.limit,
            date_from=filters.date_from,
            date_to=filters.date_to,
        )

        return [
            RouteHistoryResponse(
                id=history.id,
                source=history.source_node.name if history.source_node else "Unknown",
                destination=(
                    history.destination_node.name
                    if history.destination_node
                    else "Unknown"
                ),
                total_latency=history.total_latency,
                path=json.loads(history.path),
                created_at=history.created_at,
            )
            for history in histories
        ]

    def _get_all_edges(self) -> List[tuple]:
        from app.repositories.edge_repository import EdgeRepository

        edge_repo = EdgeRepository(self.route_history_repository.db)
        return edge_repo.get_all_edges_for_graph()

    def _build_graph(self, edges: List[tuple]) -> dict:
        graph = {}
        for source, destination, latency in edges:
            if source not in graph:
                graph[source] = []
            graph[source].append((destination, latency))
        return graph
