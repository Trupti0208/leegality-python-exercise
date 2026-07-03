import heapq
from typing import Dict, List, Optional, Tuple


class DijkstraAlgorithm:
    """Implementation of Dijkstra's shortest path algorithm."""

    def find_shortest_path(
        self, graph: Dict[str, List[Tuple[str, float]]], start: str, end: str
    ) -> Optional[Tuple[float, List[str]]]:
        """
        Find the shortest path between start and end nodes in a weighted graph.

        Args:
            graph: Dictionary mapping node names to list of (neighbor, weight) tuples
            start: Starting node name
            end: Target node name

        Returns:
            Tuple of (total_distance, path_list) or None if no path exists
        """
        if start not in graph:
            return None

        if end not in graph:
            return None

        # Handle case where start equals end
        if start == end:
            return (0.0, [start])

        distances = {node: float("infinity") for node in graph}
        distances[start] = 0
        previous = {node: None for node in graph}
        priority_queue = [(0, start)]

        while priority_queue:
            current_distance, current_node = heapq.heappop(priority_queue)

            # Skip if we've already found a better path
            if current_distance > distances[current_node]:
                continue

            # Early termination if we reached the destination
            if current_node == end:
                break

            # Explore neighbors
            for neighbor, weight in graph.get(current_node, []):
                distance = current_distance + weight

                if distance < distances.get(neighbor, float("infinity")):
                    distances[neighbor] = distance
                    previous[neighbor] = current_node
                    heapq.heappush(priority_queue, (distance, neighbor))

        # Check if end node is reachable
        if distances.get(end, float("infinity")) == float("infinity"):
            return None

        # Reconstruct path
        path = []
        current = end
        while current is not None:
            path.append(current)
            current = previous.get(current)
        path.reverse()

        return (distances[end], path)
